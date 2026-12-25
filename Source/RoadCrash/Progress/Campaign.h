#pragma once

#include "Engine/DataAsset.h"
#include "Run/RunTypes.h"
#include "Campaign.generated.h"

class UEnvironmentDefinition;
class URunBalance;
class UWeatherDefinition;

UENUM(BlueprintType)
enum class EObjective : uint8
{
	/** Finish without losing health. A bumper that breaks an obstacle is fine. */
	NoHits,
	/** Collect Amount stars. */
	Stars,
	/** Finish with at least this part of the health. */
	Health,
	/** Water never falls below this part of the tank. */
	Water,
	/** Finish with one machine. */
	Machine
};

enum class EMissionState : uint8
{
	/** Still possible, or simply not reached yet. */
	Open,
	/** Cannot be reached any more in this run. */
	Missed,
	Done
};

/** An optional task in a level. It pays once. */
USTRUCT(BlueprintType)
struct ROADCRASH_API FMission
{
	GENERATED_BODY()

	/** Never change it after a release: it is written into saved games. */
	UPROPERTY(EditAnywhere, Category = "Mission")
	FName Id;

	UPROPERTY(EditAnywhere, Category = "Mission")
	EObjective Objective = EObjective::NoHits;

	/** A number of stars, or a part from 0 to 1. */
	UPROPERTY(EditAnywhere, Category = "Mission", meta = (ClampMin = 0))
	float Amount = 0.f;

	UPROPERTY(EditAnywhere, Category = "Mission")
	FName Machine;

	UPROPERTY(EditAnywhere, Category = "Mission", meta = (ClampMin = 0))
	int32 Crowns = 1;

	FText Describe() const;
	EMissionState Judge(const FRunSummary& Run) const;
};

/** What the player can reach in every level, besides its missions. The numbers are bits of FLevelRecord::Goals. */
enum class ELevelGoal : uint8
{
	Finish = 1,
	Health = 2,
	Stars = 4
};

/** One level: numbers and choices only. The rules, the road and the screens are the same for all of them. */
UCLASS(BlueprintType)
class ROADCRASH_API ULevelDefinition : public UDataAsset
{
	GENERATED_BODY()

public:
	/** Never change it after a release: it is written into saved games. */
	UPROPERTY(EditAnywhere, Category = "Level")
	FName Id;

	UPROPERTY(EditAnywhere, Category = "Level")
	FText Name;

	/** One short line for the level screen: what is special here. */
	UPROPERTY(EditAnywhere, Category = "Level")
	FText Hint;

	/** The track is the same every time, so a level can be learned. */
	UPROPERTY(EditAnywhere, Category = "Track", meta = (ClampMin = 1))
	int32 Seed = 1;

	UPROPERTY(EditAnywhere, Category = "Track", meta = (Units = "m", ClampMin = 200))
	float LengthMetres = 1500.f;

	/** Difficulty from 0 to 1. Speed, gaps and closed lanes all follow it. */
	UPROPERTY(EditAnywhere, Category = "Track", meta = (ClampMin = 0, ClampMax = 1))
	float StartDifficulty = 0.f;

	UPROPERTY(EditAnywhere, Category = "Track", meta = (ClampMin = 0, ClampMax = 1))
	float EndDifficulty = 0.5f;

	UPROPERTY(EditAnywhere, Category = "Track")
	TArray<FTrackSection> Sections;

	UPROPERTY(EditAnywhere, Category = "Track", meta = (ClampMin = 0, ClampMax = 1))
	float StarLineChance = 0.7f;

	UPROPERTY(EditAnywhere, Category = "Track", meta = (Units = "s", ClampMin = 5))
	float SecondsBetweenBottles = 11.f;

	/** 0: none. */
	UPROPERTY(EditAnywhere, Category = "Track", meta = (Units = "s", ClampMin = 0))
	float SecondsBetweenPowerUps = 0.f;

	/** 0: none. */
	UPROPERTY(EditAnywhere, Category = "Track", meta = (Units = "s", ClampMin = 0))
	float SecondsBetweenToolboxes = 0.f;

