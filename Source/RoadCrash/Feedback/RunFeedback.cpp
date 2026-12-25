#include "Feedback/RunFeedback.h"

#include "Components/AudioComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "Feedback/Haptics.h"
#include "Game/RoadCrashGameMode.h"
#include "Game/RoadCrashSettings.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Player/DrillMachine.h"
#include "Road/EnvironmentDefinition.h"
#include "Road/WeatherDefinition.h"
#include "Road/WeatherView.h"
#include "Run/RunBalance.h"

#include UE_INLINE_GENERATED_CPP_BY_NAME(RunFeedback)

ARunFeedback::ARunFeedback()
{
	PrimaryActorTick.bCanEverTick = true;
	Fog = CreateDefaultSubobject<UExponentialHeightFogComponent>(TEXT("Fog"));
	SetRootComponent(Fog);

	RubbleA = {nullptr, 28, 0.75f, 1500.f, 1.f, 1.f};
	RubbleB = {nullptr, 24, 0.7f, 1500.f, 1.f, 1.f};
	RubbleC = {nullptr, 24, 0.7f, 1500.f, 1.f, 1.f};
	Slab = {nullptr, 12, 0.85f, 1500.f, 1.f, 1.f};
	Dust = {nullptr, 52, 0.9f, -80.f, 0.3f, 1.35f};
	Smoke = {nullptr, 14, 1.3f, -260.f, 0.4f, 1.9f};
	Drop = {nullptr, 32, 0.6f, 1300.f, 1.f, 1.f};
	Spark = {nullptr, 32, 0.55f, 500.f, 1.f, 1.f};
}

