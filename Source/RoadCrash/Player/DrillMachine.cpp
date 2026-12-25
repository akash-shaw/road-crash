#include "Player/DrillMachine.h"

#include "Camera/CameraComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "Game/RoadCrashGameMode.h"
#include "Game/RoadCrashSettings.h"
#include "Road/WeatherDefinition.h"
#include "Run/RunBalance.h"

#include UE_INLINE_GENERATED_CPP_BY_NAME(DrillMachine)

ADrillMachine::ADrillMachine()
{
	PrimaryActorTick.bCanEverTick = true;
	SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Root")));
	Ground = CreateDefaultSubobject<USceneComponent>(TEXT("Ground"));
	Ground->SetupAttachment(RootComponent);
	Chassis = CreateDefaultSubobject<USceneComponent>(TEXT("Chassis"));
	Chassis->SetupAttachment(Ground);

	auto AddHidden = [this](const TCHAR* Name, USceneComponent* Parent)
	{
		UStaticMeshComponent* Component = CreateDefaultSubobject<UStaticMeshComponent>(Name);
		Component->SetupAttachment(Parent);
		Component->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Component->SetGenerateOverlapEvents(false);
		Component->SetCastShadow(false);
		Component->SetVisibility(false);
		return Component;
	};
	Impact = AddHidden(TEXT("Impact"), Ground);
	Headlights = AddHidden(TEXT("Headlights"), Ground);
	Workshop = AddHidden(TEXT("Workshop"), RootComponent);
	Turntable = AddHidden(TEXT("Turntable"), Ground);
	Guard = AddHidden(TEXT("Guard"), Ground);
	Magnet = AddHidden(TEXT("Magnet"), Chassis);
	Jet = AddHidden(TEXT("Jet"), Ground);

	Camera = CreateDefaultSubobject<UCameraComponent>(TEXT("Camera"));
	Camera->SetupAttachment(RootComponent);
	// Unreal normally keeps the vertical angle, which would cut off the outer lanes on tall screens.
	Camera->bOverrideAspectRatioAxisConstraint = true;
	Camera->SetAspectRatioAxisConstraint(AspectRatio_MaintainXFOV);
}

void ADrillMachine::BeginPlay()
{
	Super::BeginPlay();

	if (ARoadCrashGameMode* Found = GetWorld()->GetAuthGameMode<ARoadCrashGameMode>())
	{
		GameMode = Found;
		AddTickPrerequisiteActor(Found);
		Found->OnRunEvent.AddUObject(this, &ADrillMachine::OnRunEvent);
		Found->OnRunStateChanged.AddUObject(this, &ADrillMachine::OnRunStateChanged);
		ShowMachine(Found->GetMachine(), Found->GetSkin());
	}
	if (URoadCrashSettings* Settings = GetGameInstance()->GetSubsystem<URoadCrashSettings>())
	{
		Settings->OnChanged.AddUObject(this, &ADrillMachine::OnQualityChanged);
	}
	MoveCamera(0.f);
}

UStaticMeshComponent* ADrillMachine::AddPart(UStaticMeshComponent* Part, UStaticMesh* Mesh, USceneComponent* Parent, UMaterialInterface* Material)
{
	Part->SetStaticMesh(Mesh);
	Part->SetMobility(EComponentMobility::Movable);
	Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Part->SetGenerateOverlapEvents(false);
	Part->SetReceivesDecals(false);
	Part->SetMaterial(0, Material);
	Part->SetupAttachment(Parent);
	return Part;
}

