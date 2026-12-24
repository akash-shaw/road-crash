#include "Feedback/RunFeedback.h"

#include "Components/AudioComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "Game/RoadCrashGameMode.h"
#include "Game/RoadCrashSettings.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Run/RunBalance.h"

#include UE_INLINE_GENERATED_CPP_BY_NAME(RunFeedback)

ARunFeedback::ARunFeedback()
{
	PrimaryActorTick.bCanEverTick = true;
	Fog = CreateDefaultSubobject<UExponentialHeightFogComponent>(TEXT("Fog"));
	SetRootComponent(Fog);

	RubbleA = {nullptr, 32, 0.75f, 1500.f, 1.f, 1.f};
	RubbleB = {nullptr, 32, 0.75f, 1500.f, 1.f, 1.f};
	Dust = {nullptr, 48, 0.6f, -120.f, 0.3f, 1.25f};
	Drop = {nullptr, 32, 0.6f, 1300.f, 1.f, 1.f};
	Spark = {nullptr, 24, 0.55f, 500.f, 1.f, 1.f};
}

const FBitKind& ARunFeedback::GetKind(EBit Bit) const
{
	switch (Bit)
	{
	case EBit::RubbleA: return RubbleA;
	case EBit::RubbleB: return RubbleB;
	case EBit::Dust: return Dust;
	case EBit::Drop: return Drop;
	default: return Spark;
	}
}

void ARunFeedback::BeginPlay()
{
	Super::BeginPlay();

	GameMode = GetWorld()->GetAuthGameMode<ARoadCrashGameMode>();
	Settings = GetGameInstance()->GetSubsystem<URoadCrashSettings>();
	if (!GameMode.IsValid() || !Settings.IsValid())
	{
		SetActorTickEnabled(false);
		return;
	}
	AddTickPrerequisiteActor(GameMode.Get());
	GameMode->OnRunEvent.AddUObject(this, &ARunFeedback::OnRunEvent);
	GameMode->OnRunStateChanged.AddUObject(this, &ARunFeedback::OnRunStateChanged);
	Settings->OnChanged.AddUObject(this, &ARunFeedback::OnSettingsChanged);

	for (int32 Index = 0; Index < static_cast<int32>(EBit::Count); ++Index)
	{
		const FBitKind& Kind = GetKind(static_cast<EBit>(Index));
		Pools[Index].Bits.SetNum(Kind.Pool);
		UInstancedStaticMeshComponent* Component = NewObject<UInstancedStaticMeshComponent>(this);
		Component->SetStaticMesh(Kind.Mesh);
		Component->SetMobility(EComponentMobility::Movable);
		Component->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Component->SetCastShadow(false);
		// The actor never moves, so its bits are placed in the world directly.
		Component->SetupAttachment(RootComponent);
		TArray<FTransform> Start;
		Start.Init(FTransform(FQuat::Identity, FVector::ZeroVector, FVector::ZeroVector), Kind.Pool);
		Component->AddInstances(Start, false);
		Component->SetVisibility(false);
		Component->RegisterComponent();
		BitInstances.Add(Component);
	}

	auto MakeLoop = [this](USoundBase* Sound)
	{
		UAudioComponent* Audio = Sound ? UGameplayStatics::CreateSound2D(this, Sound, 1.f, 1.f, 0.f, nullptr, false, false) : nullptr;
		return Audio;
	};
	DrillAudio = MakeLoop(DrillLoop);
	CrumbleAudio = MakeLoop(CrumbleLoop);
	OnSettingsChanged();
	ShowAir();
}

void ARunFeedback::OnSettingsChanged()
{
	Density = static_cast<float>(BitDensity[Settings->GetQuality()]);
	// A volume of exactly zero could stop a loop for good.
	const float Volume = FMath::Max(0.001f, Settings->GetVolume());
	if (DrillAudio) { DrillAudio->SetVolumeMultiplier(DrillVolume * Volume); }
	if (CrumbleAudio) { CrumbleAudio->SetVolumeMultiplier(CrumbleVolume * Volume); }
}

void ARunFeedback::Play(USoundBase* Sound, float Volume, float Pitch)
{
	if (Sound && Settings->GetVolume() > 0.f)
	{
		UGameplayStatics::PlaySound2D(this, Sound, Volume * Settings->GetVolume(), Pitch);
	}
}

void ARunFeedback::Vibrate(float Strength, float Seconds)
{
	APlayerController* Player = Settings->GetVibration() ? GetWorld()->GetFirstPlayerController() : nullptr;
	if (Player)
	{
		Player->PlayDynamicForceFeedback(Strength, Seconds, true, true, true, true, EDynamicForceFeedbackAction::Start);
	}
}

