#include "Feedback/RunSoundscape.h"

#include "Components/AudioComponent.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "Game/RoadCrashGameMode.h"
#include "Game/RoadCrashSettings.h"
#include "Kismet/GameplayStatics.h"
#include "Progress/Campaign.h"
#include "Road/EnvironmentDefinition.h"
#include "Road/WeatherDefinition.h"
#include "Sound/SoundBase.h"

#include UE_INLINE_GENERATED_CPP_BY_NAME(RunSoundscape)

void FSoundLayer::Change(USoundBase* NewSound, float FadeSeconds, float StartTime)
{
	if (NewSound == Sound)
	{
		return;
	}
	Sound = NewSound;
	if (Players[Front] && Players[Front]->IsPlaying()) { Players[Front]->FadeOut(FadeSeconds, 0.f); }
	Front = 1 - Front;
	if (UAudioComponent* Next = NewSound ? Players[Front].Get() : nullptr)
	{
		Next->Stop();
		Next->SetSound(NewSound);
		Next->FadeIn(FadeSeconds, 1.f, StartTime);
	}
}

void FSoundLayer::SetVolume(float NewVolume)
{
	if (NewVolume == Volume)   // a tolerance would stop a slow fade before its end
	{
		return;
	}
	Volume = NewVolume;
	for (UAudioComponent* Player : Players)
	{
		// A volume of exactly zero could stop a loop for good.
		if (Player) { Player->SetVolumeMultiplier(FMath::Max(0.001f, Volume)); }
	}
}

bool FSoundLayer::IsPlaying() const
{
	return Players[Front] && Players[Front]->IsPlaying();
}

URunSoundscape::URunSoundscape()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.TickInterval = 0.05f;   // only fades and changes of place
}

float URunSoundscape::NextPart(float Heard, float Duration)
{
	if (Heard <= 0.f || Duration <= 0.f)
	{
		return 0.f;
	}
	const float PartLength = Duration / 4.f;
	return FMath::Fmod(FMath::CeilToFloat(Heard / PartLength) * PartLength, Duration - 0.01f * PartLength);
}

void URunSoundscape::BeginPlay()
{
	Super::BeginPlay();
	GameMode = GetWorld()->GetAuthGameMode<ARoadCrashGameMode>();
	Settings = GetWorld()->GetGameInstance() ? GetWorld()->GetGameInstance()->GetSubsystem<URoadCrashSettings>() : nullptr;
	if (!GameMode.IsValid() || !Settings.IsValid())
	{
		SetComponentTickEnabled(false);
		return;
	}
	for (FSoundLayer* Layer : {&Music, &Air, &Weather})
	{
		for (TObjectPtr<UAudioComponent>& Player : Layer->Players)
		{
			Player = NewObject<UAudioComponent>(GetOwner());
			Player->bAutoActivate = false;
			Player->bAutoDestroy = false;
			Player->bAllowSpatialization = false;
			Player->bIsUISound = true;
			Player->RegisterComponent();
		}
	}
	GameMode->OnRunStateChanged.AddUObject(this, &URunSoundscape::OnRunStateChanged);
	ShowVolumes(10.f);
	OnRunStateChanged(GameMode->GetRun().GetState());
}

void URunSoundscape::OnRunStateChanged(ERunState State)
{
	Quiet = 0.f;
	switch (State)
	{
	case ERunState::Menu:
		Music.Change(MenuMusic, 0.9f);
		break;
	case ERunState::Failed:
	case ERunState::Completed:
	{
		const ULevelDefinition* Level = GameMode->GetLevel();
		const bool bLast = State == ERunState::Completed && Level && GameMode->GetCampaign() && !GameMode->GetCampaign()->LevelAfter(Level->Id);
		Music.Change(nullptr, 0.35f);
		Quiet = bLast ? 3.f * QuietAfterRun : QuietAfterRun;
		break;
	}
	default:
		break;
	}
	FollowPlace();
}

void URunSoundscape::FollowPlace()
{
	const ERunState State = GameMode->GetRun().GetState();
	const UEnvironmentDefinition* Environment = GameMode->GetEnvironment();
	const UWeatherDefinition* Sky = GameMode->GetWeather();
	Air.Change(Environment ? Environment->Air.Get() : nullptr, 1.4f);
	Weather.Change(Sky ? Sky->Sound.Get() : nullptr, 1.4f);
	if (State == ERunState::Running)
	{
		USoundBase* Wanted = Environment && Environment->Music ? Environment->Music.Get() : MenuMusic.Get();
		if (Wanted && Wanted != Music.Sound)
		{
			const bool bFirst = Music.Sound == MenuMusic || !Music.Sound;
			Music.Change(Wanted, bFirst ? 0.25f : 2.f, NextPart(Heard.FindRef(Wanted), Wanted->GetDuration()));
		}
	}
}

void URunSoundscape::ShowVolumes(float DeltaSeconds)
{
	const ERunState State = GameMode->GetRun().GetState();
	Part = FMath::FInterpTo(Part, State == ERunState::Paused ? PausedPart : 1.f, DeltaSeconds, 6.f);
	Music.SetVolume(MusicVolume * Settings->GetMusicVolume() * Part);
	// In the menu the air is only a hint. During a pause it goes on, a little softer.
	const float Near = State == ERunState::Running ? 1.f : 0.6f;
	Air.SetVolume(FMath::FInterpTo(FMath::Max(0.f, Air.Volume), AirVolume * Settings->GetVolume() * Near, DeltaSeconds, 4.f));
	Weather.SetVolume(FMath::FInterpTo(FMath::Max(0.f, Weather.Volume), AirVolume * Settings->GetVolume() * Near, DeltaSeconds, 4.f));
}

void URunSoundscape::TickComponent(float DeltaSeconds, ELevelTick TickType, FActorComponentTickFunction* Function)
{
	Super::TickComponent(DeltaSeconds, TickType, Function);
	if (!GameMode.IsValid() || !Settings.IsValid())
	{
		return;
	}
	const ERunState State = GameMode->GetRun().GetState();
	if (Quiet > 0.f && (Quiet -= DeltaSeconds) <= 0.f)
	{
		Music.Change(MenuMusic, 1.8f);
	}
	FollowPlace();
	ShowVolumes(DeltaSeconds);
	if (State != ERunState::Running)
	{
		return;
	}
	if (Music.Sound) { Heard.FindOrAdd(Music.Sound) += DeltaSeconds; }
	const UWeatherDefinition* Sky = GameMode->GetWeather();
	if (Sky && Sky->Strike && (UntilStrike -= DeltaSeconds) <= 0.f)
	{
		UntilStrike = FMath::FRandRange(static_cast<float>(SecondsBetweenStrikes.X), static_cast<float>(SecondsBetweenStrikes.Y));
		GameMode->OnLightning.Broadcast();
		if (Settings->GetVolume() > 0.f)
		{
			UGameplayStatics::PlaySound2D(this, Sky->Strike, Settings->GetVolume() * FMath::FRandRange(0.45f, 0.85f), FMath::FRandRange(0.88f, 1.08f));
		}
	}
}