void ADrillMachine::ShowMachine(const UMachineDefinition* NewMachine, int32 NewSkin)
{
	if (NewMachine == Machine && NewSkin == Skin)
	{
		return;
	}
	for (UStaticMeshComponent* Piece : GetPieces())
	{
		Piece->DestroyComponent();
	}
	Pieces.Reset();
	Belt = nullptr;
	Links.Reset();
	Machine = NewMachine;
	Skin = NewSkin;
	if (!Machine)
	{
		return;
	}

	UMaterialInterface* Material = Machine->GetSkin(Skin);
	for (const FMachinePart& Part : Machine->Parts)
	{
		UStaticMeshComponent* Piece = AddPart(NewObject<UStaticMeshComponent>(this), Part.Mesh, Part.Type == EMachinePart::Wheel ? Ground : Chassis, Material);
		Piece->SetRelativeLocationAndRotation(Part.Location, FRotator(0.0, Part.Yaw, 0.0));
		Piece->SetRelativeScale3D(FVector(Part.Scale));
		Piece->RegisterComponent();
		Pieces.Add(Piece);
	}
	if (Machine->Belt.Link)
	{
		Belt = NewObject<UInstancedStaticMeshComponent>(this);
		AddPart(Belt, Machine->Belt.Link, Ground, Material);
		Links.SetNum(2 * Machine->Belt.LinksOnEachSide);
		Belt->AddInstances(Links, false);
		Belt->RegisterComponent();
		MoveBelt();
	}
	Impact->SetRelativeLocation(FVector(Machine->DrillTip.X, 0.0, 0.0));
	Jet->SetRelativeLocation(FVector(Machine->DrillTip.X, 0.0, 0.0));
	Roof = 0.0;
	for (const FMachinePart& Part : Machine->Parts)
	{
		// The highest point behind the drills, which the body reaches with its cabin.
		if (Part.Mesh && Part.Type != EMachinePart::Drill && Part.Type != EMachinePart::Hammer) { Roof = FMath::Max(Roof, Part.Location.Z + Part.Scale * Part.Mesh->GetBoundingBox().Max.Z); }
	}
	ShownFlash = 0.f;
	OnQualityChanged();
}

TArray<UStaticMeshComponent*> ADrillMachine::GetPieces() const
{
	TArray<UStaticMeshComponent*> All;
	for (UStaticMeshComponent* Piece : Pieces)
	{
		All.Add(Piece);
	}
	if (Belt)
	{
		All.Add(Belt);
	}
	return All;
}

void ADrillMachine::SetShowcase(bool bOn)
{
	bShowcase = bOn;
	GarageBlend = bOn ? 1.f : 0.f;      // a curtain covers the way
	GarageClock = 0.0;
	Workshop->SetVisibility(bOn && Workshop->GetStaticMesh());
	Turntable->SetVisibility(bOn && Turntable->GetStaticMesh());
}

bool ADrillMachine::IsInGarage() const
{
	return bShowcase && GameMode.IsValid() && GameMode->GetRun().GetState() == ERunState::Menu;
}

void ADrillMachine::Land()
{
	Heave.Speed = -170.f;
	Pitch.Speed = 30.f * (Machine ? Machine->Liveliness : 1.f);
	GarageClock = 0.0;
}

void ADrillMachine::Celebrate()
{
	HopsLeft = 3;
	NextHop = 0.f;
}

void ADrillMachine::OnQualityChanged()
{
	const UGameInstance* Game = GetGameInstance();
	const URoadCrashSettings* Settings = Game ? Game->GetSubsystem<URoadCrashSettings>() : nullptr;
	const int32 Lod = Settings ? Settings->GetMeshLod() : 0;
	for (UStaticMeshComponent* Piece : GetPieces())
	{
		Piece->SetForcedLodModel(Lod + 1);   // 0 would let the engine choose
	}
}

void ADrillMachine::FSpring::Move(float DeltaSeconds, float Limit)
{
	// Small steps, because a spring gains energy in long ones.
	for (float Left = FMath::Min(DeltaSeconds, 0.1f); Left > 0.f; Left -= 1.f / 120.f)
	{
		const float Step = FMath::Min(Left, 1.f / 120.f);
		Speed += (-260.f * Value - 15.f * Speed) * Step;
		Value = FMath::Clamp(Value + Speed * Step, -Limit, Limit);
	}
}

