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
	Count UMETA(Hidden)
};

inline bool IsObstacle(ETrackItem Item) { return Item < ETrackItem::Star; }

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
	WaterEmpty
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
