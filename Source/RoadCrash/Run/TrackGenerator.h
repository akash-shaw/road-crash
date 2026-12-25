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

	/** Moves a star sideways towards the machine. */
	void PullStar(int32 Index, double Offset) { Items[Index].Offset = Offset; }

	/** No more toolboxes in this run, not even those already on the road. */
	void RemoveToolboxes();

	/** Every star placed since Reset. */
	int32 GetStarsPlaced() const { return StarsPlaced; }
	/** All stars of a level. It builds the level once from start to finish and throws it away. */
	static int32 CountStars(const URunBalance& Balance, int32 Seed);

	/** Sorted by the distance at which rows were made; nearly, but not exactly, by position. */
	const TArray<FTrackItem>& GetItems() const { return Items; }
	const TArray<FTrackRow>& GetRows() const { return Rows; }

	/** Changes whenever items are added or removed. */
	uint32 GetRevision() const { return Revision; }

private:
	void AddRow();
	int32 ChooseSafeLane(const FTrackSection* Section);
	/** The power-up or toolbox that is due at this place, or Count. */
	ETrackItem ChooseExtra(double Distance);
	void AddItem(ETrackItem Type, double Distance, double Offset);
	ETrackItem ChooseObstacle(float Difficulty, bool bAllowPipes, ETrackItem Favourite);

	const URunBalance* Balance = nullptr;
	ERunMode Mode = ERunMode::Endless;
	FRandomStream Random;
	/** For power-ups only, so that switching them on or off leaves everything else where it was. */
	FRandomStream ExtraRandom;
	TArray<FTrackItem> Items;
	TArray<FTrackRow> Rows;
	double LastRowEnd = 0.0;
	double NextWater = 0.0;
	double NextPowerUp = 0.0;
	double NextToolbox = 0.0;
	bool bToolboxes = true;
	ETrackItem LastPowerUp = ETrackItem::Count;
	int32 Sweep = 1;
	int32 RowsInCorridor = 0;
	int32 StarsPlaced = 0;
	int32 SafeLane = RoadCrash::CentreLane;
	int32 NextId = 1;
	uint32 Revision = 0;
	bool bFinished = false;
};
