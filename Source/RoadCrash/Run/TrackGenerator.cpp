#include "Run/TrackGenerator.h"

#include "Run/RunBalance.h"

void FTrackGenerator::Reset(const URunBalance& InBalance, ERunMode InMode, int32 Seed)
{
	Balance = &InBalance;
	Mode = InMode;
	Random.Initialize(Seed);
	Items.Reset(128);
	Rows.Reset(32);
	LastRowEnd = Balance->ClearStartMetres * RoadCrash::CmPerMetre;
	NextWater = Balance->SpeedAt(Mode, 0.0) * Balance->SecondsBetweenBottles;
	SafeLane = RoadCrash::CentreLane;
	NextId = 1;
	bFinished = false;
	++Revision;
}

void FTrackGenerator::SkipTo(double Distance)
{
	Items.Reset();
	Rows.Reset();
	LastRowEnd = Distance + Balance->ClearStartMetres * RoadCrash::CmPerMetre;
	NextWater = LastRowEnd;
	++Revision;
}

void FTrackGenerator::GenerateTo(double Distance)
{
	while (!bFinished && LastRowEnd < Distance)
	{
		AddRow();
	}
}

void FTrackGenerator::RemoveBefore(double Distance)
{
	const int32 Removed = Items.RemoveAll([this, Distance](const FTrackItem& Item)
	{
		const double HalfLength = IsObstacle(Item.Type) ? Balance->GetObstacle(Item.Type).HalfLength : 0.0;
		return Item.Distance + HalfLength < Distance;
	});
	Rows.RemoveAll([Distance](const FTrackRow& Row) { return Row.End < Distance; });
	if (Removed > 0)
	{
		++Revision;
	}
}

void FTrackGenerator::RemoveAt(int32 Index)
{
	Items.RemoveAt(Index, EAllowShrinking::No);
	++Revision;
}

void FTrackGenerator::AddItem(ETrackItem Type, double Distance, double Offset)
{
	Items.Add({NextId++, Type, Distance, Offset});
	++Revision;
}

ETrackItem FTrackGenerator::ChooseObstacle(float Difficulty, bool bAllowPipes)
{
	const ETrackItem Types[] = {ETrackItem::Pothole, ETrackItem::Barrier, ETrackItem::Van, ETrackItem::Pipes};
	float Weights[UE_ARRAY_COUNT(Types)] = {};
	float Total = 0.f;
	for (int32 Index = 0; Index < UE_ARRAY_COUNT(Types); ++Index)
	{
		const FObstacleBalance& Obstacle = Balance->GetObstacle(Types[Index]);
		const bool bAllowed = Difficulty >= Obstacle.MinDifficulty && (bAllowPipes || Types[Index] != ETrackItem::Pipes);
		Weights[Index] = bAllowed ? Obstacle.Weight : 0.f;
		Total += Weights[Index];
	}
	float Pick = Random.FRand() * Total;
	for (int32 Index = 0; Index < UE_ARRAY_COUNT(Types); ++Index)
	{
		if (Weights[Index] > 0.f && Pick <= Weights[Index])
		{
			return Types[Index];
		}
		Pick -= Weights[Index];
	}
	return ETrackItem::Barrier;
}