void ADrillMachine::OnRunEvent(const FRunEvent& Event)
{
	const float Lively = Machine ? Machine->Liveliness : 1.f;
	if (Event.Type == ERunEvent::ObstacleHit)
	{
		HitPulse = 1.f;
		Pitch.Speed -= 150.f * Lively;   // the nose dives
		Heave.Speed += 130.f * Lively;
	}
	else if (Event.Type == ERunEvent::ObstacleSmashed)
	{
		HitPulse = FMath::Max(HitPulse, 0.4f);
		Pitch.Speed -= 50.f * Lively;
		Heave.Speed += 60.f * Lively;
	}
	else if (Event.Type == ERunEvent::Repaired)
	{
		Broken = 0.8f;                   // it was down, and jumps up again
		Pitch.Speed += 120.f * Lively;
		Heave.Speed += 230.f * Lively;
	}
	else if (Event.Type == ERunEvent::PowerUpCollected || Event.Type == ERunEvent::ToolboxCollected)
	{
		Heave.Speed += 70.f * Lively;
	}
}

void ADrillMachine::OnRunStateChanged(ERunState State)
{
	if (!GameMode.IsValid())
	{
		return;
	}
	const float Lively = Machine ? Machine->Liveliness : 1.f;
	if (GameMode->GetRunNumber() != ShownRun)
	{
		ShownRun = GameMode->GetRunNumber();
		ShowMachine(GameMode->GetMachine(), GameMode->GetSkin());
		HitPulse = CameraSide = Broken = Turn = Power = 0.f;
		HopsLeft = 0;
		Pitch = Heave = FSpring();
		Impact->SetVisibility(false);
		if (State == ERunState::Running)
		{
			Pitch.Speed = 90.f * Lively;   // it leans back as it pulls away
		}
	}
	const UWeatherDefinition* Weather = GameMode->GetWeather();
	Headlights->SetVisibility(Weather && Weather->Night > 0.f && Headlights->GetStaticMesh() && State != ERunState::Menu);
	if (State == ERunState::Menu)
	{
		CameraBlend = 0.f;
	}
	else if (State == ERunState::Completed)
	{
		Celebrate();
		NextHop = 0.15f;
	}
}

void ADrillMachine::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (!GameMode.IsValid())
	{
		return;
	}
	const FRunSimulation& Run = GameMode->GetRun();
	SetActorLocation(FVector(Run.GetDistance(), 0.0, 0.0));
	if (Run.GetState() != ERunState::Paused)
	{
		Clock += DeltaSeconds;
		HitPulse = FMath::FInterpConstantTo(HitPulse, 0.f, DeltaSeconds, 2.2f);
		if (Machine)
		{
			MoveBody(DeltaSeconds);
			MoveParts(DeltaSeconds);
			ShowFlash();
			MovePowerUps(DeltaSeconds);
		}
	}
	MoveCamera(DeltaSeconds);
}

float ADrillMachine::NextCameraBlend(float Blend, ERunState State, float DeltaSeconds, float BlendTime)
{
	return FMath::FInterpConstantTo(Blend, State == ERunState::Menu ? 0.f : 1.f, DeltaSeconds, 1.f / BlendTime);
}

