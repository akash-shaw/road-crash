#pragma once

#include "GameFramework/Actor.h"
#include "Run/RunTypes.h"
#include "RunFeedback.generated.h"

class ADrillMachine;
class ARoadCrashGameMode;
class UAudioComponent;
class UExponentialHeightFogComponent;
class UInstancedStaticMeshComponent;
class URoadCrashSettings;
class URunSoundscape;
class USoundBase;
class UStaticMesh;
enum class EHaptic : uint8;

/** A small solid mesh thrown into the air: rubble, a ball of dust, a drop or a spark. */
USTRUCT(BlueprintType)
struct FBitKind
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, Category = "Bits")
	TObjectPtr<UStaticMesh> Mesh;

	/** The most that can be visible at once. When all are in use, the oldest is reused. */
	UPROPERTY(EditAnywhere, Category = "Bits", meta = (ClampMin = 1, ClampMax = 128))
	int32 Pool = 32;

	UPROPERTY(EditAnywhere, Category = "Bits", meta = (Units = "s", ClampMin = 0.05))
	float Life = 0.7f;

	UPROPERTY(EditAnywhere, Category = "Bits", meta = (Units = "CentimetersPerSecondSquared"))
	float Gravity = 1400.f;

	/** Size when it appears and at its largest. All of them shrink to nothing at the end. */
	UPROPERTY(EditAnywhere, Category = "Bits", meta = (ClampMin = 0))
	float StartSize = 1.f;

	UPROPERTY(EditAnywhere, Category = "Bits", meta = (ClampMin = 0))
	float EndSize = 1.f;
};

UENUM()
enum class EBit : uint8
{
	/** Asphalt, gravel and earth. */
	RubbleA,
	RubbleB,
	RubbleC,
	/** A large flat piece of the road. */
	Slab,
	/** A soft sprite that faces the camera. */
	Dust,
	Smoke,
	Drop,
	Spark,
	Count UMETA(Hidden)
};

/**
 * Everything the player feels but that changes no rule: flying bits, dust in the air, sound and vibration.
 * It only listens to the run.
 *
 * Bits are solid meshes, because transparent layers are what costs most on phones. Only dust is transparent: a few small sprites behind the machine.
 */
UCLASS(Blueprintable)
class ROADCRASH_API ARunFeedback : public AActor
{
	GENERATED_BODY()

public:
	ARunFeedback();

	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;

	/** How far the player can see, in cm, for an amount of dust from 0 to 1. */
	static double SightAt(float Amount, double Clear, double Dusty);

protected:
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Dust")
	TObjectPtr<UExponentialHeightFogComponent> Fog;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Sound")
	TObjectPtr<URunSoundscape> Soundscape;

	// Bits

	UPROPERTY(EditDefaultsOnly, Category = "Bits")
	FBitKind RubbleA;

	UPROPERTY(EditDefaultsOnly, Category = "Bits")
	FBitKind RubbleB;

	UPROPERTY(EditDefaultsOnly, Category = "Bits")
	FBitKind RubbleC;

	UPROPERTY(EditDefaultsOnly, Category = "Bits")
	FBitKind Slab;

	UPROPERTY(EditDefaultsOnly, Category = "Bits")
	FBitKind Dust;

	/** Rises from a machine that has broken down. */
	UPROPERTY(EditDefaultsOnly, Category = "Bits")
	FBitKind Smoke;

	UPROPERTY(EditDefaultsOnly, Category = "Bits")
	FBitKind Drop;

	UPROPERTY(EditDefaultsOnly, Category = "Bits")
	FBitKind Spark;

	/** After a finish, and after the last level of the campaign. */
	UPROPERTY(EditDefaultsOnly, Category = "Bits", meta = (Units = "s", ClampMin = 0))
	float FireworkSeconds = 1.6f;

	UPROPERTY(EditDefaultsOnly, Category = "Bits", meta = (Units = "s", ClampMin = 0))
	float FinaleSeconds = 9.f;

