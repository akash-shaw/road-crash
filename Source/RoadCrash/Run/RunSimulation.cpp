#include "Run/RunSimulation.h"

#include "Run/RunBalance.h"

namespace
{
	/** Long frames are cut into steps of this length, so that a slow phone plays by the same rules as a fast one. */
	constexpr double MaxStep = 1.0 / 60.0;

	/** After a stall, such as returning to the app, the game does not try to catch up. */
	constexpr double MaxFrame = 0.1;
}

void FRunSimulation::Reset(const URunBalance& InBalance, ERunMode InMode, int32 InSeed)
{
	Balance = &InBalance;
	Mode = InMode;
	Seed = InSeed;
	State = ERunState::Menu;
	Distance = 0.0;
	Speed = 0.0;
	Lane = RoadCrash::CentreLane;
	Offset = Heading = 0.0;
	ChangeFrom = ChangeElapsed = ChangeDuration = 0.0;
	Health = Balance->MaxHealth;
	Water = Balance->MaxWater;
	Dust = 0.f;
	Recovery = 0.0;
	Protection = 0.0;
	DropPowerUps();
	bRepaired = false;
	Stars = Hits = 0;
	LowestWater = 1.f;
	StarsInLevel = Mode == ERunMode::Level ? FTrackGenerator::CountStars(*Balance, Seed) : 0;
	bInvulnerable = false;
	Events.Reset();
	Track.Reset(*Balance, Mode, Seed);
	Track.GenerateTo(GenerateAhead);
}

void FRunSimulation::Start()
{
	if (Balance && State == ERunState::Menu)
	{
		State = ERunState::Running;
		Speed = Balance->SpeedAt(Mode, 0.0);
	}
}

bool FRunSimulation::Pause()
{
	if (State != ERunState::Running)
	{
		return false;
	}
	State = ERunState::Paused;
	return true;
}

bool FRunSimulation::Resume()
{
	if (State != ERunState::Paused)
	{
		return false;
	}
	State = ERunState::Running;
	return true;
}

void FRunSimulation::ReturnToMenu()
{
	if (Balance)
	{
		Reset(*Balance, Mode, Seed);
	}
}

float FRunSimulation::GetHealthFraction() const
{
	return Balance ? Health / Balance->MaxHealth : 1.f;
}

float FRunSimulation::GetWaterFraction() const
{
	return Balance ? Water / Balance->MaxWater : 1.f;
}

int32 FRunSimulation::GetScore() const
{
	return Balance ? GetMetres() * Balance->PointsPerMetre + Stars * Balance->PointsPerStar : 0;
}

FRunSummary FRunSimulation::GetSummary() const
{
	FRunSummary Summary;
	Summary.Mode = Mode;
	Summary.bCompleted = State == ERunState::Completed;
	Summary.Score = GetScore();
	Summary.Metres = GetMetres();
	Summary.Stars = Stars;
	Summary.StarsInLevel = StarsInLevel;
	Summary.Hits = Hits;
	Summary.HealthFraction = GetHealthFraction();
	Summary.LowestWater = LowestWater;
	return Summary;
}

double FRunSimulation::GetPowerUp(ETrackItem PowerUp) const
{
	const double* Left = const_cast<FRunSimulation*>(this)->TimeLeft(PowerUp);
	return Left ? *Left : 0.0;
}

double* FRunSimulation::TimeLeft(ETrackItem PowerUp)
{
	switch (PowerUp)
	{
	case ETrackItem::WaterJet: return &JetLeft;
	case ETrackItem::Bumper: return &BumperLeft;
	case ETrackItem::Magnet: return &MagnetLeft;
	case ETrackItem::Toolbox: return &ToolboxLeft;
	default: return nullptr;
	}
}

void FRunSimulation::DropPowerUps()
{
	JetLeft = BumperLeft = MagnetLeft = ToolboxLeft = 0.0;
}

float FRunSimulation::GetLevelProgress() const
{
	return Balance && Mode == ERunMode::Level ? static_cast<float>(FMath::Clamp(Distance / Balance->LevelLength(), 0.0, 1.0)) : 0.f;
}

void FRunSimulation::SetWater(float Value)
{
	Water = FMath::Clamp(Value, 0.f, Balance->MaxWater);
}

void FRunSimulation::SkipTo(double NewDistance)
{
	Distance = NewDistance;
	Track.SkipTo(NewDistance);
	Track.GenerateTo(Distance + GenerateAhead);
}

void FRunSimulation::Announce(ERunEvent Type, const FTrackItem* Item, int32 Direction)
{
	FRunEvent& Event = Events.AddDefaulted_GetRef();
	Event.Type = Type;
	Event.Direction = Direction;
	Event.Distance = Item ? Item->Distance : Distance;
	Event.Offset = Item ? Item->Offset : Offset;
	if (Item)
	{
		Event.Item = Item->Type;
	}
}