void ADrillMachine::MoveBody(float DeltaSeconds)
{
	const FRunSimulation& Run = GameMode->GetRun();
	const bool bRunning = Run.GetState() == ERunState::Running;
	const float Lively = Machine->Liveliness;

	const float TargetTurn = bRunning ? static_cast<float>(FMath::Clamp(Run.GetHeading(), -1.0, 1.0)) : 0.f;
	Turn = FMath::FInterpTo(Turn, TargetTurn, DeltaSeconds, 16.f);
	Broken = FMath::FInterpTo(Broken, Run.GetState() == ERunState::Failed ? 1.f : 0.f, DeltaSeconds, 7.f);
	if (HopsLeft > 0 && (NextHop -= DeltaSeconds) <= 0.f)
	{
		--HopsLeft;
		NextHop = 0.42f;
		Heave.Speed = 190.f * Lively;
		Pitch.Speed = 60.f * Lively;
		OnHop.Broadcast(GetActorLocation() + FVector(0.0, Run.GetOffset(), Roof + 20.0));
	}
	Pitch.Move(DeltaSeconds, 9.f);
	Heave.Move(DeltaSeconds, 12.f);

	// The engine shakes the body, less when it only idles, and not at all once it has broken down.
	const float Shaking = Vibration * (Run.GetState() == ERunState::Menu ? 0.4f : bRunning ? 1.f : 0.25f * (1.f - Broken));
	const FVector Shake(0.0, FMath::Sin(Clock * 71.0) * Shaking * 0.5, FMath::Abs(FMath::Sin(Clock * 47.0)) * Shaking);

	// The wheels take half of the lean, so the body never touches them.
	const float Lean = -Turn * LeanInLane * Lively;
	const bool bTurning = IsInGarage();
	GarageClock += DeltaSeconds;
	GarageTurn = bTurning ? FMath::Fmod(GarageTurn + GarageTurnPerSecond * DeltaSeconds, 360.0) : 0.0;
	Ground->SetRelativeLocationAndRotation(FVector(0.0, Run.GetOffset(), 0.0), FRotator(0.f, Turn * TurnIntoLane + GarageTurn, 0.5f * Lean));
	Chassis->SetRelativeLocationAndRotation(
		Shake + FVector(0.0, 0.0, FMath::Max(Heave.Value, -3.f) - 3.f * Broken),
		FRotator(Pitch.Value - 2.5f * Broken, 0.f, 0.5f * Lean + 6.f * Broken));
}

void ADrillMachine::MoveParts(float DeltaSeconds)
{
	const FRunSimulation& Run = GameMode->GetRun();
	const bool bRunning = Run.GetState() == ERunState::Running;
	const bool bShow = IsInGarage() && FMath::Fmod(GarageClock, static_cast<double>(SecondsBetweenShows)) > SecondsBetweenShows - ShowSeconds;
	Power = FMath::FInterpConstantTo(Power, bRunning ? 1.f : bShow ? 0.55f : 0.f, DeltaSeconds, bRunning ? 6.f : 1.8f);
	// The tools work faster on a faster machine, within limits that still look like a machine and keep the number of strikes small.
	const float Pace = bRunning ? 1.f + FasterTools * GameMode->GetBalance().SpeedPart(Run.GetSpeed()) : 1.f;
	DrillAngle = FMath::Fmod(DrillAngle + 360.0 * Machine->TurnsPerSecond * Pace * Power * DeltaSeconds, 360.0);
	if (bRunning)
	{
		Rolled += Run.GetSpeed() * DeltaSeconds * ShownRolling;
	}

	// The right drill is half a stroke behind the left one.
	const double Before = Strokes;
	Strokes += Machine->StrokesPerSecond * Pace * Power * DeltaSeconds;
	StrikePulse = FMath::FInterpConstantTo(StrikePulse, 0.f, DeltaSeconds, 9.f);
	for (int32 Index = 0; Index < 2; ++Index)
	{
		if (bRunning && FMath::FloorToInt64(Strokes + 0.5 * Index) > FMath::FloorToInt64(Before + 0.5 * Index))
		{
			StrikePulse = 1.f;
			OnDrillStrike.Broadcast(FVector(Run.GetDistance(), Run.GetOffset(), 0.0) + Machine->DrillTip * FVector(1.0, Index == 0 ? -1.0 : 1.0, 1.0));
		}
	}

	const double Lift = LiftedDrills * (1.0 - Power) * (1.0 - Broken);
	const float Water = Run.GetWaterFraction();
	for (int32 Index = 0; Index < Pieces.Num(); ++Index)
	{
		const FMachinePart& Part = Machine->Parts[Index];
		const bool bRight = Part.Location.Y > 0.0;
		// Rises slowly and drops at once. The drop is the strike.
		const double Raised = FMath::Square(FMath::Frac(Strokes + (bRight ? 0.5 : 0.0)));
		const FVector Pounding = Part.Location + FVector(0.0, 0.0, Lift + Power * Machine->Stroke * Raised);
		switch (Part.Type)
		{
		case EMachinePart::Wheel:
		{
			// Wheels on the left are the same mesh turned around, so they roll the other way.
			const double Angle = FMath::Fmod(FMath::RadiansToDegrees(Rolled / (Machine->WheelRadius * Part.Scale)), 360.0);
			const bool bTurned = FMath::Abs(Part.Yaw) > 90.f;
			const double Steer = Part.Location.X > 0.0 ? Turn * SteerInLane : 0.0;
			Pieces[Index]->SetRelativeRotation(FRotator(bTurned ? Angle : -Angle, Part.Yaw + Steer, 0.0));
			break;
		}
		case EMachinePart::Drill:
			Pieces[Index]->SetRelativeLocationAndRotation(Pounding, FRotator(0.0, Part.Yaw + (bRight ? -DrillAngle : DrillAngle), 0.0));
			break;
		case EMachinePart::Hammer:
			Pieces[Index]->SetRelativeLocation(Pounding);
			break;
		case EMachinePart::Drum:
			Pieces[Index]->SetRelativeLocationAndRotation(Part.Location + FVector(0.0, 0.0, 0.5 * Lift), FRotator(-DrillAngle, 0.0, 0.0));
			break;
		case EMachinePart::Water:
			Pieces[Index]->SetRelativeScale3D(FVector(1.0, 1.0, FMath::Max(0.02f, Water)) * Part.Scale);
			break;
		default:
			break;
		}
	}
	if (Belt && bRunning)
	{
		MoveBelt();
	}

	if (bRunning)
	{
		Impact->SetVisibility(true);
		Impact->SetRelativeScale3D(FVector(1.0, Machine->TrackWidth, 0.75 + 0.55 * StrikePulse) * FMath::Max(Power, 0.05f));
	}
}

