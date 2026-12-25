#pragma once

#include "GameFramework/Pawn.h"
#include "Player/MachineDefinition.h"
#include "Run/RunTypes.h"
#include "DrillMachine.generated.h"

class ARoadCrashGameMode;
class UCameraComponent;
class UInstancedStaticMeshComponent;
class UStaticMeshComponent;

/** One drill hits the road at this place. */
DECLARE_MULTICAST_DELEGATE_OneParam(FOnDrillStrike, const FVector&);

/**
 * The look of the drilling machine, and the camera behind it. It follows the run and decides nothing.
 *
 * It builds the machine that the game mode has chosen from its definition. All movement is computed here, without
 * skeletons: every part is rigid. Wheels and tracks stay on the road, and the body swings above them.
 */
UCLASS(Blueprintable)
class ROADCRASH_API ADrillMachine : public APawn
{
	GENERATED_BODY()

public:
	ADrillMachine();

	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;

	/** Replaces the machine. The run does not notice. */
	void ShowMachine(const UMachineDefinition* NewMachine, int32 NewSkin);
	const UMachineDefinition* GetMachine() const { return Machine; }

	/** In the garage: the camera comes closer and the machine turns slowly. Only in the menu. */
	void SetShowcase(bool bOn);
	/** Drops onto its springs, when another machine comes into view in the garage. */
	void Land();
	/** Hops for joy. */
	void Celebrate();

	/** Part of the way from the menu view to the run view. It goes on during a pause, or a pause right after the start would freeze the camera on its way. */
	static float NextCameraBlend(float Blend, ERunState State, float DeltaSeconds, float BlendTime);
	float GetCameraBlend() const { return CameraBlend; }
	/** Everything the machine is made of now, without the broken road around the drills. */
	TArray<UStaticMeshComponent*> GetPieces() const;

	FOnDrillStrike OnDrillStrike;
	/** Sent with every hop of joy, with the place above the machine. */
	FOnDrillStrike OnHop;

protected:
	/** On the road under the machine. Wheels and tracks hang below it. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Machine")
	TObjectPtr<USceneComponent> Ground;

	/** The body, which swings above the wheels. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Machine")
	TObjectPtr<USceneComponent> Chassis;

	/** Broken road around the drills. It moves along with them and jumps at every stroke. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Machine")
	TObjectPtr<UStaticMeshComponent> Impact;

	/** Light of the headlights on the road. A flat glowing shape, because a real lamp would cost every pixel it reaches. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Machine")
	TObjectPtr<UStaticMeshComponent> Headlights;

	/** The room around the machine in the garage. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Garage")
	TObjectPtr<UStaticMeshComponent> Workshop;

	/** Turns with the machine. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Garage")
	TObjectPtr<UStaticMeshComponent> Turntable;

	// Power-ups at work, so that the player sees them where the eyes are

	/** Shields that circle around the machine while a bumper is on board. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Power-ups")
	TObjectPtr<UStaticMeshComponent> Guard;

	/** Hovers over the roof. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Power-ups")
	TObjectPtr<UStaticMeshComponent> Magnet;

	/** Arcs of water in front of the drills. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Power-ups")
	TObjectPtr<UStaticMeshComponent> Jet;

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

	/** Place in the garage. */
	UPROPERTY(EditDefaultsOnly, Category = "Camera")
	FVector GarageCameraLocation = FVector(640.f, 0.f, 250.f);

	UPROPERTY(EditDefaultsOnly, Category = "Camera")
	FRotator GarageCameraRotation = FRotator(-32.f, 180.f, 0.f);

	UPROPERTY(EditDefaultsOnly, Category = "Camera", meta = (Units = "deg"))
	float GarageTurnPerSecond = 28.f;

	UPROPERTY(EditDefaultsOnly, Category = "Camera", meta = (Units = "s", ClampMin = 0.05))
	float CameraBlendTime = 0.7f;

	/** Largest movement of the camera after a hit. */
	UPROPERTY(EditDefaultsOnly, Category = "Camera", meta = (Units = "cm", ClampMin = 0))
	float HitShake = 14.f;

	// Movement

	/**
	 * How fast wheels and tracks turn, as a part of the real speed. At the real speed a tyre moves on by a whole tread
	 * block in each frame, and the eye then sees it standing still or turning backwards.
	 */
	UPROPERTY(EditDefaultsOnly, Category = "Motion", meta = (ClampMin = 0.05, ClampMax = 1))
	float ShownRolling = 0.28f;

