#pragma once

#include "Engine/DataAsset.h"
#include "Run/RunTypes.h"
#include "RunBalance.generated.h"

/** How one kind of obstacle behaves. Its look is chosen in the road Blueprint and has no effect on the rules. */
USTRUCT(BlueprintType)
struct FObstacleBalance
{
	GENERATED_BODY()

	/** Half of the length along the road that causes a collision. */
	UPROPERTY(EditAnywhere, Category = "Obstacle", meta = (Units = "cm", ClampMin = 1))
	float HalfLength = 50.f;

	/** Half of the width that causes a collision. */
	UPROPERTY(EditAnywhere, Category = "Obstacle", meta = (Units = "cm", ClampMin = 1))
	float HalfWidth = 85.f;

	UPROPERTY(EditAnywhere, Category = "Obstacle", meta = (ClampMin = 0))
	float Damage = 20.f;

	/** How often it is chosen, relative to the others. */
	UPROPERTY(EditAnywhere, Category = "Obstacle", meta = (ClampMin = 0))
	float Weight = 1.f;

	/** Appears once the difficulty (0 to 1) reaches this. */
	UPROPERTY(EditAnywhere, Category = "Obstacle", meta = (ClampMin = 0, ClampMax = 1))
	float MinDifficulty = 0.f;
};

/**
 * Every number that decides how the game plays. Provisional values: see Docs/GAME_DESIGN.md.
 * The game uses the asset set in the game mode Blueprint. Quality presets never change these values.
 */
UCLASS(BlueprintType)
class ROADCRASH_API URunBalance : public UDataAsset
{
	GENERATED_BODY()

public:
	URunBalance();

	// Movement

	UPROPERTY(EditAnywhere, Category = "Movement", meta = (Units = "cm", ClampMin = 100))
	float LaneWidth = 250.f;

	UPROPERTY(EditAnywhere, Category = "Movement", meta = (Units = "CentimetersPerSecond", ClampMin = 100))
	float StartSpeed = 1250.f;

	UPROPERTY(EditAnywhere, Category = "Movement", meta = (Units = "CentimetersPerSecond", ClampMin = 100))
	float MaxSpeed = 2300.f;

	/** Time to move over by one lane. */
	UPROPERTY(EditAnywhere, Category = "Movement", meta = (Units = "s", ClampMin = 0.05))
	float LaneChangeTime = 0.2f;

	/** Limits for a change that starts between lanes, as parts of the lane change time. */
	UPROPERTY(EditAnywhere, Category = "Movement", meta = (ClampMin = 0.1, ClampMax = 1))
	float ShortestLaneChange = 0.4f;

	UPROPERTY(EditAnywhere, Category = "Movement", meta = (ClampMin = 1, ClampMax = 2))
	float LongestLaneChange = 1.5f;

	/** Collision size of the machine. Smaller than it looks, so that near misses are forgiven. */
	UPROPERTY(EditAnywhere, Category = "Movement", meta = (Units = "cm", ClampMin = 1))
	float MachineHalfLength = 105.f;

	UPROPERTY(EditAnywhere, Category = "Movement", meta = (Units = "cm", ClampMin = 1))
	float MachineHalfWidth = 65.f;

	// Difficulty

	/** Distance at which difficulty, and with it speed, reaches its maximum in endless mode. */
	UPROPERTY(EditAnywhere, Category = "Difficulty", meta = (Units = "m", ClampMin = 100))
	float EndlessRampMetres = 3000.f;

	/** Endless mode only: every so far the road leads into another environment. 0: never. The game sets this for a journey. */
	UPROPERTY(EditAnywhere, Category = "Difficulty", meta = (Units = "m", ClampMin = 0))
	float StageMetres = 0.f;

	/** Free road before and after each change of environment. */
	UPROPERTY(EditAnywhere, Category = "Difficulty", meta = (Units = "m", ClampMin = 0))
	float RestMetres = 40.f;

	/** Difficulty (0 to 1) at the start of a level. */
	UPROPERTY(EditAnywhere, Category = "Difficulty", meta = (ClampMin = 0, ClampMax = 1))
	float LevelStartDifficulty = 0.f;

	/** The highest difficulty (0 to 1) in the level, reached at its end. */
	UPROPERTY(EditAnywhere, Category = "Difficulty", meta = (ClampMin = 0, ClampMax = 1))
	float LevelEndDifficulty = 0.5f;

	UPROPERTY(EditAnywhere, Category = "Difficulty", meta = (Units = "m", ClampMin = 200))
	float LevelLengthMetres = 1500.f;