void ARunFeedback::OnRunStateChanged(ERunState State)
{
	for (UAudioComponent* Audio : {DrillAudio.Get(), CrumbleAudio.Get()})
	{
		if (!Audio)
		{
			continue;
		}
		if (State == ERunState::Running)
		{
			// A sound that is still fading out after a short pause counts as playing, but is about to stop.
			if (!Audio->IsPlaying() || Audio->GetPlayState() == EAudioComponentPlayState::FadingOut) { Audio->FadeIn(0.15f); }
		}
		else if (Audio->IsPlaying())
		{
			Audio->FadeOut(0.2f, 0.f);
		}
	}
	if (State == ERunState::Failed)
	{
		Play(FailedSound);
	}
	else if (State == ERunState::Completed)
	{
		Play(CompletedSound);
		const FRunSimulation& Run = GameMode->GetRun();
		Burst(EBit::Spark, 24, FVector(Run.GetDistance() + 100.0, Run.GetOffset(), 200.0), 450.f, 500.f);
	}
	else if (State == ERunState::Menu)
	{
		for (FBitPool& Pool : Pools)
		{
			for (FBit& Bit : Pool.Bits) { Bit.Age = 1.f; }
		}
	}
}

void ARunFeedback::OnRunEvent(const FRunEvent& Event)
{
	const double Now = GetWorld()->GetTimeSeconds();
	const FVector At(Event.Distance, Event.Offset, 90.0);
	switch (Event.Type)
	{
	case ERunEvent::StarCollected:
		// Stars in a line climb a scale, then start again after a break.
		StarsInARow = Now - LastStarTime < 0.6 ? FMath::Min(StarsInARow + 1, 7) : 0;
		LastStarTime = Now;
		Play(StarSound, 0.7f, FMath::Pow(2.f, StarsInARow * 2.f / 12.f));
		Burst(EBit::Spark, 6, At, 260.f, 320.f);
		break;
	case ERunEvent::WaterCollected:
		Play(WaterSound);
		Burst(EBit::Drop, 22, At, 330.f, 480.f);
		Vibrate(0.4f, 0.05f);   // Android ignores strengths below 0.3
		break;
	case ERunEvent::ObstacleHit:
		Play(CrashSound);
		Burst(EBit::RubbleA, 14, At, 520.f, 620.f);
		Burst(EBit::RubbleB, 14, At, 520.f, 620.f);
		Burst(EBit::Dust, 14, At, 420.f, 160.f);
		Vibrate(0.8f, 0.18f);
		break;
	case ERunEvent::ObstacleSmashed:
		Play(CrashSound, 0.5f, 1.2f);
		Burst(EBit::RubbleA, 10, At, 520.f, 620.f);
		Burst(EBit::Dust, 8, At, 420.f, 160.f);
		break;
	case ERunEvent::LowHealth:
		Play(LowHealthSound);
		break;
	case ERunEvent::LowWater:
		Play(LowWaterSound);
		break;
	default:
		break;
	}
}

void ARunFeedback::Throw(EBit Bit, const FVector& From, const FVector& Velocity, float Size)
{
	FBitPool& Pool = Pools[static_cast<int32>(Bit)];
	FBit& New = Pool.Bits[Pool.Next];
	Pool.Next = (Pool.Next + 1) % Pool.Bits.Num();
	New.Position = From;
	New.Velocity = Velocity;
	New.Spin = FRotator(Random.FRandRange(-600.f, 600.f), Random.FRandRange(-600.f, 600.f), 0.f);
	New.Size = Size * Random.FRandRange(0.7f, 1.3f);
	New.Age = 0.f;
}

void ARunFeedback::Burst(EBit Bit, int32 Count, const FVector& From, float Speed, float Up)
{
	// Bits keep part of the machine's speed, or they would be gone behind the camera at once.
	const FVector Along(GameMode->GetRun().GetSpeed() * 0.75, 0.0, 0.0);
	const int32 Shown = FMath::CeilToInt32(Count * Density);
	for (int32 Index = 0; Index < Shown; ++Index)
	{
		const FVector Out(Random.FRandRange(-0.6f, 1.f) * Speed, Random.FRandRange(-1.f, 1.f) * Speed, Random.FRandRange(0.4f, 1.f) * Up);
		Throw(Bit, From, Along + Out);
	}
}

