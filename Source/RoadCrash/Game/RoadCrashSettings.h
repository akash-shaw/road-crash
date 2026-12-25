#pragma once

#include "GameFramework/SaveGame.h"
#include "Progress/PlayerProgress.h"
#include "Progress/SaveStore.h"
#include "Run/RunTypes.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "RoadCrashSettings.generated.h"

class UCampaign;
class ULevelDefinition;
class UMachineDefinition;

/**
 * What is kept on the phone between sessions: options, best results and progress. Only add to it. An older file simply
 * lacks what is new, and Upgrade fills that in.
 */
UCLASS()
class ROADCRASH_API URoadCrashSave : public USaveGame
{
	GENERATED_BODY()

public:
	static constexpr int32 CurrentVersion = 4;

	/** 0 in files from before it existed: the accepted first version, with one level and endless mode. */
	UPROPERTY()
	int32 Version = 0;

	/** Goes up with every save, so that the newer of two whole files can be told. */
	UPROPERTY()
	int32 SaveCount = 0;

	/** 0, 1 or 2 for Low, Medium and High. -1 keeps the preset the phone was given. */
	UPROPERTY()
	int32 Quality = -1;

	/** 0 is off, 3 is full volume. */
	UPROPERTY()
	int32 VolumeStep = 3;

	/** The same for music. Since version 3. */
	UPROPERTY()
	int32 MusicStep = 3;

	UPROPERTY()
	bool bVibration = true;

	/** Short explanations for new players, and those that were shown. Since version 4. */
	UPROPERTY()
	bool bTips = true;

	UPROPERTY()
	TSet<FName> SeenTips;

	UPROPERTY()
	int32 BestLevelScore = 0;   // version 0 only; now in Progress.Levels

	UPROPERTY()
	int32 BestEndlessScore = 0;

	UPROPERTY()
	int32 BestJourneyScore = 0;

	UPROPERTY()
	FPlayerProgress Progress;

	/** Brings a file of an older version up to date, without losing anything. FirstLevel is the level that version 0 had. */
	void Upgrade(FName FirstLevel);
};

/** Owns the player's saved game: options, best results and progress. */
UCLASS()
class ROADCRASH_API URoadCrashSettings : public UGameInstanceSubsystem
{
	GENERATED_BODY()

public:
	static constexpr int32 MaxVolumeStep = 3;

	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual void Deinitialize() override;

	/** The quality preset in use now: 0 Low, 1 Medium, 2 High. */
	int32 GetQuality() const;
	void SetQuality(int32 Quality);
	/** Which level of detail machines and things on the road use. Low uses the simpler one. */
	int32 GetMeshLod() const { return GetQuality() == 0 ? 1 : 0; }

	int32 GetVolumeStep() const { return Save->VolumeStep; }
	void SetVolumeStep(int32 Step);
	/** 0 to 1, as a loudness factor for every sound except music. */
	float GetVolume() const;

	int32 GetMusicStep() const { return Save->MusicStep; }
	void SetMusicStep(int32 Step);
	float GetMusicVolume() const;

	bool GetVibration() const { return Save->bVibration; }
	void SetVibration(bool bEnabled);
	bool GetTips() const { return Save->bTips; }
	/** Switching them on shows all of them again. */
	void SetTips(bool bEnabled);
	bool WantsTip(FName Id) const { return Save->bTips && !Save->SeenTips.Contains(Id); }
	/** Remembers it. The file is written later, by KeepTips or with anything else, because this happens in the middle of a run. */
	void TipShown(FName Id);
	void KeepTips();

	/** The road through one environment, or the journey through all of them. */
	int32 GetBestEndlessScore(bool bJourney = false) const { return bJourney ? Save->BestJourneyScore : Save->BestEndlessScore; }

	const FPlayerProgress& GetProgress() const { return Save->Progress; }
	/** Whether the saved game could be read at the start. */
	ESaveState GetSaveState() const { return SaveState; }

	/** Records a run that has ended, and saves. Level is null in endless mode. */
	FRunRewards SubmitRun(const UCampaign& Campaign, const ULevelDefinition* Level, const FRunSummary& Run, bool bJourney = false);

	/** Writes the file as if this endless run had ended, in case Android ends the app. Nothing changes in the running game. */
	void KeepSafe(const UCampaign& Campaign, const FRunSummary& Run, bool bJourney);
	bool Buy(const UMachineDefinition& Definition, int32 Skin);
	bool Choose(const UMachineDefinition& Definition, int32 Skin);
#if !UE_BUILD_SHIPPING
	/** For testing: puts something into the progress and saves it. */
	void ChangeProgress(TFunctionRef<void(FPlayerProgress&)> Change);
#endif

	/** Quality, volume or vibration changed. */
	FSimpleMulticastDelegate OnChanged;
	/** Stars, crowns, purchases or the chosen machine changed. */
	FSimpleMulticastDelegate OnProgressChanged;

private:
	void ApplyQuality(int32 Quality) const;
	void ApplyFramePace(int32 FrameRate) const;
	void Store() const;

	UPROPERTY()
	TObjectPtr<URoadCrashSave> Save;

	FString Slot;
	ESaveState SaveState = ESaveState::None;
	mutable bool bTipsToStore = false;   // Store is const
};
