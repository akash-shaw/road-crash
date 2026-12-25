#pragma once

#include "Components/ActorComponent.h"
#include "Run/RunTypes.h"
#include "RunSoundscape.generated.h"

class ARoadCrashGameMode;
class UAudioComponent;
class URoadCrashSettings;
class USoundBase;

/** One thing that plays for a long time, and changes softly into another. Uses two players in turn, so nothing is created during a run. */
USTRUCT()
struct FSoundLayer
{
	GENERATED_BODY()

	UPROPERTY(Transient)
	TObjectPtr<UAudioComponent> Players[2];

	UPROPERTY(Transient)
	TObjectPtr<USoundBase> Sound;

	int32 Front = 0;
	float Volume = -1.f;

	void Change(USoundBase* NewSound, float FadeSeconds, float StartTime = 0.f);
	void SetVolume(float NewVolume);
	bool IsPlaying() const;
};

/**
 * Music, the air of the environment, and the sound of its weather. All of it is chosen by assets: the environment has its
 * music and its air, the weather adds rain, crickets or wind. It follows the run and decides nothing.
 */
UCLASS()
class ROADCRASH_API URunSoundscape : public UActorComponent
{
	GENERATED_BODY()

public:
	URunSoundscape();

	virtual void BeginPlay() override;
	virtual void TickComponent(float DeltaSeconds, ELevelTick TickType, FActorComponentTickFunction* Function) override;

	/** Where to go on in a loop that was left after this many seconds: at the next of its four parts, so that a restart is never the same bar again. */
	static float NextPart(float Heard, float Duration);

protected:
	UPROPERTY(EditDefaultsOnly, Category = "Sound")
	TObjectPtr<USoundBase> MenuMusic;

	UPROPERTY(EditDefaultsOnly, Category = "Sound", meta = (ClampMin = 0, ClampMax = 1))
	float MusicVolume = 0.5f;

	/** Part of the music's volume during a pause. */
	UPROPERTY(EditDefaultsOnly, Category = "Sound", meta = (ClampMin = 0, ClampMax = 1))
	float PausedPart = 0.35f;

	/** The ending of a run plays alone for this long. */
	UPROPERTY(EditDefaultsOnly, Category = "Sound", meta = (Units = "s", ClampMin = 0))
	float QuietAfterRun = 3.4f;

	UPROPERTY(EditDefaultsOnly, Category = "Sound", meta = (ClampMin = 0, ClampMax = 1))
	float AirVolume = 0.75f;

	/** Thunder and the like, some seconds apart. */
	UPROPERTY(EditDefaultsOnly, Category = "Sound")
	FVector2D SecondsBetweenStrikes = FVector2D(11.0, 24.0);

private:
	void OnRunStateChanged(ERunState State);
	void ShowVolumes(float DeltaSeconds);
	void FollowPlace();

	TWeakObjectPtr<ARoadCrashGameMode> GameMode;
	TWeakObjectPtr<URoadCrashSettings> Settings;

	UPROPERTY(Transient)
	FSoundLayer Music;

	UPROPERTY(Transient)
	FSoundLayer Air;

	UPROPERTY(Transient)
	FSoundLayer Weather;

	/** How long each piece of music has been heard during runs. */
	TMap<const USoundBase*, float> Heard;
	/** 1 in a run, less during a pause. Moves softly. */
	float Part = 1.f;
	/** Seconds until the music of the menu comes back on the result screen. */
	float Quiet = 0.f;
	float UntilStrike = 8.f;
};
