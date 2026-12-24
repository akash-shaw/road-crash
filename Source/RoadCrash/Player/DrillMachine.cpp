#include "Player/DrillMachine.h"

#include "Camera/CameraComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "Game/RoadCrashGameMode.h"
#include "Run/RunBalance.h"

#include UE_INLINE_GENERATED_CPP_BY_NAME(DrillMachine)

ADrillMachine::ADrillMachine()
{
	PrimaryActorTick.bCanEverTick = true;
	SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Root")));
	Chassis = CreateDefaultSubobject<USceneComponent>(TEXT("Chassis"));
	Chassis->SetupAttachment(RootComponent);

	auto MakePart = [this](const TCHAR* Name)
	{
		UStaticMeshComponent* Part = CreateDefaultSubobject<UStaticMeshComponent>(Name);
		Part->SetupAttachment(Chassis);
		Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Part->SetGenerateOverlapEvents(false);
		Part->SetReceivesDecals(false);
		return Part;
	};
	Body = MakePart(TEXT("Body"));
	LeftDrill = MakePart(TEXT("LeftDrill"));
	RightDrill = MakePart(TEXT("RightDrill"));
	Water = MakePart(TEXT("Water"));
	FrontLeftWheel = MakePart(TEXT("FrontLeftWheel"));
	FrontRightWheel = MakePart(TEXT("FrontRightWheel"));
	RearLeftWheel = MakePart(TEXT("RearLeftWheel"));
	RearRightWheel = MakePart(TEXT("RearRightWheel"));

	Camera = CreateDefaultSubobject<UCameraComponent>(TEXT("Camera"));
	Camera->SetupAttachment(RootComponent);
	// Unreal normally keeps the vertical angle, which would cut off the outer lanes on tall screens.
	Camera->bOverrideAspectRatioAxisConstraint = true;
	Camera->SetAspectRatioAxisConstraint(AspectRatio_MaintainXFOV);
}

void ADrillMachine::BeginPlay()
{
	Super::BeginPlay();

	LeftDrillHome = LeftDrill->GetRelativeLocation();
	RightDrillHome = RightDrill->GetRelativeLocation();
	WaterScale = Water->GetRelativeScale3D();
	if (ARoadCrashGameMode* Found = GetWorld()->GetAuthGameMode<ARoadCrashGameMode>())
	{
		GameMode = Found;
		AddTickPrerequisiteActor(Found);
		Found->OnRunEvent.AddUObject(this, &ADrillMachine::OnRunEvent);
		Found->OnRunStateChanged.AddUObject(this, &ADrillMachine::OnRunStateChanged);
	}
	MoveCamera(0.f);
}

void ADrillMachine::OnRunEvent(const FRunEvent& Event)
{
	if (Event.Type == ERunEvent::ObstacleHit)
	{
		Impact = 1.f;
	}
	else if (Event.Type == ERunEvent::ObstacleSmashed)
	{
		Impact = FMath::Max(Impact, 0.4f);
	}
}

void ADrillMachine::OnRunStateChanged(ERunState State)
{
	if (GameMode.IsValid() && GameMode->GetRunNumber() != ShownRun)
	{
		ShownRun = GameMode->GetRunNumber();
		Impact = 0.f;
		CameraSide = 0.f;
	}
	if (State == ERunState::Menu)
	{
		CameraBlend = 0.f;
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
		MoveParts(DeltaSeconds);
		MoveCamera(DeltaSeconds);
	}
}