void FTrackGenerator::AddRow()
{
	const float Difficulty = Balance->DifficultyAt(Mode, LastRowEnd);
	// Speed rises with distance. Looking a little ahead keeps the promised time true for the whole gap.
	const double Speed = Balance->SpeedAt(Mode, LastRowEnd + 10000.0);

	// A new safe lane: often the same, usually the next one, sometimes all the way across.
	const int32 PreviousLane = SafeLane;
	const float LaneRoll = Random.FRand();
	int32 NewLane = PreviousLane;
	if (LaneRoll > Balance->SameLaneChance)
	{
		const int32 Step = LaneRoll > 1.f - Balance->FarLaneChance ? 2 : 1;
		const int32 Direction = Random.FRand() < 0.5f ? -1 : 1;
		NewLane = FMath::Clamp(PreviousLane + Step * Direction, 0, RoadCrash::NumLanes - 1);
		if (NewLane == PreviousLane)
		{
			NewLane = FMath::Clamp(PreviousLane - Step * Direction, 0, RoadCrash::NumLanes - 1);
		}
	}
	const int32 LaneChanges = FMath::Abs(NewLane - PreviousLane);

	// Which obstacles stand in the other lanes?
	struct FPlaced { ETrackItem Type; double Offset; };
	TArray<FPlaced, TInlineAllocator<RoadCrash::NumLanes>> Placed;
	const float BlockChance = FMath::Lerp(Balance->BlockChanceEasy, Balance->BlockChanceHard, Difficulty);
	TArray<int32, TInlineAllocator<RoadCrash::NumLanes>> Blocked;
	for (int32 Lane = 0; Lane < RoadCrash::NumLanes; ++Lane)
	{
		if (Lane != NewLane && Random.FRand() < BlockChance)
		{
			Blocked.Add(Lane);
		}
	}
	if (Blocked.IsEmpty())
	{
		// Block the lane the player is likely to be in, so that every row asks for a decision.
		Blocked.Add(PreviousLane != NewLane ? PreviousLane : (NewLane == RoadCrash::CentreLane ? (Random.FRand() < 0.5f ? 0 : 2) : RoadCrash::CentreLane));
	}
	const bool bPipesFit = Blocked.Num() == 2 && Blocked[1] - Blocked[0] == 1;
	const ETrackItem First = ChooseObstacle(Difficulty, bPipesFit);
	if (First == ETrackItem::Pipes)
	{
		Placed.Add({First, Balance->LaneOffset(0.5 * (Blocked[0] + Blocked[1]))});
	}
	else
	{
		Placed.Add({First, Balance->LaneOffset(Blocked[0])});
		for (int32 Index = 1; Index < Blocked.Num(); ++Index)
		{
			Placed.Add({ChooseObstacle(Difficulty, false), Balance->LaneOffset(Blocked[Index])});
		}
	}
	double HalfLength = 0.0;
	for (const FPlaced& Obstacle : Placed)
	{
		HalfLength = FMath::Max<double>(HalfLength, Balance->GetObstacle(Obstacle.Type).HalfLength);
	}

	// The gap: the machine's own length, then time to react and to change lanes, then extra time while it is easy.
	const double Extra = Balance->EasyExtraTime * (1.0 - Difficulty) * Random.FRandRange(0.6f, 1.4f);
	const double Time = Balance->ReactionTime + LaneChanges * Balance->LaneChangeTime + Extra;
	const double Start = LastRowEnd + 2.0 * Balance->MachineHalfLength + Speed * Time;
	const double Centre = Start + HalfLength;
	const double End = Centre + HalfLength;

	if (Mode == ERunMode::Level && End > Balance->LevelLength() - Balance->ClearStartMetres * RoadCrash::CmPerMetre)
	{
		bFinished = true;
		return;
	}

	for (const FPlaced& Obstacle : Placed)
	{
		AddItem(Obstacle.Type, Centre, Obstacle.Offset);
	}

	// Collectibles stand on the safe lane, after the point where the player must have changed to it.
	const double SafeOffset = Balance->LaneOffset(NewLane);
	const bool bWater = Centre >= NextWater;
	if (bWater)
	{
		AddItem(ETrackItem::Water, Centre, SafeOffset);
		NextWater += Balance->SpeedAt(Mode, Centre) * Balance->SecondsBetweenBottles;
	}
	if (Random.FRand() < Balance->StarLineChance)
	{
		const double Last = bWater ? Centre - Balance->StarSpacing : Centre;
		const double Earliest = LastRowEnd + 2.0 * Balance->MachineHalfLength + Speed * (Balance->StarDelay + LaneChanges * Balance->LaneChangeTime);
		const int32 Wanted = Random.RandRange(FMath::Min(Balance->MinStarsInLine, Balance->MaxStarsInLine), Balance->MaxStarsInLine);
		for (int32 Index = 0; Index < Wanted && Last - Index * Balance->StarSpacing > Earliest; ++Index)
		{
			AddItem(ETrackItem::Star, Last - Index * Balance->StarSpacing, SafeOffset);
		}
	}

	Rows.Add({Start, End, NewLane});
	SafeLane = NewLane;
	LastRowEnd = End;
}