void ARunFeedback::ThrowFromDrills(float DeltaSeconds)
{
	const FRunSimulation& Run = GameMode->GetRun();
	const double Speed = Run.GetSpeed();
	auto Tip = [this, &Run](bool bRight)
	{
		return FVector(Run.GetDistance(), Run.GetOffset(), 0.0) + DrillTip * FVector(1.0, bRight ? 1.0 : -1.0, 1.0);
	};

	RubbleDue += RubblePerSecond * Density * DeltaSeconds;
	for (; RubbleDue >= 1.f; RubbleDue -= 1.f)
	{
		const bool bRight = Random.FRand() < 0.5f;
		const double Outwards = (bRight ? 1.0 : -1.0) * Random.FRandRange(60.f, 340.f);
		Throw(Random.FRand() < 0.5f ? EBit::RubbleA : EBit::RubbleB, Tip(bRight),
			FVector(Speed * Random.FRandRange(0.45f, 0.95f), Outwards, Random.FRandRange(260.f, 560.f)), 0.8f);
	}

	// Water keeps the dust down. A dry drill makes more of it.
	const float Dryness = Run.GetDust();
	DustDue += DustPerSecond * Density * (1.f + 0.6f * Dryness) * DeltaSeconds;
	for (; DustDue >= 1.f; DustDue -= 1.f)
	{
		const bool bRight = Random.FRand() < 0.5f;
		const double Outwards = (bRight ? 1.0 : -1.0) * Random.FRandRange(30.f, 190.f);
		Throw(EBit::Dust, Tip(bRight), FVector(Speed * Random.FRandRange(0.35f, 0.7f), Outwards, Random.FRandRange(40.f, 150.f)), 0.8f + 0.35f * Dryness);
	}

	DropsDue += Run.GetWater() > 0.f ? 14.f * Density * DeltaSeconds : 0.f;
	for (; DropsDue >= 1.f; DropsDue -= 1.f)
	{
		const bool bRight = Random.FRand() < 0.5f;
		Throw(EBit::Drop, Tip(bRight) + FVector(-20.0, 0.0, 70.0), FVector(Speed * 0.95, Random.FRandRange(-90.f, 90.f), 60.0), 0.8f);
	}
}

void ARunFeedback::MoveBits(float DeltaSeconds)
{
	for (int32 Index = 0; Index < static_cast<int32>(EBit::Count); ++Index)
	{
		const FBitKind& Kind = GetKind(static_cast<EBit>(Index));
		FBitPool& Pool = Pools[Index];
		Scratch.Reset();
		bool bAny = false;
		for (FBit& Bit : Pool.Bits)
		{
			if (Bit.Age >= 1.f)
			{
				Scratch.Add(FTransform(FQuat::Identity, Bit.Position, FVector::ZeroVector));
				continue;
			}
			bAny = true;
			Bit.Age += DeltaSeconds / Kind.Life;
			Bit.Velocity.Z -= Kind.Gravity * DeltaSeconds;
			Bit.Position += Bit.Velocity * DeltaSeconds;
			if (Bit.Position.Z < 4.0 && Bit.Velocity.Z < 0.0)
			{
				Bit.Position.Z = 4.0;
				Bit.Velocity *= FVector(0.6, 0.6, -0.35);
			}
			const float Age = FMath::Min(Bit.Age, 1.f);
			const float Growth = FMath::Lerp(Kind.StartSize, Kind.EndSize, 1.f - FMath::Square(1.f - Age));
			const float Shrink = FMath::Clamp((1.f - Age) / 0.35f, 0.f, 1.f);
			Scratch.Add(FTransform(Bit.Spin * (Age * Kind.Life), Bit.Position, FVector(Bit.Size * Growth * Shrink)));
		}
		if (bAny || Pool.bShown)
		{
			BitInstances[Index]->BatchUpdateInstancesTransforms(0, Scratch, true, false, true);   // false: see RoadView.cpp
		}
		if (bAny != Pool.bShown)
		{
			Pool.bShown = bAny;
			BitInstances[Index]->SetVisibility(bAny);
		}
	}
}

double ARunFeedback::SightAt(float Amount, double Clear, double Dusty)
{
	// Equal steps of dust take away equal parts of the view, which looks even to the eye.
	return Clear * FMath::Pow(Dusty / Clear, static_cast<double>(FMath::Clamp(Amount, 0.f, 1.f)));
}

void ARunFeedback::ShowAir()
{
	const float Amount = GameMode->GetRun().GetDust();
	if (FMath::IsNearlyEqual(Amount, ShownDust, 0.002f))
	{
		return;
	}
	ShownDust = Amount;
	// Unreal's fog lets 2^(-density * distance / 1000) of the light through. At the sight distance about 10% is left.
	const double Sight = SightAt(Amount, ClearSight, GameMode->GetBalance().FullDustSight);
	const double Thick = FMath::Max(100.0, Sight - ClearAroundMachine * 0.5);
	Fog->SetFogDensity(static_cast<float>(3.3 * 1000.0 / Thick));
	Fog->SetStartDistance(ClearAroundMachine);
	const float Tint = FMath::Clamp(Amount * 2.5f, 0.f, 1.f);
	Fog->SetFogInscatteringColor(ClearAirColor * (1.f - Tint) + DustColor * Tint);
}

void ARunFeedback::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	const FRunSimulation& Run = GameMode->GetRun();
	ShowAir();
	if (Run.GetState() == ERunState::Paused)
	{
		return;
	}
	if (Run.GetState() == ERunState::Running)
	{
		ThrowFromDrills(DeltaSeconds);
		const float SpeedPart = static_cast<float>(Run.GetSpeed() / GameMode->GetBalance().StartSpeed);
		if (DrillAudio) { DrillAudio->SetPitchMultiplier(FMath::Lerp(0.82f, 1.f, FMath::Clamp(SpeedPart, 0.f, 1.8f))); }
	}
	MoveBits(DeltaSeconds);
}
