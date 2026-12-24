#pragma once

#include "GameFramework/Pawn.h"
#include "Run/RunTypes.h"
#include "DrillMachine.generated.h"

class ARoadCrashGameMode;
class UCameraComponent;
class UStaticMeshComponent;

/**
 * The look of the drilling machine, and the camera behind it. It follows the run and decides nothing.
 * The Blueprint chooses the meshes and places them, so new art needs no change here.
 */
UCLASS(Blueprintable)
class ROADCRASH_API ADrillMachine : public APawn
{
	GENERATED_BODY()

public:
	ADrillMachine();

	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;

protected:
	/** Moves with the machine; everything that is part of it hangs below. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Machine")
	TObjectPtr<USceneComponent> Chassis;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Machine")
	TObjectPtr<UStaticMeshComponent> Body;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Machine")
	TObjectPtr<UStaticMeshComponent> LeftDrill;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Machine")
	TObjectPtr<UStaticMeshComponent> RightDrill;

	/** Its height shows how much water is left. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Machine")
	TObjectPtr<UStaticMeshComponent> Water;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Machine")
	TObjectPtr<UStaticMeshComponent> FrontLeftWheel;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Machine")
	TObjectPtr<UStaticMeshComponent> FrontRightWheel;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Machine")
	TObjectPtr<UStaticMeshComponent> RearLeftWheel;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Machine")
	TObjectPtr<UStaticMeshComponent> RearRightWheel;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Camera")
	TObjectPtr<UCameraComponent> Camera;

	// Camera

	/** Place during a run, seen from the middle of the road under the machine. */
	UPROPERTY(EditDefaultsOnly, Category = "Camera")
	FVector RunCameraLocation = FVector(-720.f, 0.f, 520.f);

	UPROPERTY(EditDefaultsOnly, Category = "Camera", meta = (Units = "deg"))
	float RunCameraPitch = -22.5f;

	/** Horizontal angle. It is the same on every screen shape, so all three lanes always fit. */
	UPROPERTY(EditDefaultsOnly, Category = "Camera", meta = (Units = "deg", ClampMin = 10, ClampMax = 100))
	float RunCameraAngle = 44.f;

	/** Added to the angle at top speed. */
	UPROPERTY(EditDefaultsOnly, Category = "Camera", meta = (Units = "deg", ClampMin = 0, ClampMax = 20))
	float SpeedCameraAngle = 5.f;

	/** How much of the machine's sideways movement the camera follows. */
	UPROPERTY(EditDefaultsOnly, Category = "Camera", meta = (ClampMin = 0, ClampMax = 1))
	float SidewaysFollow = 0.55f;

	/** Higher follows faster. */
	UPROPERTY(EditDefaultsOnly, Category = "Camera", meta = (ClampMin = 0.1))
	float SidewaysFollowSpeed = 7.f;

	/** Place in the menu, where the machine is shown from the front. */
	UPROPERTY(EditDefaultsOnly, Category = "Camera")
	FVector MenuCameraLocation = FVector(560.f, 430.f, 270.f);

	UPROPERTY(EditDefaultsOnly, Category = "Camera")
	FRotator MenuCameraRotation = FRotator(-12.f, -142.f, 0.f);

	UPROPERTY(EditDefaultsOnly, Category = "Camera", meta = (Units = "s", ClampMin = 0.05))
	float CameraBlendTime = 0.7f;

	/** Largest movement of the camera after a hit. */
	UPROPERTY(EditDefaultsOnly, Category = "Camera", meta = (Units = "cm", ClampMin = 0))
	float HitShake = 14.f;

	// Movement of the parts

	UPROPERTY(EditDefaultsOnly, Category = "Motion", meta = (ClampMin = 0))
	float DrillTurnsPerSecond = 3.f;

	/** How far the drills pound up and down, one after the other. */
	UPROPERTY(EditDefaultsOnly, Category = "Motion", meta = (Units = "cm", ClampMin = 0))
	float DrillStroke = 9.f;

	UPROPERTY(EditDefaultsOnly, Category = "Motion", meta = (ClampMin = 0))
	float StrokesPerSecond = 5.f;

	UPROPERTY(EditDefaultsOnly, Category = "Motion", meta = (Units = "cm", ClampMin = 1))
	float WheelRadius = 38.f;

	UPROPERTY(EditDefaultsOnly, Category = "Motion", meta = (Units = "deg", ClampMin = 0))
	float TurnIntoLane = 16.f;

	UPROPERTY(EditDefaultsOnly, Category = "Motion", meta = (Units = "deg", ClampMin = 0))
	float LeanInLane = 7.f;

	UPROPERTY(EditDefaultsOnly, Category = "Motion", meta = (Units = "cm", ClampMin = 0))
	float Vibration = 0.8f;

private:
	void OnRunEvent(const FRunEvent& Event);
	void OnRunStateChanged(ERunState State);
	void MoveParts(float DeltaSeconds);
	void MoveCamera(float DeltaSeconds);

	TWeakObjectPtr<ARoadCrashGameMode> GameMode;
	FVector LeftDrillHome = FVector::ZeroVector;
	FVector RightDrillHome = FVector::ZeroVector;
	FVector WaterScale = FVector::OneVector;
	double Clock = 0.0;
	float WheelAngle = 0.f;
	float Turn = 0.f;
	float CameraSide = 0.f;
	/** 0 is the menu view, 1 the view during a run. */
	float CameraBlend = 0.f;
	float Impact = 0.f;
	float ShownFlash = 0.f;
	int32 ShownRun = -1;
};
