#include "Run/TrackGenerator.h"

#include "Run/RunBalance.h"

void FTrackGenerator::Reset(const URunBalance& InBalance, ERunMode InMode, int32 Seed)
{
	Balance = &InBalance;
	Mode = InMode;
	Random.Initialize(Seed);
	ExtraRandom.Initialize(Seed ^ 0x5EED);
	Items.Reset(128);
	Rows.Reset(32);
	LastRowEnd = Balance->ClearStartMetres * RoadCrash::CmPerMetre;
	NextWater = Balance->SpeedAt(Mode, 0.0) * Balance->SecondsBetweenBottles;
	NextPowerUp = Balance->SpeedAt(Mode, 0.0) * Balance->SecondsBetweenPowerUps * 0.6;
	NextToolbox = Balance->SpeedAt(Mode, 0.0) * Balance->SecondsBetweenToolboxes;
	bToolboxes = true;
	LastPowerUp = ETrackItem::Count;
	Sweep = 1;
	RowsInCorridor = 0;
	StarsPlaced = 0;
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
	NextWater = NextPowerUp = LastRowEnd;
	NextToolbox = LastRowEnd + Balance->SpeedAt(Mode, LastRowEnd) * Balance->SecondsBetweenToolboxes;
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

void FTrackGenerator::RemoveToolboxes()
{
	bToolboxes = false;
	if (Items.RemoveAll([](const FTrackItem& Item) { return Item.Type == ETrackItem::Toolbox; }) > 0)
	{
		++Revision;
	}
}

int32 FTrackGenerator::CountStars(const URunBalance& Balance, int32 Seed)
{
	FTrackGenerator Whole;
	Whole.Reset(Balance, ERunMode::Level, Seed);
	Whole.GenerateTo(Balance.LevelLength());
	return Whole.StarsPlaced;
}

void FTrackGenerator::AddItem(ETrackItem Type, double Distance, double Offset)
{
	StarsPlaced += Type == ETrackItem::Star;
	Items.Add({NextId++, Type, Distance, Offset});
	++Revision;
}

ETrackItem FTrackGenerator::ChooseObstacle(float Difficulty, bool bAllowPipes, ETrackItem Favourite)
{
	const ETrackItem Types[] = {ETrackItem::Pothole, ETrackItem::Barrier, ETrackItem::Van, ETrackItem::Pipes};
	float Weights[UE_ARRAY_COUNT(Types)] = {};
	float Total = 0.f;
	for (int32 Index = 0; Index < UE_ARRAY_COUNT(Types); ++Index)
	{
		const FObstacleBalance& Obstacle = Balance->GetObstacle(Types[Index]);
		const bool bFavourite = Types[Index] == Favourite;
		const bool bAllowed = (bFavourite || Difficulty >= Obstacle.MinDifficulty) && (bAllowPipes || Types[Index] != ETrackItem::Pipes);
		Weights[Index] = !bAllowed ? 0.f : bFavourite ? 8.f * Obstacle.Weight : Obstacle.Weight;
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

int32 FTrackGenerator::ChooseSafeLane(const FTrackSection* Section)
{
	constexpr int32 LastLane = RoadCrash::NumLanes - 1;
	const int32 PreviousLane = SafeLane;
	const ETrackPattern Pattern = Section ? Section->Pattern : ETrackPattern::Mixed;
	if (Pattern == ETrackPattern::Crossing)
	{
		return PreviousLane == RoadCrash::CentreLane ? (Random.FRand() < 0.5f ? 0 : LastLane) : LastLane - PreviousLane;
	}
	if (Pattern == ETrackPattern::Weave)
	{
		if (PreviousLane != RoadCrash::CentreLane) { return RoadCrash::CentreLane; }
		Sweep = -Sweep;
		return PreviousLane + Sweep;
	}
	RowsInCorridor = Pattern == ETrackPattern::Corridor ? RowsInCorridor + 1 : 0;
	if (Pattern == ETrackPattern::Slalom || Pattern == ETrackPattern::Corridor)
	{
		if (Pattern == ETrackPattern::Corridor && RowsInCorridor % 3 != 1)
		{
			return PreviousLane;
		}
		if (PreviousLane + Sweep < 0 || PreviousLane + Sweep > LastLane) { Sweep = -Sweep; }
		return PreviousLane + Sweep;
	}

	// Mixed: often the same lane, usually the next one, sometimes all the way across.
	const float LaneRoll = Random.FRand() * (Pattern == ETrackPattern::Breather ? 1.f - Balance->FarLaneChance : 1.f);
	int32 NewLane = PreviousLane;
	if (LaneRoll > Balance->SameLaneChance)
	{
		const int32 Step = LaneRoll > 1.f - Balance->FarLaneChance ? 2 : 1;
		const int32 Direction = Random.FRand() < 0.5f ? -1 : 1;
		NewLane = FMath::Clamp(PreviousLane + Step * Direction, 0, LastLane);
		if (NewLane == PreviousLane)
		{
			NewLane = FMath::Clamp(PreviousLane - Step * Direction, 0, LastLane);
		}
	}
	return NewLane;
}

ETrackItem FTrackGenerator::ChooseExtra(double Distance)
{
	const double Speed = Balance->SpeedAt(Mode, Distance);
	if (Balance->SecondsBetweenToolboxes > 0.f && Distance >= NextToolbox)
	{
		NextToolbox = Distance + Speed * Balance->SecondsBetweenToolboxes;
		return ETrackItem::Toolbox;
	}
	if (Balance->SecondsBetweenPowerUps > 0.f && Distance >= NextPowerUp)
	{
		NextPowerUp = Distance + Speed * Balance->SecondsBetweenPowerUps * ExtraRandom.FRandRange(0.8f, 1.2f);
		// Never the same one twice in a row.
		static constexpr ETrackItem Kinds[] = {ETrackItem::WaterJet, ETrackItem::Bumper, ETrackItem::Magnet};
		const int32 Last = static_cast<int32>(LastPowerUp) - static_cast<int32>(Kinds[0]);
		const int32 Pick = LastPowerUp == ETrackItem::Count ? ExtraRandom.RandHelper(3) : (Last + 1 + ExtraRandom.RandHelper(2)) % 3;
		LastPowerUp = Kinds[Pick];
		return LastPowerUp;
	}
	return ETrackItem::Count;
}

void FTrackGenerator::AddRow()
{
	const float Difficulty = Balance->DifficultyAt(Mode, LastRowEnd);
	// Speed rises with distance. Looking a little ahead keeps the promised time true for the whole gap.
	const double Speed = Balance->SpeedAt(Mode, LastRowEnd + 10000.0);

	const FTrackSection* Section = Balance->SectionAt(Mode, LastRowEnd);
	const ETrackItem Favourite = Section ? Section->Favourite : ETrackItem::Count;
	const int32 PreviousLane = SafeLane;
	const int32 NewLane = ChooseSafeLane(Section);
	const int32 LaneChanges = FMath::Abs(NewLane - PreviousLane);

	// Which obstacles stand in the other lanes?
	struct FPlaced { ETrackItem Type; double Offset; };
	TArray<FPlaced, TInlineAllocator<RoadCrash::NumLanes>> Placed;
	// A corridor and a crossing have both other lanes closed, and a slalom usually, or the pattern could not be seen.
	const ETrackPattern Pattern = Section ? Section->Pattern : ETrackPattern::Mixed;
	const float BlockChance = Pattern == ETrackPattern::Breather ? 0.f : FMath::Max(FMath::Lerp(Balance->BlockChanceEasy, Balance->BlockChanceHard, Difficulty),
		Pattern == ETrackPattern::Corridor || Pattern == ETrackPattern::Crossing ? 1.1f : Pattern == ETrackPattern::Slalom || Pattern == ETrackPattern::Weave ? 0.7f : 0.f);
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
	const ETrackItem First = ChooseObstacle(Difficulty, bPipesFit, Favourite);
	if (First == ETrackItem::Pipes)
	{
		Placed.Add({First, Balance->LaneOffset(0.5 * (Blocked[0] + Blocked[1]))});
	}
	else
	{
		Placed.Add({First, Balance->LaneOffset(Blocked[0])});
		for (int32 Index = 1; Index < Blocked.Num(); ++Index)
		{
			Placed.Add({ChooseObstacle(Difficulty, false, Favourite), Balance->LaneOffset(Blocked[Index])});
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

	if (const double Rest = Balance->RestAfter(Mode, Start, End); Rest > 0.0)
	{
		// The road between two environments stays free. The next row comes after it.
		LastRowEnd = Rest;
		SafeLane = NewLane;
		return;
	}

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
	const ETrackItem PowerUp = bWater ? ETrackItem::Count : ChooseExtra(Centre);
	// Without toolboxes the place stays empty, so that the stars of a level never depend on how it is played.
	if (PowerUp != ETrackItem::Count && (PowerUp != ETrackItem::Toolbox || bToolboxes))
	{
		AddItem(PowerUp, Centre, SafeOffset);
	}
	if (Random.FRand() < Balance->StarLineChance)
	{
		const double Last = bWater || PowerUp != ETrackItem::Count ? Centre - Balance->StarSpacing : Centre;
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