	UPROPERTY(EditAnywhere, Category = "Look")
	TObjectPtr<UWeatherDefinition> Weather;

	/** Roadside sections of the environment, in order, each 30 m long. After the last one they start again. */
	UPROPERTY(EditAnywhere, Category = "Look")
	TArray<FName> Roadside;

	UPROPERTY(EditAnywhere, Category = "Rewards")
	TArray<FMission> Missions;

	/** For finishing it for the first time. */
	UPROPERTY(EditAnywhere, Category = "Rewards", meta = (ClampMin = 0))
	int32 Crowns = 1;

	/** Writes what is special about this level into a machine's own copy of the balance. */
	void ApplyTo(URunBalance& Balance) const;

#if WITH_EDITOR
	virtual EDataValidationResult IsDataValid(class FDataValidationContext& Context) const override;
#endif
};

/** One environment of the campaign. Without levels it is only announced, and nothing in it can be played. */
USTRUCT(BlueprintType)
struct FCampaignEnvironment
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, Category = "Environment")
	FName Id;

	UPROPERTY(EditAnywhere, Category = "Environment")
	FText Name;

	/** Loaded when it is chosen, because its meshes should not all be in memory once there are seven of them. */
	UPROPERTY(EditAnywhere, Category = "Environment")
	TSoftObjectPtr<UEnvironmentDefinition> Environment;

	UPROPERTY(EditAnywhere, Category = "Environment")
	TArray<TObjectPtr<ULevelDefinition>> Levels;
};

/** The whole campaign, and the rewards that belong to no single level. */
UCLASS(BlueprintType)
class ROADCRASH_API UCampaign : public UDataAsset
{
	GENERATED_BODY()

public:
	UPROPERTY(EditAnywhere, Category = "Campaign")
	TArray<FCampaignEnvironment> Environments;

	/** The weathers of endless mode, one for each run in turn. */
	UPROPERTY(EditAnywhere, Category = "Campaign")
	TArray<TObjectPtr<UWeatherDefinition>> EndlessWeathers;

	UPROPERTY(EditAnywhere, Category = "Goals", meta = (ClampMin = 0, ClampMax = 1))
	float HealthGoal = 0.5f;

	/** Part of the stars on the road. */
	UPROPERTY(EditAnywhere, Category = "Goals", meta = (ClampMin = 0, ClampMax = 1))
	float StarGoal = 0.7f;

	/** Stars needed in one environment before the next one opens. */
	UPROPERTY(EditAnywhere, Category = "Goals", meta = (ClampMin = 0))
	int32 StarsToGoOn = 9;

	UPROPERTY(EditAnywhere, Category = "Rewards", meta = (ClampMin = 0))
	int32 CrownsForAllStars = 3;

	/** One crown for each new record of this length in endless mode. */
	UPROPERTY(EditAnywhere, Category = "Rewards", meta = (Units = "m", ClampMin = 100))
	int32 EndlessRecordMetres = 1000;

	UPROPERTY(EditAnywhere, Category = "Rewards", meta = (ClampMin = 0))
	int32 EndlessCrowns = 10;

	const ULevelDefinition* FindLevel(FName Id) const;
	/** Index of the environment that holds this level, or INDEX_NONE. */
	int32 EnvironmentOf(FName Level) const;
	/** Its number, counted from 1 through all environments. 0: not in the campaign. */
	int32 NumberOf(FName Level) const;
	int32 NumLevels() const;
	/** The level after this one, also across environments, or null after the last one that exists. */
	const ULevelDefinition* LevelAfter(FName Id) const;
	/** The very first level. */
	const ULevelDefinition* FirstLevel() const;

	/** ELevelGoal bits reached by this run. None for a run that did not finish. */
	uint8 GoalsOf(const FRunSummary& Run) const;
	/** Stars to collect for the star goal. */
	int32 StarsNeeded(int32 StarsInLevel) const { return FMath::CeilToInt32(StarGoal * StarsInLevel - UE_KINDA_SMALL_NUMBER); }

#if WITH_EDITOR
	virtual EDataValidationResult IsDataValid(class FDataValidationContext& Context) const override;
#endif
};
