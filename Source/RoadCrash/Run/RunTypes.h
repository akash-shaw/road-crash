#pragma once

#include "CoreMinimal.h"
#include "RunTypes.generated.h"

/** Lanes are numbered from left to right: 0, 1, 2. */
namespace RoadCrash
{
	constexpr int32 NumLanes = 3;
	constexpr int32 CentreLane = 1;
	constexpr double CmPerMetre = 100.0;
}

UENUM(BlueprintType)
enum class ERunMode : uint8
{
	Level,
	Endless
};

UENUM(BlueprintType)
enum class ERunState : uint8
{
	/** Choosing a mode. No run is active. */
	Menu,
	Running,
	Paused,
	/** Health reached zero. */
	Failed,
	/** The finish of a level was reached. */
	Completed
};

/** Everything that can stand on the road. The obstacles come first. */
UENUM(BlueprintType)
enum class ETrackItem : uint8
{
	Pothole,
	Barrier,
	Pipes,
	Van,
	Star,
	Water,
	/** Clears the dust and drills without using water for a while. */
	WaterJet,
	/** The next obstacle does no damage. */
	Bumper,
	/** Pulls stars in from every lane for a while. */
	Magnet,
	/** Repairs the machine once, when it would break down. */
	Toolbox,
	Count UMETA(Hidden)
};

inline bool IsObstacle(ETrackItem Item) { return Item < ETrackItem::Star; }
inline bool IsPowerUp(ETrackItem Item) { return Item >= ETrackItem::WaterJet && Item <= ETrackItem::Magnet; }

/** How the safe lane moves from row to row in a part of a level. */
UENUM(BlueprintType)
enum class ETrackPattern : uint8
{
	/** Any lane, as in endless mode. */
	Mixed,
	/** One lane over at every row, back and forth across the road. */
	Slalom,
	/** Both other lanes are blocked. The way through stays for three rows, then shifts. */
	Corridor,
	/** From one edge of the road to the other. */
	Crossing,
	/** Out to one side, back to the middle, then out to the other side. */
	Weave,
	/** A moment of rest: one obstacle in a row, and the way through changes little. */
	Breather
};

/** One part of a level. */
USTRUCT(BlueprintType)
struct FTrackSection
{
	GENERATED_BODY()

	/** Where it ends, as a part of the level. */
	UPROPERTY(EditAnywhere, Category = "Section", meta = (ClampMin = 0, ClampMax = 1))
	float Until = 1.f;

	UPROPERTY(EditAnywhere, Category = "Section")
	ETrackPattern Pattern = ETrackPattern::Mixed;

	/** This obstacle is chosen far more often. Count: no preference. */
	UPROPERTY(EditAnywhere, Category = "Section")
	ETrackItem Favourite = ETrackItem::Count;
};

/** Something that happened in the run. Visuals, sound and UI react to these; rules never wait for them. */
enum class ERunEvent : uint8
{
	StarCollected,
	WaterCollected,
	ObstacleHit,
	/** Broken while recovering from an earlier hit: no damage. */
	ObstacleSmashed,
	LaneChanged,
	LowHealth,
	LowWater,
	WaterEmpty,
	/** Item says which one. */
	PowerUpCollected,
	PowerUpEnded,
	/** An obstacle was broken by the bumper instead of doing damage. */
	BumperUsed,
	ToolboxCollected,
	/** The toolbox repaired a machine that had just lost all health. */
	Repaired
};

struct FRunEvent
{
	ERunEvent Type = ERunEvent::StarCollected;
	/** For items: which one, and its position as distance along the road and sideways offset, in cm. */
	ETrackItem Item = ETrackItem::Count;
	double Distance = 0.0;
	double Offset = 0.0;
	/** Lane changes: -1 left, 1 right. */
	int32 Direction = 0;
};

/** What a run has achieved, for goals and missions. Also valid while it is still going on. */
struct FRunSummary
{
	ERunMode Mode = ERunMode::Level;
	bool bCompleted = false;
	int32 Score = 0;
	int32 Metres = 0;
	int32 Stars = 0;
	/** All stars of the level, 0 in endless mode. */
	int32 StarsInLevel = 0;
	int32 Hits = 0;
	float HealthFraction = 1.f;
	/** The least water at any time, as a part of the tank. */
	float LowestWater = 1.f;
	/** UMachineDefinition::Id */
	FName Machine;
};