	/** Parts of a level with their own pattern, in order. Empty: mixed all the way. A level definition fills this in. */
	UPROPERTY(EditAnywhere, Category = "Difficulty")
	TArray<FTrackSection> Sections;

	// Obstacles

	/** Road without obstacles at the start of a run and before the finish. */
	UPROPERTY(EditAnywhere, Category = "Obstacles", meta = (Units = "m", ClampMin = 10))
	float ClearStartMetres = 55.f;

	/** Time a player always has to see and react to a row after passing the one before, on top of the lane changes. */
	UPROPERTY(EditAnywhere, Category = "Obstacles", meta = (Units = "s", ClampMin = 0.3))
	float ReactionTime = 0.7f;

	/** Extra time between rows at difficulty 0. It shrinks to nothing at difficulty 1. */
	UPROPERTY(EditAnywhere, Category = "Obstacles", meta = (Units = "s", ClampMin = 0))
	float EasyExtraTime = 0.9f;

	/** Chance that each lane beside the safe one is blocked, at difficulty 0 and 1. At least one always is. */
	UPROPERTY(EditAnywhere, Category = "Obstacles", meta = (ClampMin = 0, ClampMax = 1))
	float BlockChanceEasy = 0.35f;

	UPROPERTY(EditAnywhere, Category = "Obstacles", meta = (ClampMin = 0, ClampMax = 1))
	float BlockChanceHard = 0.85f;

	/** Chance that the safe lane of a row is the same as before, and that it is two lanes over. Otherwise it is the next lane. */
	UPROPERTY(EditAnywhere, Category = "Obstacles", meta = (ClampMin = 0, ClampMax = 1))
	float SameLaneChance = 0.25f;

	UPROPERTY(EditAnywhere, Category = "Obstacles", meta = (ClampMin = 0, ClampMax = 1))
	float FarLaneChance = 0.15f;

	UPROPERTY(EditAnywhere, Category = "Obstacles")
	FObstacleBalance Pothole;

	UPROPERTY(EditAnywhere, Category = "Obstacles")
	FObstacleBalance Barrier;

	/** Blocks two lanes that are next to each other. */
	UPROPERTY(EditAnywhere, Category = "Obstacles")
	FObstacleBalance Pipes;

	UPROPERTY(EditAnywhere, Category = "Obstacles")
	FObstacleBalance Van;

	// Health

	UPROPERTY(EditAnywhere, Category = "Health", meta = (ClampMin = 1))
	float MaxHealth = 100.f;

	/** After a hit the machine cannot be damaged for this long. */
	UPROPERTY(EditAnywhere, Category = "Health", meta = (Units = "s", ClampMin = 0))
	float RecoveryTime = 1.2f;

	/** Speed right after a hit, as a part of normal speed. It recovers during the recovery time. */
	UPROPERTY(EditAnywhere, Category = "Health", meta = (ClampMin = 0.1, ClampMax = 1))
	float HitSpeedFactor = 0.45f;

	UPROPERTY(EditAnywhere, Category = "Health", meta = (ClampMin = 0, ClampMax = 1))
	float LowHealthFraction = 0.3f;

	// Water and dust

	UPROPERTY(EditAnywhere, Category = "Water", meta = (ClampMin = 1))
	float MaxWater = 100.f;

	UPROPERTY(EditAnywhere, Category = "Water", meta = (ClampMin = 0))
	float WaterPerSecond = 2.6f;

	UPROPERTY(EditAnywhere, Category = "Water", meta = (ClampMin = 0))
	float WaterPerBottle = 40.f;

	/** Average time between bottles. */
	UPROPERTY(EditAnywhere, Category = "Water", meta = (Units = "s", ClampMin = 1))
	float SecondsBetweenBottles = 11.f;

	UPROPERTY(EditAnywhere, Category = "Water", meta = (ClampMin = 0, ClampMax = 1))
	float LowWaterFraction = 0.25f;

	/** Dust starts to gather when water falls below this part of the tank. */
	UPROPERTY(EditAnywhere, Category = "Water", meta = (ClampMin = 0.05, ClampMax = 1))
	float DustStartsBelow = 0.5f;

	/** Dust just before the tank is empty, from 0 to 1. An empty tank goes on to 1. */
	UPROPERTY(EditAnywhere, Category = "Water", meta = (ClampMin = 0, ClampMax = 1))
	float DustAtLastDrop = 0.6f;

	UPROPERTY(EditAnywhere, Category = "Water", meta = (Units = "s", ClampMin = 0.1))
	float DustBuildTime = 3.f;