bool FRunSimulation::ChangeLane(int32 Direction)
{
	const int32 NewLane = Lane + FMath::Clamp(Direction, -1, 1);
	if (State != ERunState::Running || NewLane == Lane || NewLane < 0 || NewLane >= RoadCrash::NumLanes)
	{
		return false;
	}
	// Start from wherever the machine is now. A quick second swipe or a change of mind never has to wait.
	Lane = NewLane;
	ChangeFrom = Offset;
	ChangeElapsed = 0.0;
	const double LanesToGo = FMath::Abs(Balance->LaneOffset(Lane) - Offset) / Balance->LaneWidth;
	ChangeDuration = Balance->LaneChangeTime * FMath::Clamp<double>(LanesToGo, Balance->ShortestLaneChange, Balance->LongestLaneChange);
	Announce(ERunEvent::LaneChanged, nullptr, Direction);
	return true;
}

void FRunSimulation::SteerSafely()
{
	for (const FTrackRow& Row : Track.GetRows())
	{
		if (Row.End + Balance->MachineHalfLength > Distance)
		{
			if (Row.SafeLane != Lane)
			{
				ChangeLane(Row.SafeLane > Lane ? 1 : -1);
			}
			return;
		}
	}
}

void FRunSimulation::Advance(double DeltaSeconds)
{
	const double FromDistance = Distance;
	const double FromOffset = Offset;
	double Left = FMath::Min(DeltaSeconds, MaxFrame);
	while (Left > UE_DOUBLE_KINDA_SMALL_NUMBER && State == ERunState::Running)
	{
		const double Time = FMath::Min(Left, MaxStep);
		Step(Time);
		Left -= Time;
	}
	if (Distance > FromDistance)
	{
		// Over the whole frame, because the last step can be too short to tell a direction.
		Heading = (Offset - FromOffset) / (Distance - FromDistance);
	}
}

void FRunSimulation::Step(double DeltaSeconds)
{
	const double From = Distance;
	const double Slowdown = Balance->RecoveryTime > 0.f ? FMath::Clamp(Recovery / Balance->RecoveryTime, 0.0, 1.0) : 0.0;
	Recovery = FMath::Max(0.0, Recovery - DeltaSeconds);
	Protection = FMath::Max(0.0, Protection - DeltaSeconds);
	Speed = Balance->SpeedAt(Mode, Distance) * FMath::Lerp(1.0, static_cast<double>(Balance->HitSpeedFactor), Slowdown);
	Distance += Speed * DeltaSeconds;

	MoveSideways(DeltaSeconds);
	UseWater(DeltaSeconds);
	UsePowerUps(DeltaSeconds);
	TouchItems(From);

	if (State == ERunState::Running && Mode == ERunMode::Level && Distance >= Balance->LevelLength())
	{
		Distance = Balance->LevelLength();
		State = ERunState::Completed;
		DropPowerUps();
	}
	Track.RemoveBefore(Distance - KeepBehind);
	Track.GenerateTo(Distance + GenerateAhead);
}

void FRunSimulation::MoveSideways(double DeltaSeconds)
{
	const double Target = Balance->LaneOffset(Lane);
	ChangeElapsed += DeltaSeconds;
	const double Alpha = ChangeDuration > 0.0 ? FMath::Min(ChangeElapsed / ChangeDuration, 1.0) : 1.0;
	// Fast at first, so the machine answers the finger at once, then settles softly.
	Offset = FMath::Lerp(ChangeFrom, Target, 1.0 - FMath::Square(1.0 - Alpha));
	if (Alpha >= 1.0)
	{
		Offset = ChangeFrom = Target;
		ChangeDuration = 0.0;
	}
}

void FRunSimulation::UseWater(double DeltaSeconds)
{
	const float Before = Water;
	const bool bJet = JetLeft > 0.0;
	Water = FMath::Max(0.f, Water - (bJet ? 0.f : Balance->WaterPerSecond * static_cast<float>(DeltaSeconds)));
	LowestWater = FMath::Min(LowestWater, GetWaterFraction());

	const float LowWater = Balance->LowWaterFraction * Balance->MaxWater;
	if (Before > LowWater && Water <= LowWater)
	{
		Announce(ERunEvent::LowWater);
	}
	if (Before > 0.f && Water <= 0.f)
	{
		Announce(ERunEvent::WaterEmpty);
	}

	const float Shortage = FMath::Clamp(1.f - GetWaterFraction() / Balance->DustStartsBelow, 0.f, 1.f);
	const float Target = bJet ? 0.f : Water <= 0.f ? 1.f : Shortage * Balance->DustAtLastDrop;
	const float Time = Target > Dust ? Balance->DustBuildTime : Balance->DustClearTime;
	Dust = FMath::FInterpConstantTo(Dust, Target, static_cast<float>(DeltaSeconds), 1.f / Time);
}