	UPROPERTY(EditDefaultsOnly, Category = "Motion", meta = (Units = "deg", ClampMin = 0))
	float TurnIntoLane = 16.f;

	UPROPERTY(EditDefaultsOnly, Category = "Motion", meta = (Units = "deg", ClampMin = 0))
	float LeanInLane = 7.f;

	/** Extra turn of the front wheels. */
	UPROPERTY(EditDefaultsOnly, Category = "Motion", meta = (Units = "deg", ClampMin = 0))
	float SteerInLane = 14.f;

	UPROPERTY(EditDefaultsOnly, Category = "Motion", meta = (Units = "cm", ClampMin = 0))
	float Vibration = 0.8f;

	/** In the garage the tools run for a moment, this many seconds apart. */
	UPROPERTY(EditDefaultsOnly, Category = "Motion", meta = (Units = "s", ClampMin = 1))
	float SecondsBetweenShows = 6.5f;

	UPROPERTY(EditDefaultsOnly, Category = "Motion", meta = (Units = "s", ClampMin = 0))
	float ShowSeconds = 1.5f;

	/** The drills are lifted by this much while they do not work. */
	UPROPERTY(EditDefaultsOnly, Category = "Motion", meta = (Units = "cm", ClampMin = 0))
	float LiftedDrills = 16.f;

	/** How much faster drills, drums and saws work at the highest speed of the game. */
	UPROPERTY(EditDefaultsOnly, Category = "Motion", meta = (ClampMin = 0, ClampMax = 1))
	float FasterTools = 0.35f;

private:
	/** Swings back to zero after a push, like a body on springs. */
	struct FSpring
	{
		float Value = 0.f;
		float Speed = 0.f;
		void Move(float DeltaSeconds, float Limit);
	};

	void OnRunEvent(const FRunEvent& Event);
	void OnRunStateChanged(ERunState State);
	void OnQualityChanged();
	UStaticMeshComponent* AddPart(UStaticMeshComponent* Part, UStaticMesh* Mesh, USceneComponent* Parent, UMaterialInterface* Material);
	void MoveParts(float DeltaSeconds);
	void MoveBody(float DeltaSeconds);
	void MoveBelt();
	void ShowFlash();
	void MoveCamera(float DeltaSeconds);
	void MovePowerUps(float DeltaSeconds);
	bool IsInGarage() const;

	TWeakObjectPtr<ARoadCrashGameMode> GameMode;

	UPROPERTY(Transient)
	TObjectPtr<const UMachineDefinition> Machine;

	/** In the order of the definition's parts. */
	UPROPERTY(Transient)
	TArray<TObjectPtr<UStaticMeshComponent>> Pieces;

	UPROPERTY(Transient)
	TObjectPtr<UInstancedStaticMeshComponent> Belt;

	TArray<FTransform> Links;
	int32 Skin = 0;
	double Clock = 0.0;
	/** Distance shown by wheels and tracks. */
	double Rolled = 0.0;
	double DrillAngle = 0.0;
	/** Counts strokes; each drill strikes once in every whole number. */
	double Strokes = 0.0;
	/** 0 stands still, 1 works at full power. */
	float Power = 0.f;
	float Turn = 0.f;
	FSpring Pitch;
	FSpring Heave;
	/** 0 is intact, 1 has collapsed after losing all health. */
	float Broken = 0.f;
	float NextHop = 0.f;
	int32 HopsLeft = 0;
	float StrikePulse = 0.f;
	float CameraSide = 0.f;
	/** 0 is the menu view, 1 the view during a run. */
	float CameraBlend = 0.f;
	bool bShowcase = false;
	/** Seconds in the garage. */
	double GarageClock = 0.0;
	/** Top of the machine above the road, in cm. */
	double Roof = 200.0;
	/** Sizes of guard, magnet and jet, which grow and shrink softly. */
	float PowerUpSizes[3] = {};
	/** 0 is the menu view, 1 the garage view. */
	float GarageBlend = 0.f;
	double GarageTurn = 0.0;
	/** 1 at a hit, then falls. Shakes the camera. */
	float HitPulse = 0.f;
	float ShownFlash = 0.f;
	int32 ShownRun = -1;
};