void ADrillMachine::MovePowerUps(float DeltaSeconds)
{
	const FRunSimulation& Run = GameMode->GetRun();
	const bool bRunning = Run.GetState() == ERunState::Running;
	UStaticMeshComponent* Shown[] = {Guard, Magnet, Jet};
	constexpr ETrackItem Kinds[] = {ETrackItem::Bumper, ETrackItem::Magnet, ETrackItem::WaterJet};
	for (int32 Index = 0; Index < 3; ++Index)
	{
		const double Left = bRunning ? Run.GetPowerUp(Kinds[Index]) : 0.0;
		float& Size = PowerUpSizes[Index];
		if (Left <= 0.0 && Size <= 0.f)
		{
			continue;
		}
		Size = FMath::FInterpConstantTo(Size, Left > 0.0 ? 1.f : 0.f, DeltaSeconds, 5.f);
		Shown[Index]->SetVisibility(Size > 0.f && Shown[Index]->GetStaticMesh());
		// It blinks in the last second and a half.
		const bool bEnding = Left > 0.0 && Left < 1.5 && FMath::Fmod(Clock, 0.24) < 0.1;
		const double Big = bEnding ? 0.55 * Size : Size;
		if (Index == 0)
		{
			Guard->SetRelativeRotation(FRotator(0.0, FMath::Fmod(Clock * 80.0, 360.0), 0.0));
			Guard->SetRelativeLocation(FVector(-10.0, 0.0, 88.0 + 6.0 * FMath::Sin(Clock * 3.0)));
			Guard->SetRelativeScale3D(FVector(FMath::Max(Big, 0.01)));
		}
		else if (Index == 1)
		{
			Magnet->SetRelativeLocation(FVector(-10.0, 0.0, Roof + 34.0 + 6.0 * FMath::Sin(Clock * 5.0)));
			Magnet->SetRelativeRotation(FRotator(0.0, 24.0 * FMath::Sin(Clock * 3.0), 0.0));
			Magnet->SetRelativeScale3D(FVector(FMath::Max(Big * (0.80 + 0.06 * FMath::Sin(Clock * 16.0)), 0.01)));
		}
		else
		{
			const double Flow = Size * (0.94 + 0.09 * FMath::Sin(Clock * 31.0));
			Jet->SetRelativeScale3D(FVector(FMath::Max(Flow, 0.01), FMath::Max(Big, 0.01), FMath::Max(Size * (0.94 + 0.10 * FMath::Sin(Clock * 23.0)), 0.01)));
		}
	}
}

