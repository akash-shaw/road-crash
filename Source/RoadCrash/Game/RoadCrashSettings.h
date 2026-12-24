#pragma once

#include "GameFramework/SaveGame.h"
#include "Run/RunTypes.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "RoadCrashSettings.generated.h"

/** What is kept on the phone between sessions: options and best results. */
UCLASS()
class ROADCRASH_API URoadCrashSave : public USaveGame
{
	GENERATED_BODY()

public:
	/** 0, 1 or 2 for Low, Medium and High. -1 keeps the preset the phone was given. */
	UPROPERTY()
	int32 Quality = -1;

	/** 0 is off, 3 is full volume. */
	UPROPERTY()
	int32 VolumeStep = 3;

	UPROPERTY()
	bool bVibration = true;

	UPROPERTY()
	int32 BestLevelScore = 0;

	UPROPERTY()
	int32 BestEndlessScore = 0;
};

/** Owns the player's options and best results, and stores them. */
UCLASS()
class ROADCRASH_API URoadCrashSettings : public UGameInstanceSubsystem
{
	GENERATED_BODY()

public:
	static constexpr int32 MaxVolumeStep = 3;

	virtual void Initialize(FSubsystemCollectionBase& Collection) override;

	/** The quality preset in use now: 0 Low, 1 Medium, 2 High. */
	int32 GetQuality() const;
	void SetQuality(int32 Quality);
	/** Which level of detail machines and things on the road use. Low uses the simpler one. */
	int32 GetMeshLod() const { return GetQuality() == 0 ? 1 : 0; }

	int32 GetVolumeStep() const { return Save->VolumeStep; }
	void SetVolumeStep(int32 Step);
	/** 0 to 1, as a loudness factor for every sound the game plays. */
	float GetVolume() const;

	bool GetVibration() const { return Save->bVibration; }
	void SetVibration(bool bEnabled);

	int32 GetBestScore(ERunMode Mode) const;
	/** Returns true if this is a new best. */
	bool SubmitScore(ERunMode Mode, int32 Score);

	/** Quality, volume or vibration changed. */
	FSimpleMulticastDelegate OnChanged;

private:
	void ApplyQuality(int32 Quality) const;
	void ApplyFramePace(int32 FrameRate) const;
	void Store() const;

	UPROPERTY()
	TObjectPtr<URoadCrashSave> Save;
};