void ADrillMachine::MoveParts(float DeltaSeconds)
{
	const FRunSimulation& Run = GameMode->GetRun();
	const bool bRunning = Run.GetState() == ERunState::Running;
	const float Work = bRunning ? 1.f : 0.f;
	Clock += DeltaSeconds;
	Impact = FMath::FInterpConstantTo(Impact, 0.f, DeltaSeconds, 2.2f);

	const float TargetTurn = bRunning ? static_cast<float>(FMath::Clamp(Run.GetHeading(), -1.0, 1.0)) : 0.f;
	Turn = FMath::FInterpTo(Turn, TargetTurn, DeltaSeconds, 16.f);
	const float Idle = Run.GetState() == ERunState::Menu ? 0.4f : Work;
	const FVector Shake(0.0, FMath::Sin(Clock * 71.0) * Vibration * 0.5 * Idle, FMath::Abs(FMath::Sin(Clock * 47.0)) * Vibration * Idle);
	Chassis->SetRelativeLocationAndRotation(
		FVector(0.0, Run.GetOffset(), 0.0) + Shake,
		FRotator(Impact * 5.f, Turn * TurnIntoLane, -Turn * LeanInLane));

	const double Spin = FMath::Fmod(Clock * DrillTurnsPerSecond * 360.0, 360.0);
	const double Stroke = Clock * StrokesPerSecond * UE_DOUBLE_TWO_PI;
	LeftDrill->SetRelativeLocationAndRotation(LeftDrillHome + FVector(0.0, 0.0, Work * DrillStroke * (0.5 + 0.5 * FMath::Sin(Stroke))), FRotator(0.0, Work * Spin, 0.0));
	RightDrill->SetRelativeLocationAndRotation(RightDrillHome + FVector(0.0, 0.0, Work * DrillStroke * (0.5 - 0.5 * FMath::Sin(Stroke))), FRotator(0.0, -Work * Spin, 0.0));

	if (bRunning)
	{
		WheelAngle = FMath::Fmod(WheelAngle - FMath::RadiansToDegrees(static_cast<float>(Run.GetSpeed()) * DeltaSeconds / WheelRadius), 360.f);
		for (UStaticMeshComponent* Wheel : {FrontLeftWheel.Get(), FrontRightWheel.Get(), RearLeftWheel.Get(), RearRightWheel.Get()})
		{
			// Wheels on the other side are the same mesh turned around, so they roll the other way.
			const double Yaw = Wheel->GetRelativeLocation().Y < 0.0 ? 180.0 : 0.0;
			Wheel->SetRelativeRotation(FRotator(Yaw > 0.0 ? -WheelAngle : WheelAngle, Yaw, 0.0));
		}
	}
	Water->SetRelativeScale3D(WaterScale * FVector(1.0, 1.0, FMath::Max(0.02f, Run.GetWaterFraction())));

	// Blinks white while it cannot be damaged. The materials read this value from custom primitive data.
	const float Flash = bRunning && Run.IsRecovering() && FMath::Fmod(Clock, 0.2) < 0.1 ? 0.55f : 0.f;
	if (Flash != ShownFlash)
	{
		ShownFlash = Flash;
		for (UStaticMeshComponent* Part : {Body.Get(), LeftDrill.Get(), RightDrill.Get()})
		{
			Part->SetCustomPrimitiveDataFloat(0, Flash);
		}
	}
}

void ADrillMachine::MoveCamera(float DeltaSeconds)
{
	const float Target = GameMode.IsValid() && GameMode->GetRun().GetState() != ERunState::Menu ? 1.f : 0.f;
	CameraBlend = FMath::FInterpConstantTo(CameraBlend, Target, DeltaSeconds, 1.f / CameraBlendTime);
	const float Blend = FMath::InterpEaseInOut(0.f, 1.f, CameraBlend, 2.5f);

	float SpeedPart = 0.f;
	if (GameMode.IsValid())
	{
		const FRunSimulation& Run = GameMode->GetRun();
		CameraSide = FMath::FInterpTo(CameraSide, static_cast<float>(Run.GetOffset()) * SidewaysFollow, DeltaSeconds, SidewaysFollowSpeed);
		SpeedPart = Run.GetMode() == ERunMode::Level && Run.GetState() == ERunState::Menu ? 0.f
			: GameMode->GetBalance().DifficultyAt(Run.GetMode(), Run.GetDistance());
	}
	const float Shake = HitShake * Impact * Impact;
	const FVector RunLocation = RunCameraLocation + FVector(0.0, CameraSide + Shake * 0.5 * FMath::Sin(Clock * 43.0), Shake * FMath::Sin(Clock * 57.0));
	Camera->SetRelativeLocationAndRotation(
		FMath::Lerp(MenuCameraLocation, RunLocation, Blend),
		FQuat::Slerp(MenuCameraRotation.Quaternion(), FRotator(RunCameraPitch, 0.f, 0.f).Quaternion(), Blend));
	Camera->SetFieldOfView(RunCameraAngle + SpeedCameraAngle * SpeedPart * Blend);
}