void ADrillMachine::MoveBelt()
{
	const FMachineBelt& Path = Machine->Belt;
	const double Gap = Path.Length() / Path.LinksOnEachSide;
	const double Start = FMath::Fmod(Rolled, Gap);   // all links are the same, so moving by one gap is enough
	for (int32 Index = 0; Index < Path.LinksOnEachSide; ++Index)
	{
		FTransform Link = Path.At(Start + Index * Gap);
		Link.AddToTranslation(FVector(0.0, -Path.Side, 0.0));
		Links[2 * Index] = Link;
		Link.AddToTranslation(FVector(0.0, 2.0 * Path.Side, 0.0));
		Links[2 * Index + 1] = Link;
	}
	Belt->BatchUpdateInstancesTransforms(0, Links, false, false, true);   // the first false: see RoadView.cpp
}

void ADrillMachine::ShowFlash()
{
	// Blinks white while it cannot be damaged. The materials read this value from custom primitive data.
	const FRunSimulation& Run = GameMode->GetRun();
	const float Flash = Run.GetState() == ERunState::Running && Run.IsRecovering() && FMath::Fmod(Clock, 0.2) < 0.1 ? 0.55f : 0.f;
	if (Flash != ShownFlash)
	{
		ShownFlash = Flash;
		for (UStaticMeshComponent* Piece : GetPieces())
		{
			Piece->SetCustomPrimitiveDataFloat(0, Flash);
		}
	}
}

void ADrillMachine::MoveCamera(float DeltaSeconds)
{
	const ERunState State = GameMode.IsValid() ? GameMode->GetRun().GetState() : ERunState::Menu;
	CameraBlend = NextCameraBlend(CameraBlend, State, DeltaSeconds, CameraBlendTime);
	GarageBlend = IsInGarage() ? 1.f : 0.f;
	const float Blend = FMath::InterpEaseInOut(0.f, 1.f, CameraBlend, 2.5f);

	float SpeedPart = 0.f;
	if (GameMode.IsValid())
	{
		const FRunSimulation& Run = GameMode->GetRun();
		CameraSide = FMath::FInterpTo(CameraSide, static_cast<float>(Run.GetOffset()) * SidewaysFollow, DeltaSeconds, SidewaysFollowSpeed);
		SpeedPart = Run.GetMode() == ERunMode::Level && Run.GetState() == ERunState::Menu ? 0.f
			: GameMode->GetBalance().SpeedPart(GameMode->GetBalance().SpeedAt(Run.GetMode(), Run.GetDistance()));
	}
	const float Shake = HitShake * HitPulse * HitPulse;
	const FVector RunLocation = RunCameraLocation + FVector(0.0, CameraSide + Shake * 0.5 * FMath::Sin(Clock * 43.0), Shake * FMath::Sin(Clock * 57.0));
	Camera->SetRelativeLocationAndRotation(
		FMath::Lerp(FMath::Lerp(MenuCameraLocation, GarageCameraLocation, GarageBlend), RunLocation, Blend),
		FQuat::Slerp(FQuat::Slerp(MenuCameraRotation.Quaternion(), GarageCameraRotation.Quaternion(), GarageBlend), FRotator(RunCameraPitch, 0.f, 0.f).Quaternion(), Blend));
	Camera->SetFieldOfView(RunCameraAngle + SpeedCameraAngle * SpeedPart * Blend);
}