void FRunSimulation::UsePowerUps(double DeltaSeconds)
{
	for (const ETrackItem Item : {ETrackItem::WaterJet, ETrackItem::Bumper, ETrackItem::Magnet, ETrackItem::Toolbox})
	{
		double& Left = *TimeLeft(Item);
		if (Left <= 0.0) { continue; }
		Left = FMath::Max(0.0, Left - DeltaSeconds);
		if (Left <= 0.0)
		{
			Announce(ERunEvent::PowerUpEnded);
			Events.Last().Item = Item;
		}
	}
	if (MagnetLeft <= 0.0)
	{
		return;
	}
	const TArray<FTrackItem>& Items = Track.GetItems();
	const double Pull = 1.0 - FMath::Exp(-7.0 * DeltaSeconds);
	for (int32 Index = 0; Index < Items.Num(); ++Index)
	{
		const FTrackItem& Item = Items[Index];
		if (Item.Type == ETrackItem::Star && Item.Distance > Distance && Item.Distance < Distance + Balance->MagnetReach)
		{
			Track.PullStar(Index, FMath::Lerp(Item.Offset, Offset, Pull));
		}
	}
}

void FRunSimulation::Give(ETrackItem Item)
{
	if (Item == ETrackItem::Toolbox && bRepaired)
	{
		return;   // one repair in a run, however many toolboxes are found
	}
	if (double* Left = TimeLeft(Item))
	{
		*Left = Balance->PowerUpTime(Item);   // a second one starts the time again, it does not add up
	}
}

void FRunSimulation::Collect(const FTrackItem& Item)
{
	switch (Item.Type)
	{
	case ETrackItem::Star:
		++Stars;
		Announce(ERunEvent::StarCollected, &Item);
		break;
	case ETrackItem::Water:
		SetWater(Water + Balance->WaterPerBottle);
		Announce(ERunEvent::WaterCollected, &Item);
		break;
	case ETrackItem::Toolbox:
		Announce(ERunEvent::ToolboxCollected, &Item);
		Give(Item.Type);
		break;
	default:
		Announce(ERunEvent::PowerUpCollected, &Item);
		Give(Item.Type);
		break;
	}
}

void FRunSimulation::Repair()
{
	ToolboxLeft = 0.0;
	bRepaired = true;
	Track.RemoveToolboxes();
	Health = Balance->MaxHealth * Balance->RepairedFraction;
	Water = FMath::Max(Water, Balance->MaxWater * Balance->RepairedFraction);
	Protection = Balance->RepairProtection;
	Announce(ERunEvent::Repaired);
}

void FRunSimulation::TouchItems(double From)
{
	const TArray<FTrackItem>& Items = Track.GetItems();
	for (int32 Index = Items.Num() - 1; Index >= 0 && State == ERunState::Running; --Index)
	{
		if (!Items.IsValidIndex(Index))
		{
			continue;   // a repair removes the toolboxes that are left
		}
		const FTrackItem Item = Items[Index];
		const bool bObstacle = IsObstacle(Item.Type);
		const double HalfLength = Balance->MachineHalfLength + (bObstacle ? Balance->GetObstacle(Item.Type).HalfLength : Balance->PickupReach);
		const double HalfWidth = Balance->MachineHalfWidth + (bObstacle ? Balance->GetObstacle(Item.Type).HalfWidth : Balance->PickupReach);
		// The whole distance covered in this step counts, so nothing can be passed through.
		if (Item.Distance + HalfLength <= From || Item.Distance - HalfLength >= Distance || FMath::Abs(Item.Offset - Offset) >= HalfWidth)
		{
			continue;
		}
		if (bObstacle)
		{
			// Taking it off the track first means one obstacle can never do damage twice.
			Track.RemoveAt(Index);
			if (IsRecovering() || bInvulnerable)
			{
				Announce(ERunEvent::ObstacleSmashed, &Item);
			}
			else if (BumperLeft > 0.0)
			{
				BumperLeft = 0.0;
				Protection = Balance->BumperProtection;
				Announce(ERunEvent::BumperUsed, &Item);
			}
			else
			{
				Hit(Item);
			}
			continue;
		}
		Track.RemoveAt(Index);
		Collect(Item);
	}
}

void FRunSimulation::Hit(const FTrackItem& Item)
{
	const float Before = Health;
	Health = FMath::Clamp(Health - Balance->GetObstacle(Item.Type).Damage, 0.f, Balance->MaxHealth);
	Recovery = Balance->RecoveryTime;
	++Hits;
	Announce(ERunEvent::ObstacleHit, &Item);
	if (Health <= 0.f && ToolboxLeft > 0.0)
	{
		Repair();
		return;
	}
	if (Health <= 0.f)
	{
		State = ERunState::Failed;
		DropPowerUps();
		return;
	}
	const float LowHealth = Balance->LowHealthFraction * Balance->MaxHealth;
	if (Before > LowHealth && Health <= LowHealth)
	{
		Announce(ERunEvent::LowHealth);
	}
}