const FBitKind& ARunFeedback::GetKind(EBit Bit) const
{
	switch (Bit)
	{
	case EBit::RubbleA: return RubbleA;
	case EBit::RubbleB: return RubbleB;
	case EBit::RubbleC: return RubbleC;
	case EBit::Slab: return Slab;
	case EBit::Dust: return Dust;
	case EBit::Smoke: return Smoke;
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
	bVibrationWasOn = Settings->GetVibration();
	OnSettingsChanged();
	ShowLook();
	ShowAir(0.f);
}

void ARunFeedback::ShowLook()
{
	const UEnvironmentDefinition* Environment = GameMode->GetEnvironment();
	if (!Environment || Environment == ShownEnvironment)
	{
		return;
	}
	ShownEnvironment = Environment;
	ShownDust = -1.f;   // the air takes its new colour
	DustColor = Environment->DustColor;
	for (int32 Index = 0; Index <= static_cast<int32>(EBit::Slab); ++Index)
	{
		BitInstances[Index]->SetStaticMesh(Environment->Rubble.IsValidIndex(Index) ? Environment->Rubble[Index] : GetKind(static_cast<EBit>(Index)).Mesh);
	}
	UInstancedStaticMeshComponent* Puffs = BitInstances[static_cast<int32>(EBit::Dust)];
	UMaterialInstanceDynamic* Paint = Cast<UMaterialInstanceDynamic>(Puffs->GetMaterial(0));
	if (!Paint) { Paint = Puffs->CreateDynamicMaterialInstance(0); }
	if (Paint) { Paint->SetVectorParameterValue(TEXT("DustColor"), Environment->PuffColor); }
}

void ARunFeedback::OnSettingsChanged()
{
	Density = static_cast<float>(BitDensity[Settings->GetQuality()]);
	// A volume of exactly zero could stop a loop for good.
	const float Volume = FMath::Max(0.001f, Settings->GetVolume());
	if (DrillAudio) { DrillAudio->SetVolumeMultiplier(DrillVolume * Volume); }
	if (CrumbleAudio) { CrumbleAudio->SetVolumeMultiplier(CrumbleVolume * Volume); }
	if (Settings->GetVibration() != bVibrationWasOn)
	{
		bVibrationWasOn = !bVibrationWasOn;
		Vibrate(EHaptic::SwitchedOn);   // silent when it was switched off
	}
}

void ARunFeedback::Play(USoundBase* Sound, float Volume, float Pitch)
{
	if (Sound && Settings->GetVolume() > 0.f)
	{
		UGameplayStatics::PlaySound2D(this, Sound, Volume * Settings->GetVolume(), Pitch);
	}
}

void ARunFeedback::Vibrate(EHaptic Haptic)
{
	if (Settings->GetVibration())
	{
		Haptics::Play(Haptic);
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
	Vibrate(Haptics::ForState(State));
	SmokeLeft = 0.f;
	if (State == ERunState::Failed)
	{
		Play(FailedSound);
		SmokeLeft = 3.f;
	}
	else if (State == ERunState::Completed)
	{
		Play(CompletedSound);
		const FRunSimulation& Run = GameMode->GetRun();
		Burst(EBit::Spark, 32, FVector(Run.GetDistance() + 100.0, Run.GetOffset(), 220.0), 500.f, 620.f);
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
	Vibrate(Haptics::ForEvent(Event.Type));
	switch (Event.Type)
	{
	case ERunEvent::StarCollected:
		// Stars in a line climb a scale, then start again after a break.
		StarsInARow = Now - LastStarTime < 0.6 ? FMath::Min(StarsInARow + 1, 7) : 0;
		LastStarTime = Now;
		Play(StarSound, 0.7f, FMath::Pow(2.f, StarsInARow * 2.f / 12.f));
		Ring(EBit::Spark, 8, At, 300.f);
		break;
	case ERunEvent::WaterCollected:
		Play(WaterSound);
		Ring(EBit::Drop, 12, At, 360.f);
		Burst(EBit::Drop, 12, At, 260.f, 520.f);
		break;
	case ERunEvent::ObstacleHit:
		Play(CrashSound);
		Burst(EBit::RubbleA, 12, At, 520.f, 620.f);
		Burst(EBit::RubbleB, 10, At, 560.f, 680.f);
		Burst(EBit::Slab, 6, At, 420.f, 560.f);
		Ring(EBit::Dust, 14, At, 380.f);
		break;
	case ERunEvent::ObstacleSmashed:
		Play(CrashSound, 0.5f, 1.2f);
		Burst(EBit::RubbleA, 10, At, 520.f, 620.f);
		Burst(EBit::Dust, 8, At, 420.f, 160.f);
		break;
	case ERunEvent::PowerUpCollected:
		Play(PowerUpSound);
		Ring(EBit::Spark, 10, At, 380.f);
		break;
	case ERunEvent::ToolboxCollected:
		Play(PowerUpSound, 1.f, 0.84f);
		Ring(EBit::Spark, 14, At, 420.f);
		break;
	case ERunEvent::BumperUsed:
		Play(CrashSound, 0.6f, 1.3f);
		Play(RepairSound, 0.5f, 1.3f);
		Burst(EBit::RubbleA, 10, At, 520.f, 620.f);
		Ring(EBit::Spark, 10, At, 420.f);
		break;
	case ERunEvent::Repaired:
		Play(RepairSound);
		Ring(EBit::Spark, 24, At + FVector(0.0, 0.0, 60.0), 460.f);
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

void ARunFeedback::Ring(EBit Bit, int32 Count, const FVector& From, float Speed)
{
	// Evenly around, as seen by the player, which reads as one clean pop even when it is small.
	const FVector Along(GameMode->GetRun().GetSpeed() * 0.8, 0.0, 0.0);
	const int32 Shown = FMath::CeilToInt32(Count * Density);
	const float Start = Random.FRand();
	for (int32 Index = 0; Index < Shown; ++Index)
	{
		const float Angle = UE_TWO_PI * (Index + Start) / Shown;
		Throw(Bit, From, Along + FVector(0.0, FMath::Cos(Angle), FMath::Sin(Angle) + 0.35f) * Speed);
	}
}

void ARunFeedback::FollowMachine()
{
	if (!Machine.IsValid())
	{
		Machine = Cast<ADrillMachine>(UGameplayStatics::GetPlayerPawn(this, 0));
		if (Machine.IsValid())
		{
			Machine->OnDrillStrike.AddUObject(this, &ARunFeedback::OnDrillStrike);
		}
	}
}

void ARunFeedback::OnDrillStrike(const FVector& Tip)
{
	const FRunSimulation& Run = GameMode->GetRun();
	const double Speed = Run.GetSpeed();
	const double Side = Tip.Y > Run.GetOffset() ? 1.0 : -1.0;
	RubbleDue += RubblePerStrike * Density;
	for (; RubbleDue >= 1.f; RubbleDue -= 1.f)
	{
		static constexpr EBit Kinds[] = {EBit::RubbleA, EBit::RubbleA, EBit::RubbleB, EBit::RubbleC};
		Throw(Kinds[Random.RandHelper(UE_ARRAY_COUNT(Kinds))], Tip,
			FVector(Speed * Random.FRandRange(0.45f, 0.95f), Side * Random.FRandRange(60.f, 340.f), Random.FRandRange(260.f, 560.f)), 0.8f);
	}
	if (Random.FRand() < SlabChance * Density)
	{
		// Slabs leave to the side and stay low, so they never cover the road ahead.
		Throw(EBit::Slab, Tip, FVector(Speed * Random.FRandRange(0.4f, 0.65f), Side * Random.FRandRange(180.f, 330.f), Random.FRandRange(300.f, 430.f)), 0.85f);
	}
}

void ARunFeedback::Smoulder(float DeltaSeconds)
{
	SmokeLeft -= DeltaSeconds;
	SmokeDue += 9.f * DeltaSeconds;
	for (; SmokeDue >= 1.f; SmokeDue -= 1.f)
	{
		const FRunSimulation& Run = GameMode->GetRun();
		Throw(EBit::Smoke, FVector(Run.GetDistance() + Random.FRandRange(-60.f, 20.f), Run.GetOffset() + Random.FRandRange(-40.f, 40.f), 120.0),
			FVector(Random.FRandRange(-60.f, 60.f), Random.FRandRange(-60.f, 60.f), Random.FRandRange(40.f, 110.f)));
	}
}

void ARunFeedback::ThrowFromDrills(float DeltaSeconds)
{
	const FRunSimulation& Run = GameMode->GetRun();
	const double Speed = Run.GetSpeed();
	const UMachineDefinition* Definition = GameMode->GetMachine();
	const FVector DrillTip = Definition ? Definition->DrillTip : FVector(110.0, 60.0, 5.0);
	auto Tip = [&DrillTip, &Run](bool bRight)
	{
		return FVector(Run.GetDistance(), Run.GetOffset(), 0.0) + DrillTip * FVector(1.0, bRight ? 1.0 : -1.0, 1.0);
	};

	// Water keeps the dust down. A dry drill makes more of it.
	const float Dryness = Run.GetDust();
	DustDue += DustPerSecond * Density * (1.f + 0.6f * Dryness) * DeltaSeconds;
	for (; DustDue >= 1.f; DustDue -= 1.f)
	{
		const bool bRight = Random.FRand() < 0.5f;
		const double Outwards = (bRight ? 1.0 : -1.0) * Random.FRandRange(30.f, 190.f);
		// Low and dragged along at first, then left behind while it opens up and thins out.
		Throw(EBit::Dust, Tip(bRight), FVector(Speed * Random.FRandRange(0.30f, 0.62f), Outwards, Random.FRandRange(20.f, 110.f)), 0.7f + 0.4f * Dryness);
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
	const APlayerCameraManager* Camera = UGameplayStatics::GetPlayerCameraManager(this, 0);
	const FVector Look = Camera ? Camera->GetCameraRotation().Vector() : FVector::ForwardVector;
	const FQuat Facing = FRotationMatrix::MakeFromZ(-Look).ToQuat();
	const double Rise = FMath::Sqrt(FMath::Max(0.0, 1.0 - Look.Z * Look.Z));   // how upright a sprite stands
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
			const bool bDust = Index == static_cast<int32>(EBit::Dust);
			const bool bSoft = bDust || Index == static_cast<int32>(EBit::Smoke);
			if (bSoft)
			{
				Bit.Velocity.X *= 1.0 - FMath::Min(1.0, 1.6 * DeltaSeconds);   // air slows it down
			}
			const float Growth = FMath::Lerp(Kind.StartSize, Kind.EndSize, 1.f - FMath::Square(1.f - Age));
			if (bDust)
			{
				// Dust faces the camera and fades. The flat sprite has no use for its third scale, so that one tells the material how much is left.
				const double Wide = Bit.Size * Growth;
				const double Left = FMath::Min(1.f, Age * 8.f) * FMath::Square(1.f - Age);
				const FQuat Turned = Facing * FQuat(FVector::UpVector, FMath::DegreesToRadians(Bit.Spin.Yaw * (0.3 + 0.1 * Age)));
				// Lifted by its own height, or the road would cut it off in a hard line.
				Scratch.Add(FTransform(Turned, Bit.Position + FVector(0.0, 0.0, 50.0 * Wide * Rise), FVector(Wide, Wide, Left)));
				continue;
			}
			const float Shrink = FMath::Clamp((1.f - Age) / 0.35f, 0.f, 1.f);
			// A cloud flattens and spreads as it settles, instead of shrinking like a ball.
			const FVector Size = bSoft ? FVector(1.0 + 0.25 * Age, 1.0 + 0.25 * Age, Shrink) * (Bit.Size * Growth * FMath::Sqrt(Shrink)) : FVector(Bit.Size * Growth * Shrink);
			Scratch.Add(FTransform(Bit.Spin * (Age * Kind.Life * (bSoft ? 0.15f : 1.f)), Bit.Position, Size));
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

void ARunFeedback::ShowAir(float DeltaSeconds)
{
	const float Amount = GameMode->GetRun().GetDust();
	const UWeatherDefinition* Weather = GameMode->GetWeather();
	if (FMath::IsNearlyEqual(Amount, ShownDust, 0.002f) && Weather == ShownWeather && AirWay >= 1.f)
	{
		return;
	}
	if (Weather != ShownWeather)
	{
		// Only the tunnel of a journey changes the weather during a run.
		AirFrom = Air;
		AirWay = GameMode->GetRun().GetState() == ERunState::Running && GameMode->GetJourney().Stage > 0 ? 0.f : 1.f;
	}
	ShownDust = Amount;
	ShownWeather = Weather;
	Weather = Weather ? Weather : GetDefault<UWeatherDefinition>();
	AirWay = FMath::Min(1.f, AirWay + DeltaSeconds / AWeatherView::ChangeSeconds);
	Air = FMath::Lerp(AirFrom, Weather->Horizon, AirWay);
	// Unreal's fog lets 2^(-density * distance / 1000) of the light through. At the sight distance about 10% is left.
	const double Sight = SightAt(Amount, ClearSight, GameMode->GetBalance().FullDustSight);
	const double Thick = FMath::Max(100.0, Sight - ClearAroundMachine * 0.5);
	Fog->SetFogDensity(static_cast<float>(3.3 * 1000.0 / Thick));
	Fog->SetStartDistance(ClearAroundMachine);
	const float Tint = FMath::Clamp(Amount * 2.5f, 0.f, 1.f);
	Fog->SetFogInscatteringColor(Air * (1.f - Tint) + DustColor * Weather->DustBrightness * Tint);
}

void ARunFeedback::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	const FRunSimulation& Run = GameMode->GetRun();
	ShowLook();
	ShowAir(DeltaSeconds);
	FollowMachine();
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
	else if (SmokeLeft > 0.f)
	{
		Smoulder(DeltaSeconds);
	}
	MoveBits(DeltaSeconds);
}