	UPROPERTY(EditDefaultsOnly, Category = "Bits", meta = (Units = "s", ClampMin = 0.05))
	float SecondsBetweenFireworks = 0.42f;

	UPROPERTY(EditDefaultsOnly, Category = "Bits", meta = (ClampMin = 0))
	float RubblePerStrike = 3.4f;

	/** Chance that a stroke of a drill also throws up a slab. */
	UPROPERTY(EditDefaultsOnly, Category = "Bits", meta = (ClampMin = 0, ClampMax = 1))
	float SlabChance = 0.3f;

	UPROPERTY(EditDefaultsOnly, Category = "Bits", meta = (ClampMin = 0))
	float DustPerSecond = 34.f;

	/** Part of the bits shown on Low, Medium and High. */
	UPROPERTY(EditDefaultsOnly, Category = "Bits")
	FVector BitDensity = FVector(0.45, 0.8, 1.0);

	// Air. The same on every quality preset, because it decides how far the player can see.

	/** Sight in clean air, whatever the weather. */
	UPROPERTY(EditDefaultsOnly, Category = "Dust", meta = (Units = "cm"))
	float ClearSight = 75000.f;

	/** Distance from the camera that always stays clear, so the machine is never hidden. */
	UPROPERTY(EditDefaultsOnly, Category = "Dust", meta = (Units = "cm"))
	float ClearAroundMachine = 1100.f;

	// Sound

	UPROPERTY(EditDefaultsOnly, Category = "Sound")
	TObjectPtr<USoundBase> CrumbleLoop;

	UPROPERTY(EditDefaultsOnly, Category = "Sound")
	TObjectPtr<USoundBase> StarSound;

	UPROPERTY(EditDefaultsOnly, Category = "Sound")
	TObjectPtr<USoundBase> WaterSound;

	UPROPERTY(EditDefaultsOnly, Category = "Sound")
	TMap<ETrackItem, TObjectPtr<USoundBase>> HitSounds;

	/** An obstacle breaks without damage. */
	UPROPERTY(EditDefaultsOnly, Category = "Sound")
	TObjectPtr<USoundBase> SmashSound;

	UPROPERTY(EditDefaultsOnly, Category = "Sound")
	TObjectPtr<USoundBase> BumperSound;

	UPROPERTY(EditDefaultsOnly, Category = "Sound")
	TObjectPtr<USoundBase> PowerUpEndSound;

	/** The engine catches at the start of a run. */
	UPROPERTY(EditDefaultsOnly, Category = "Sound")
	TObjectPtr<USoundBase> StartSound;

	UPROPERTY(EditDefaultsOnly, Category = "Sound")
	TObjectPtr<USoundBase> LaneSound;

	/** For the change of environment on a journey. */
	UPROPERTY(EditDefaultsOnly, Category = "Sound")
	TObjectPtr<USoundBase> TunnelSound;

	/** For the last level of the campaign, instead of CompletedSound. */
	UPROPERTY(EditDefaultsOnly, Category = "Sound")
	TObjectPtr<USoundBase> FinaleSound;

	UPROPERTY(EditDefaultsOnly, Category = "Sound")
	TObjectPtr<USoundBase> PowerUpSound;

	/** The toolbox repairs the machine. */
	UPROPERTY(EditDefaultsOnly, Category = "Sound")
	TObjectPtr<USoundBase> RepairSound;

	UPROPERTY(EditDefaultsOnly, Category = "Sound")
	TObjectPtr<USoundBase> LowHealthSound;

	UPROPERTY(EditDefaultsOnly, Category = "Sound")
	TObjectPtr<USoundBase> LowWaterSound;

	UPROPERTY(EditDefaultsOnly, Category = "Sound")
	TObjectPtr<USoundBase> FailedSound;

	UPROPERTY(EditDefaultsOnly, Category = "Sound")
	TObjectPtr<USoundBase> CompletedSound;