	UPROPERTY(EditAnywhere, Category = "Water", meta = (Units = "s", ClampMin = 0.1))
	float DustClearTime = 0.9f;

	/** How far the player can see at full dust. Dust is drawn to match this on every quality preset. */
	UPROPERTY(EditAnywhere, Category = "Water", meta = (Units = "cm", ClampMin = 1000))
	float FullDustSight = 4200.f;

	// Stars and score

	UPROPERTY(EditAnywhere, Category = "Score", meta = (Units = "cm", ClampMin = 100))
	float StarSpacing = 260.f;

	/** Chance that the gap before a row of obstacles holds a line of stars. */
	UPROPERTY(EditAnywhere, Category = "Score", meta = (ClampMin = 0, ClampMax = 1))
	float StarLineChance = 0.7f;

	/** Time to react after a row before the next stars, on top of the lane changes. */
	UPROPERTY(EditAnywhere, Category = "Score", meta = (Units = "s", ClampMin = 0))
	float StarDelay = 0.35f;

	/** Lines are shorter where the gap has no room. */
	UPROPERTY(EditAnywhere, Category = "Score", meta = (ClampMin = 1, ClampMax = 12))
	int32 MinStarsInLine = 3;

	UPROPERTY(EditAnywhere, Category = "Score", meta = (ClampMin = 1, ClampMax = 12))
	int32 MaxStarsInLine = 6;

	/** Stars and bottles are collected within this distance of the machine's edge. */
	UPROPERTY(EditAnywhere, Category = "Score", meta = (Units = "cm", ClampMin = 0))
	float PickupReach = 45.f;

	UPROPERTY(EditAnywhere, Category = "Score", meta = (ClampMin = 0))
	int32 PointsPerMetre = 1;

	UPROPERTY(EditAnywhere, Category = "Score", meta = (ClampMin = 0))
	int32 PointsPerStar = 10;

	// Power-ups and the toolbox

	/** Average time between power-ups. 0: none. */
	UPROPERTY(EditAnywhere, Category = "Power-ups", meta = (Units = "s", ClampMin = 0))
	float SecondsBetweenPowerUps = 24.f;

	/** Time until the first toolbox, and from one that was missed to the next. 0: none. There are no more after one was taken. */
	UPROPERTY(EditAnywhere, Category = "Power-ups", meta = (Units = "s", ClampMin = 0))
	float SecondsBetweenToolboxes = 55.f;

	UPROPERTY(EditAnywhere, Category = "Power-ups", meta = (Units = "s", ClampMin = 1))
	float WaterJetTime = 6.f;

	UPROPERTY(EditAnywhere, Category = "Power-ups", meta = (Units = "s", ClampMin = 1))
	float MagnetTime = 8.f;

	/** Stars this far ahead are pulled to the machine. */
	UPROPERTY(EditAnywhere, Category = "Power-ups", meta = (Units = "cm", ClampMin = 100))
	float MagnetReach = 1600.f;

	/** Protection after the bumper has broken an obstacle, so that a second one in the same row does no damage. */
	UPROPERTY(EditAnywhere, Category = "Power-ups", meta = (Units = "s", ClampMin = 0))
	float BumperProtection = 0.8f;

	/** Health and at least this much water after a repair, as parts of the full amounts. */
	UPROPERTY(EditAnywhere, Category = "Power-ups", meta = (ClampMin = 0.1, ClampMax = 1))
	float RepairedFraction = 0.5f;

	UPROPERTY(EditAnywhere, Category = "Power-ups", meta = (Units = "s", ClampMin = 0))
	float RepairProtection = 2.f;

	const FObstacleBalance& GetObstacle(ETrackItem Item) const;
	/** The section of a level at this distance, or null. */
	const FTrackSection* SectionAt(ERunMode Mode, double Distance) const;

	/** Where the free road ends that a row from Start to End would stand in, or 0 if it stands in none. */
	double RestAfter(ERunMode Mode, double Start, double End) const;

	double LaneOffset(double Lane) const { return (Lane - RoadCrash::CentreLane) * LaneWidth; }
	double LevelLength() const { return LevelLengthMetres * RoadCrash::CmPerMetre; }

	/** 0 to 1. Depends only on mode and distance, so a seed always gives the same track. */
	float DifficultyAt(ERunMode Mode, double Distance) const;
	float SpeedAt(ERunMode Mode, double Distance) const;

#if WITH_EDITOR
	virtual EDataValidationResult IsDataValid(class FDataValidationContext& Context) const override;
#endif
};
