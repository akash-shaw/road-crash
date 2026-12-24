#pragma once

#include "Run/RunTypes.h"

class URunBalance;

/** One obstacle or collectible on the road. */
struct FTrackItem
{
	int32 Id = 0;
	ETrackItem Type = ETrackItem::Star;
	/** Centre, in cm along the road and sideways from its middle. */
	double Distance = 0.0;
	double Offset = 0.0;
};

/** Obstacles that share one stretch of road, and the lane that is always free there. */
struct FTrackRow
{
	double Start = 0.0;
	double End = 0.0;
	int32 SafeLane = RoadCrash::CentreLane;
};

/**
 * Places obstacles and collectibles ahead of the player. The same seed and mode always give the same track.
 *
 * Fairness: each row has a safe lane. The gap before the row is long enough, at the speed of that place, to see the row,
 * react, and change from the previous safe lane to this one. So a safe route always exists that a player can follow.
 */
class ROADCRASH_API FTrackGenerator
{
public:
	void Reset(const URunBalance& InBalance, ERunMode InMode, int32 Seed);

	/** Clears the track and continues from further along. For tests of long runs. */
	void SkipTo(double Distance);

	/** Adds rows until the track is filled up to this distance. */
	void GenerateTo(double Distance);

	/** Forgets everything that ended before this distance. */
	void RemoveBefore(double Distance);

	/** Removes one item, because it was collected or hit. */
	void RemoveAt(int32 Index);

	/** Sorted by the distance at which rows were made; nearly, but not exactly, by position. */
	const TArray<FTrackItem>& GetItems() const { return Items; }
	const TArray<FTrackRow>& GetRows() const { return Rows; }

	/** Changes whenever items are added or removed. */
	uint32 GetRevision() const { return Revision; }

private:
	void AddRow();
	void AddItem(ETrackItem Type, double Distance, double Offset);
	ETrackItem ChooseObstacle(float Difficulty, bool bAllowPipes);

	const URunBalance* Balance = nullptr;
	ERunMode Mode = ERunMode::Endless;
	FRandomStream Random;
	TArray<FTrackItem> Items;
	TArray<FTrackRow> Rows;
	double LastRowEnd = 0.0;
	double NextWater = 0.0;
	int32 SafeLane = RoadCrash::CentreLane;
	int32 NextId = 1;
	uint32 Revision = 0;
	bool bFinished = false;
};