	UPROPERTY(EditDefaultsOnly, Category = "Sound", meta = (ClampMin = 0, ClampMax = 1))
	float DrillVolume = 0.6f;

	UPROPERTY(EditDefaultsOnly, Category = "Sound", meta = (ClampMin = 0, ClampMax = 1))
	float CrumbleVolume = 0.5f;

private:
	struct FBit
	{
		// Unreal's vectors start with random contents, and hidden bits are drawn at zero size, so these need values.
		FVector Position = FVector::ZeroVector;
		FVector Velocity = FVector::ZeroVector;
		FRotator Spin = FRotator::ZeroRotator;
		float Age = 1.f;   // 0 when thrown, 1 when gone
		float Size = 1.f;
	};
	struct FBitPool
	{
		TArray<FBit> Bits;
		int32 Next = 0;
		bool bShown = false;
	};

	void OnRunEvent(const FRunEvent& Event);
	void OnRunStateChanged(ERunState State);
	void OnSettingsChanged();
	const FBitKind& GetKind(EBit Bit) const;
	void Throw(EBit Bit, const FVector& From, const FVector& Velocity, float Size = 1.f);
	void Burst(EBit Bit, int32 Count, const FVector& From, float Speed, float Up);
	void Ring(EBit Bit, int32 Count, const FVector& From, float Speed);
	/** Finds the machine, which appears after this actor. */
	void FollowMachine();
	void OnDrillStrike(const FVector& Tip);
	void ThrowFromDrills(float DeltaSeconds);
	void OnHop(const FVector& Top);
	void Smoulder(float DeltaSeconds);
	void LightFireworks(float DeltaSeconds);
	void MoveBits(float DeltaSeconds);
	void ShowAir(float DeltaSeconds);
	/** Bits and dust in the colours of the environment around the machine. */
	void ShowLook();
	void Play(USoundBase* Sound, float Volume = 1.f, float Pitch = 1.f);
	void Vibrate(EHaptic Haptic);

	TWeakObjectPtr<ARoadCrashGameMode> GameMode;
	TWeakObjectPtr<URoadCrashSettings> Settings;
	TWeakObjectPtr<ADrillMachine> Machine;
	bool bVibrationWasOn = true;

	UPROPERTY(Transient)
	TArray<TObjectPtr<UInstancedStaticMeshComponent>> BitInstances;

	UPROPERTY(Transient)
	TObjectPtr<UAudioComponent> DrillAudio;

	UPROPERTY(Transient)
	TObjectPtr<UAudioComponent> CrumbleAudio;

	int32 StartedRun = -1;
	/** Follows the speed, with a dip while changing lanes. */
	float DrillPitch = 0.8f;

	FBitPool Pools[static_cast<int32>(EBit::Count)];
	TArray<FTransform> Scratch;
	/** For looks only, so it never disturbs the track's own random numbers. */
	FRandomStream Random;
	float RubbleDue = 0.f;
	float DustDue = 0.f;
	float DropsDue = 0.f;
	float JetDue = 0.f;
	float SmokeDue = 0.f;
	/** Seconds of smoke still to come after breaking down. */
	float SmokeLeft = 0.f;
	/** Seconds of fireworks still to come after a finish, and until the next one. */
	float FireworksLeft = 0.f;
	float FireworkDue = 0.f;
	float Density = 1.f;
	float ShownDust = -1.f;
	/** The clear air follows the sky into the next environment of a journey. */
	FLinearColor AirFrom = FLinearColor::Black;
	FLinearColor Air = FLinearColor::Black;
	float AirWay = 1.f;
	const void* ShownWeather = nullptr;
	const void* ShownEnvironment = nullptr;
	FLinearColor DustColor = FLinearColor(0.76f, 0.52f, 0.29f);
	double LastStarTime = -10.0;
	int32 StarsInARow = 0;
};
