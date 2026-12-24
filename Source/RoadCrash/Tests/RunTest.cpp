#include "Misc/AutomationTest.h"

#if WITH_DEV_AUTOMATION_TESTS

#include "Feedback/Haptics.h"
#include "Feedback/RunFeedback.h"
#include "Game/RoadCrashGameMode.h"
#include "Game/RoadCrashSettings.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Kismet/GameplayStatics.h"
#include "Player/DrillMachine.h"
#include "Player/MachineDefinition.h"
#include "Player/SwipeDetector.h"
#include "Road/RoadView.h"
#include "RoadCrash.h"
#include "Run/RunBalance.h"
#include "Run/RunSimulation.h"

#define RUN_TEST(Name, Path) IMPLEMENT_SIMPLE_AUTOMATION_TEST(Name, "RoadCrash." Path, EAutomationTestFlags_ApplicationContextMask | EAutomationTestFlags::ProductFilter)

namespace
{
	constexpr double Frame = 1.0 / 60.0;

	/** The balance the game is played with, not the defaults in C++, so that an unfair change to the asset fails here. */
	const URunBalance& Shipped()
	{
		static TWeakObjectPtr<UClass> GameModeClass;
		if (!GameModeClass.IsValid())
		{
			GameModeClass = LoadClass<ARoadCrashGameMode>(nullptr, TEXT("/Game/Core/BP_GameMode.BP_GameMode_C"));
			checkf(GameModeClass.IsValid(), TEXT("BP_GameMode is missing"));
		}
		return GameModeClass->GetDefaultObject<ARoadCrashGameMode>()->GetBalance();
	}

	const ARoadCrashGameMode& ShippedMode()
	{
		Shipped();
		return *LoadClass<ARoadCrashGameMode>(nullptr, TEXT("/Game/Core/BP_GameMode.BP_GameMode_C"))->GetDefaultObject<ARoadCrashGameMode>();
	}

	/** The rules of every machine in the game, each with its name. Fairness has to hold for all of them. */
	TArray<TPair<FString, URunBalance*>> AllBalances()
	{
		TArray<TPair<FString, URunBalance*>> All;
		for (const UMachineDefinition* Machine : ShippedMode().GetMachines())
		{
			if (Machine) { All.Emplace(Machine->Name.ToString(), Machine->MakeBalance(Shipped(), GetTransientPackage())); }
		}
		if (All.IsEmpty())
		{
			// The loops of the callers would pass without testing anything.
			UE_LOG(LogRoadCrash, Error, TEXT("BP_GameMode has no machines"));
		}
		return All;
	}

	FRunSimulation StartedRun(const URunBalance& Balance, ERunMode Mode = ERunMode::Endless, int32 Seed = 1)
	{
		FRunSimulation Run;
		Run.Reset(Balance, Mode, Seed);
		Run.Start();
		return Run;
	}

	void Play(FRunSimulation& Run, double Seconds, double Step = Frame)
	{
		for (double Time = 0.0; Time < Seconds - 1.e-6; Time += Step)
		{
			Run.Advance(Step);
		}
	}

	int32 CountEvents(FRunSimulation& Run, ERunEvent Type)
	{
		int32 Count = 0;
		for (const FRunEvent& Event : Run.GetEvents())
		{
			Count += Event.Type == Type;
		}
		return Count;
	}

	/** Drives without steering until something stops it, and returns whether that happened. */
	bool PlayUntilState(FRunSimulation& Run, ERunState State, double MaxSeconds, bool bSteer)
	{
		for (double Time = 0.0; Time < MaxSeconds && Run.GetState() != State; Time += Frame)
		{
			if (bSteer) { Run.SteerSafely(); }
			Run.Advance(Frame);
		}
		return Run.GetState() == State;
	}
}

// Movement

RUN_TEST(FLaneTest, "Movement.LanesAndEdges")
bool FLaneTest::RunTest(const FString&)
{
	FRunSimulation Run = StartedRun(Shipped());
	TestTrue(TEXT("Moves left"), Run.ChangeLane(-1));
	TestFalse(TEXT("Stops at the left edge"), Run.ChangeLane(-1));
	Play(Run, 0.5);
	TestEqual(TEXT("Rests exactly on the left lane"), Run.GetOffset(), -static_cast<double>(Shipped().LaneWidth));
	TestTrue(TEXT("Moves right"), Run.ChangeLane(1));
	TestTrue(TEXT("Second swipe counts at once"), Run.ChangeLane(1));
	TestFalse(TEXT("Stops at the right edge"), Run.ChangeLane(1));
	Play(Run, Shipped().LaneChangeTime * 1.5 + 2.0 * Frame);
	TestEqual(TEXT("Two quick swipes arrive two lanes over"), Run.GetOffset(), static_cast<double>(Shipped().LaneWidth));
	return true;
}

RUN_TEST(FReversalTest, "Movement.ChangeOfMind")
bool FReversalTest::RunTest(const FString&)
{
	FRunSimulation Run = StartedRun(Shipped());
	Run.ChangeLane(1);
	double Previous = Run.GetOffset();
	double LargestStep = 0.0;
	for (int32 Index = 0; Index < 60; ++Index)
	{
		if (Index == 5) { Run.ChangeLane(-1); }
		Run.Advance(Frame);
		LargestStep = FMath::Max(LargestStep, FMath::Abs(Run.GetOffset() - Previous));
		Previous = Run.GetOffset();
	}
	TestEqual(TEXT("Returns to the centre lane"), Run.GetOffset(), 0.0);
	TestTrue(TEXT("Never jumps"), LargestStep < 0.35 * Shipped().LaneWidth);
	return true;
}

RUN_TEST(FFrameRateTest, "Movement.SameAtEveryFrameRate")
bool FFrameRateTest::RunTest(const FString&)
{
	auto DistanceAt = [](double Step)
	{
		FRunSimulation Run = StartedRun(Shipped(), ERunMode::Endless, 5);
		Run.SetInvulnerable(true);
		Play(Run, 20.0, Step);
		return Run.GetDistance();
	};
	const double At60 = DistanceAt(1.0 / 60.0);
	TestTrue(TEXT("30 FPS covers the same distance as 60"), FMath::Abs(DistanceAt(1.0 / 30.0) - At60) < 0.002 * At60);
	TestTrue(TEXT("120 FPS covers the same distance as 60"), FMath::Abs(DistanceAt(1.0 / 120.0) - At60) < 0.002 * At60);
	return true;
}

RUN_TEST(FSwipeTest, "Movement.Swipes")
bool FSwipeTest::RunTest(const FString&)
{
	for (const FVector2D Screen : {FVector2D(720, 1600), FVector2D(1080, 1920), FVector2D(1440, 3200)})
	{
		const double Unit = Screen.X / 100.0;
		const FVector2D From(50.0 * Unit, 1000.0);
		FSwipeDetector Swipe;
		TestEqual(TEXT("Nothing before a touch"), Swipe.Move(From, Screen), 0);
		Swipe.Begin(From);
		TestEqual(TEXT("A tap is no swipe"), Swipe.Move(From + FVector2D(2.0 * Unit, 0.0), Screen), 0);
		TestEqual(TEXT("Right, before the finger lifts"), Swipe.Move(From + FVector2D(7.0 * Unit, 1.0), Screen), 1);
		TestEqual(TEXT("One gesture is one lane"), Swipe.Move(From + FVector2D(16.0 * Unit, 1.0), Screen), 0);
		TestEqual(TEXT("Turning back swipes left"), Swipe.Move(From + FVector2D(9.0 * Unit, 1.0), Screen), -1);
		Swipe.Begin(From);
		Swipe.Move(From + FVector2D(6.0 * Unit, 0.0), Screen);
		Swipe.Move(From + FVector2D(9.0 * Unit, 0.0), Screen);
		TestEqual(TEXT("Turning back counts from the furthest point"), Swipe.Move(From + FVector2D(3.0 * Unit, 0.0), Screen), -1);
		Swipe.Begin(From);
		Swipe.Move(From + FVector2D(6.0 * Unit, 0.0), Screen);
		Swipe.Move(From + FVector2D(12.0 * Unit, 0.0), Screen);
		TestEqual(TEXT("Turning back past the start in one frame"), Swipe.Move(From + FVector2D(5.0 * Unit, 0.0), Screen), -1);
		Swipe.End();
		TestEqual(TEXT("Nothing after lifting"), Swipe.Move(From - FVector2D(40.0 * Unit, 0.0), Screen), 0);
		Swipe.Begin(From);
		TestEqual(TEXT("Up and down is ignored"), Swipe.Move(From + FVector2D(8.0 * Unit, 30.0 * Unit), Screen), 0);
		Swipe.Begin(From);
		TestEqual(TEXT("Left"), Swipe.Move(From - FVector2D(8.0 * Unit, 0.0), Screen), -1);
	}
	return true;
}

// Health

RUN_TEST(FCollisionTest, "Health.OneObstacleHitsOnce")
bool FCollisionTest::RunTest(const FString&)
{
	// Find a seed whose first row blocks the centre lane, then drive into it.
	for (int32 Seed = 1; Seed < 50; ++Seed)
	{
		FRunSimulation Run = StartedRun(Shipped(), ERunMode::Endless, Seed);
		const FTrackRow Row = Run.GetTrack().GetRows()[0];
		const FTrackItem* Blocking = Run.GetTrack().GetItems().FindByPredicate([](const FTrackItem& Item)
		{
			return IsObstacle(Item.Type) && FMath::Abs(Item.Offset) < Shipped().GetObstacle(Item.Type).HalfWidth;
		});
		if (!Blocking || Blocking->Distance > Row.End)
		{
			continue;
		}
		const FTrackItem Obstacle = *Blocking;
		while (Run.GetDistance() < Row.End + 200.0 && Run.GetState() == ERunState::Running)
		{
			Run.Advance(Frame);
		}
		TestEqual(TEXT("One hit"), CountEvents(Run, ERunEvent::ObstacleHit), 1);
		TestEqual(TEXT("Damage of one obstacle"), Run.GetHealth(), Shipped().MaxHealth - Shipped().GetObstacle(Obstacle.Type).Damage);
		TestTrue(TEXT("Recovering"), Run.IsRecovering());
		TestFalse(TEXT("The obstacle is gone"), Run.GetTrack().GetItems().ContainsByPredicate([&Obstacle](const FTrackItem& Item) { return Item.Id == Obstacle.Id; }));
		return true;
	}
	AddError(TEXT("No seed puts an obstacle in the centre lane"));
	return false;
}

RUN_TEST(FFailureTest, "Health.RunFailsAndResets")
bool FFailureTest::RunTest(const FString&)
{
	FRunSimulation Run = StartedRun(Shipped(), ERunMode::Endless, 3);
	TestTrue(TEXT("Driving without steering ends the run"), PlayUntilState(Run, ERunState::Failed, 300.0, false));
	TestEqual(TEXT("Health stops at zero"), Run.GetHealth(), 0.f);
	const double Distance = Run.GetDistance();
	const int32 Score = Run.GetScore();
	const float Water = Run.GetWater();
	TestFalse(TEXT("No steering after failure"), Run.ChangeLane(1));
	Play(Run, 1.0);
	TestTrue(TEXT("Nothing moves after failure"), Run.GetDistance() == Distance && Run.GetScore() == Score && Run.GetWater() == Water);

	Run.Reset(Shipped(), ERunMode::Endless, 3);
	TestTrue(TEXT("Everything is reset"), Run.GetHealth() == Shipped().MaxHealth && Run.GetWater() == Shipped().MaxWater && Run.GetDust() == 0.f
		&& Run.GetStars() == 0 && Run.GetScore() == 0 && Run.GetDistance() == 0.0 && Run.GetOffset() == 0.0 && !Run.IsRecovering() && Run.GetEvents().IsEmpty());
	return true;
}

// Water and dust

RUN_TEST(FWaterTest, "Water.UseAndDust")
bool FWaterTest::RunTest(const FString&)
{
	URunBalance* Balance = DuplicateObject(&Shipped(), GetTransientPackage());
	Balance->SecondsBetweenBottles = 100000.f;   // the first bottle is then out of reach
	FRunSimulation Run = StartedRun(*Balance);
	Run.SetInvulnerable(true);
	Play(Run, 5.0);
	TestTrue(TEXT("Used at the set rate"), FMath::IsNearlyEqual(Run.GetWater(), Balance->MaxWater - 5.f * Balance->WaterPerSecond, 0.2f));
	TestEqual(TEXT("No dust while there is plenty"), Run.GetDust(), 0.f);

	float LastDust = 0.f;
	float LargestStep = 0.f;
	bool bNeverClears = true;
	while (Run.GetWater() > 0.f)
	{
		Run.Advance(Frame);
		bNeverClears &= Run.GetDust() >= LastDust;
		LargestStep = FMath::Max(LargestStep, Run.GetDust() - LastDust);
		LastDust = Run.GetDust();
	}
	TestTrue(TEXT("Dust only grows as water runs out"), bNeverClears && LastDust > 0.4f);
	Play(Run, Balance->DustBuildTime);
	TestEqual(TEXT("Water stops at zero"), Run.GetWater(), 0.f);
	TestEqual(TEXT("An empty tank gives full dust"), Run.GetDust(), 1.f);
	TestTrue(TEXT("An empty tank does not end the run"), Run.GetState() == ERunState::Running);
	TestEqual(TEXT("Low water is announced once"), CountEvents(Run, ERunEvent::LowWater), 1);
	TestTrue(TEXT("No sudden change"), LargestStep < 0.02f);

	Run.SetWater(1000.f);
	TestEqual(TEXT("The tank cannot overflow"), Run.GetWater(), Balance->MaxWater);
	Run.Advance(Frame);
	TestTrue(TEXT("Dust clears gradually"), Run.GetDust() > 0.9f);
	Play(Run, Balance->DustClearTime + 0.1);
	TestEqual(TEXT("Dust is gone"), Run.GetDust(), 0.f);
	return true;
}

RUN_TEST(FWaterSupplyTest, "Water.SafeRouteHasEnough")
bool FWaterSupplyTest::RunTest(const FString&)
{
	for (const TPair<FString, URunBalance*>& Machine : AllBalances())
	{
		for (int32 Seed = 1; Seed <= 40; ++Seed)
		{
			FRunSimulation Run = StartedRun(*Machine.Value, ERunMode::Endless, Seed);
			float Lowest = Machine.Value->MaxWater;
			for (double Time = 0.0; Time < 240.0; Time += Frame)
			{
				Run.SteerSafely();
				Run.Advance(Frame);
				Lowest = FMath::Min(Lowest, Run.GetWater());
			}
			if (Lowest <= 0.f || CountEvents(Run, ERunEvent::WaterCollected) < 10)
			{
				AddError(FString::Printf(TEXT("%s, seed %d: the safe route ran down to %.0f water"), *Machine.Key, Seed, Lowest));
			}
		}
	}
	return true;
}

// Stars and score

RUN_TEST(FScoreTest, "Score.StarsCountOnce")
bool FScoreTest::RunTest(const FString&)
{
	FRunSimulation Run = StartedRun(Shipped(), ERunMode::Endless, 7);
	TSet<double> Places;
	int32 Collected = 0;
	for (double Time = 0.0; Time < 60.0; Time += Frame)
	{
		Run.SteerSafely();
		Run.Advance(Frame);
		for (const FRunEvent& Event : Run.GetEvents())
		{
			if (Event.Type == ERunEvent::StarCollected)
			{
				++Collected;
				Places.Add(Event.Distance);
			}
		}
		Run.GetEvents().Reset();
	}
	TestTrue(TEXT("The safe route collects stars"), Collected > 20);
	TestEqual(TEXT("Every star counts once"), Places.Num(), Collected);
	TestEqual(TEXT("Star count"), Run.GetStars(), Collected);
	TestEqual(TEXT("Score"), Run.GetScore(), Run.GetMetres() * Shipped().PointsPerMetre + Collected * Shipped().PointsPerStar);
	return true;
}

// Track

RUN_TEST(FDeterministicTest, "Track.SameSeedSameTrack")
bool FDeterministicTest::RunTest(const FString&)
{
	auto Describe = [](int32 Seed, double Step)
	{
		FTrackGenerator Track;
		Track.Reset(Shipped(), ERunMode::Endless, Seed);
		for (double Distance = Step; Distance <= 200000.0; Distance += Step) { Track.GenerateTo(Distance); }
		Track.GenerateTo(200000.0);
		FString Text;
		for (const FTrackItem& Item : Track.GetItems()) { Text += FString::Printf(TEXT("%d %.3f %.1f;"), static_cast<int32>(Item.Type), Item.Distance, Item.Offset); }
		return Text;
	};
	TestEqual(TEXT("Same seed, generated in other steps"), Describe(11, 700.0), Describe(11, 50000.0));
	TestNotEqual(TEXT("Other seed"), Describe(11, 700.0), Describe(12, 700.0));
	return true;
}

RUN_TEST(FFairnessTest, "Track.AlwaysASafeRoute")
bool FFairnessTest::RunTest(const FString&)
{
	for (const TPair<FString, URunBalance*>& Machine : AllBalances())
	{
		const URunBalance& Balance = *Machine.Value;
		for (int32 Seed = 1; Seed <= 300; ++Seed)
		{
			for (const ERunMode Mode : {ERunMode::Level, ERunMode::Endless})
			{
				FTrackGenerator Track;
				Track.Reset(Balance, Mode, Seed);
				Track.GenerateTo(500000.0);
				const TArray<FTrackRow>& Rows = Track.GetRows();
				FTrackRow Previous{0.0, 0.0, RoadCrash::CentreLane};
				for (const FTrackRow& Row : Rows)
				{
					const int32 Changes = FMath::Abs(Row.SafeLane - Previous.SafeLane);
					const double Room = Row.Start - Previous.End - 2.0 * Balance.MachineHalfLength;
					const double Speed = Balance.SpeedAt(Mode, Row.Start);
					if (Room / Speed < Balance.ReactionTime * 0.98 + Changes * Balance.LaneChangeTime)
					{
						AddError(FString::Printf(TEXT("%s, seed %d: only %.2f s for %d lane changes at %.0f cm"), *Machine.Key, Seed, Room / Speed, Changes, Row.Start));
					}
					Previous = Row;
				}
				// Nothing may reach into the safe lane.
				int32 RowIndex = 0;
				for (const FTrackItem& Item : Track.GetItems())
				{
					if (!IsObstacle(Item.Type)) { continue; }
					while (RowIndex < Rows.Num() - 1 && Rows[RowIndex].End < Item.Distance) { ++RowIndex; }
					const double Side = FMath::Abs(Item.Offset - Balance.LaneOffset(Rows[RowIndex].SafeLane));
					if (Side < Balance.GetObstacle(Item.Type).HalfWidth + Balance.MachineHalfWidth)
					{
						AddError(FString::Printf(TEXT("%s, seed %d: the safe lane is blocked at %.0f cm"), *Machine.Key, Seed, Item.Distance));
					}
				}
			}
		}
	}
	return true;
}

RUN_TEST(FPlayableTest, "Track.LatePlayerSurvives")
bool FPlayableTest::RunTest(const FString&)
{
	// Plays by the real rules, as someone who sees a row only after passing the one before, and needs most of the
	// promised reaction time to move. If the track were unfair at any speed, this player would be hit.
	for (const TPair<FString, URunBalance*>& Machine : AllBalances())
	{
		const URunBalance& Balance = *Machine.Value;
		for (int32 Seed = 1; Seed <= 60; ++Seed)
		{
			FRunSimulation Run = StartedRun(Balance, ERunMode::Endless, Seed);
			double RowStart = -1.0;
			double Waited = 0.0;
			for (double Time = 0.0; Time < 240.0; Time += Frame)
			{
				for (const FTrackRow& Row : Run.GetTrack().GetRows())
				{
					if (Row.End + Balance.MachineHalfLength > Run.GetDistance())
					{
						Waited = Row.Start == RowStart ? Waited + Frame : 0.0;
						RowStart = Row.Start;
						break;
					}
				}
				if (Waited >= Balance.ReactionTime * 0.9) { Run.SteerSafely(); }
				Run.Advance(Frame);
			}
			if (Run.GetHealth() < Balance.MaxHealth)
			{
				AddError(FString::Printf(TEXT("%s, seed %d: hit after %d m"), *Machine.Key, Seed, Run.GetMetres()));
			}
			if (Run.GetMetres() < static_cast<int32>(Balance.EndlessRampMetres))
			{
				AddError(FString::Printf(TEXT("%s, seed %d: top speed was never reached"), *Machine.Key, Seed));
			}
		}
	}
	return true;
}

RUN_TEST(FSightTest, "Track.NextRowIsVisibleInFullDust")
bool FSightTest::RunTest(const FString&)
{
	const URunBalance& Balance = Shipped();
	TestTrue(TEXT("Sight at full dust covers reaction and two lane changes at top speed"),
		Balance.FullDustSight >= Balance.MaxSpeed * (Balance.ReactionTime + 2.0 * Balance.LaneChangeTime));
	for (const TPair<FString, URunBalance*>& Machine : AllBalances())
	{
		TestTrue(Machine.Key + TEXT(" too"), Machine.Value->FullDustSight >= Machine.Value->MaxSpeed * (Machine.Value->ReactionTime + 2.0 * Machine.Value->LaneChangeTime));
	}
	double Last = MAX_dbl;
	for (float Dust = 0.f; Dust <= 1.f; Dust += 0.1f)
	{
		const double Sight = ARunFeedback::SightAt(Dust, 75000.0, Balance.FullDustSight);
		TestTrue(TEXT("More dust means less sight"), Sight < Last);
		Last = Sight;
	}
	TestTrue(TEXT("Full dust gives the promised sight"), FMath::IsNearlyEqual(ARunFeedback::SightAt(1.f, 75000.0, Balance.FullDustSight), static_cast<double>(Balance.FullDustSight), 1.0));
	return true;
}

RUN_TEST(FDifficultyTest, "Track.GetsHarder")
bool FDifficultyTest::RunTest(const FString&)
{
	const URunBalance& Balance = Shipped();
	double Early = 0.0;
	double Late = 0.0;
	for (int32 Seed = 1; Seed <= 40; ++Seed)
	{
		FTrackGenerator Track;
		Track.Reset(Balance, ERunMode::Endless, Seed);
		Track.GenerateTo(600000.0);
		for (const FTrackItem& Item : Track.GetItems())
		{
			if (!IsObstacle(Item.Type)) { continue; }
			// Obstacles met per second, not per metre, because speed rises too.
			Early += Item.Distance < 60000.0 ? Balance.SpeedAt(ERunMode::Endless, 30000.0) / 60000.0 : 0.0;
			Late += Item.Distance > 540000.0 ? Balance.MaxSpeed / 60000.0 : 0.0;
		}
	}
	TestTrue(TEXT("More obstacles each second later on"), Late > 1.3 * Early);
	TestTrue(TEXT("Speed rises"), Balance.SpeedAt(ERunMode::Level, Balance.LevelLength()) > Balance.SpeedAt(ERunMode::Level, 0.0));
	return true;
}

RUN_TEST(FBoundedTest, "Track.LongRunStaysSmall")
bool FBoundedTest::RunTest(const FString&)
{
	// A machine that changes lanes faster gets rows closer together.
	for (const TPair<FString, URunBalance*>& Machine : AllBalances())
	{
		FRunSimulation Run = StartedRun(*Machine.Value, ERunMode::Endless, 21);
		int32 MostItems = 0;
		int32 Most[static_cast<int32>(ETrackItem::Count)] = {};
		for (double Time = 0.0; Time < 1800.0; Time += Frame)
		{
			Run.SteerSafely();
			Run.Advance(Frame);
			Run.GetEvents().Reset();
			int32 Counts[static_cast<int32>(ETrackItem::Count)] = {};
			const double RoadEnd = ARoadView::RoadEnd(Run.GetDistance(), 3000.0, 8);
			for (const FTrackItem& Item : Run.GetTrack().GetItems()) { Counts[static_cast<int32>(Item.Type)] += Item.Distance < RoadEnd; }
			MostItems = FMath::Max(MostItems, Run.GetTrack().GetItems().Num());
			for (int32 Kind = 0; Kind < static_cast<int32>(ETrackItem::Count); ++Kind)
			{
				Most[Kind] = FMath::Max(Most[Kind], Counts[Kind]);
			}
		}
		TestTrue(TEXT("Half an hour passes"), Run.GetState() == ERunState::Running && Run.GetMetres() > 35000);
		TestTrue(FString::Printf(TEXT("At most 90 items exist (%d)"), MostItems), MostItems <= 90);
		for (int32 Kind = 0; Kind < static_cast<int32>(ETrackItem::Count); ++Kind)
		{
			const int32 Room = ARoadView::MaxShown(static_cast<ETrackItem>(Kind));
			const FString Text = FString::Printf(TEXT("%s: everything of kind %d on the visible road can be drawn (%d of %d)"), *Machine.Key, Kind, Most[Kind], Room);
			AddInfo(Text);
			TestTrue(Text, Most[Kind] <= Room);
		}
	}
	return true;
}

RUN_TEST(FSegmentTest, "Road.SegmentsJoinAndRecycle")
bool FSegmentTest::RunTest(const FString&)
{
	constexpr int32 Num = 8;
	constexpr double Length = 3000.0;
	TArray<int64> Slots;
	Slots.Init(MIN_int64, Num);
	int64 Shown = MIN_int64;
	int32 Refilled = 0;
	for (double Distance = 0.0; Distance < 3000000.0; Distance += 37.0)
	{
		const int64 First = ARoadView::FirstSegment(Distance, Length);
		for (int64 Segment = ARoadView::FirstToFill(First, Shown, Num); Segment < First + Num; ++Segment)
		{
			Slots[ARoadView::SlotOf(Segment, Num)] = Segment;
			++Refilled;
		}
		Shown = First;
		for (int64 Segment = First; Segment < First + Num; ++Segment)
		{
			if (Slots[ARoadView::SlotOf(Segment, Num)] != Segment)
			{
				AddError(FString::Printf(TEXT("A gap in the road at %.0f cm"), Distance));
				return false;
			}
		}
		if (First * Length > Distance - 1500.0 || (First + Num) * Length < Distance + 18000.0)
		{
			AddError(FString::Printf(TEXT("The road is too short at %.0f cm"), Distance));
			return false;
		}
	}
	TestEqual(TEXT("Each new segment is filled once"), Refilled, Num + 999);
	TestTrue(TEXT("A jump back or far ahead fills everything"), ARoadView::FirstToFill(-1, 500, Num) == -1 && ARoadView::FirstToFill(900, 500, Num) == 900);
	return true;
}

// Machines

RUN_TEST(FRosterTest, "Machines.Roster")
bool FRosterTest::RunTest(const FString&)
{
	const TArray<TObjectPtr<UMachineDefinition>>& Machines = ShippedMode().GetMachines();
	if (!TestTrue(TEXT("There are machines to choose from"), Machines.Num() >= 3)) { return false; }
	TSet<FString> Names;
	for (const UMachineDefinition* Machine : Machines)
	{
		if (!TestNotNull(TEXT("Machine"), Machine)) { return false; }
		const FString Name = Machine->Name.ToString();
		Names.Add(Name);
		TestTrue(Name + TEXT(" has at least two skins"), Machine->Skins.Num() >= 2);
		const URunBalance& Own = *Machine->MakeBalance(Shipped(), GetTransientPackage());
		// A better machine in every respect would make the others pointless.
		const int32 Better = (Own.MaxHealth > Shipped().MaxHealth) + (Own.MaxWater / Own.WaterPerSecond > 1.01f * Shipped().MaxWater / Shipped().WaterPerSecond) + (Own.LaneChangeTime < Shipped().LaneChangeTime);
		const int32 Worse = (Own.MaxHealth < Shipped().MaxHealth) + (Own.MaxWater / Own.WaterPerSecond < 0.99f * Shipped().MaxWater / Shipped().WaterPerSecond) + (Own.LaneChangeTime > Shipped().LaneChangeTime);
		TestTrue(Name + TEXT(" has strengths and weaknesses"), (Better > 0) == (Worse > 0));
		TestTrue(Name + TEXT(" keeps speed, damage and size"), Own.StartSpeed == Shipped().StartSpeed && Own.MaxSpeed == Shipped().MaxSpeed && Own.Van.Damage == Shipped().Van.Damage
			&& Own.MachineHalfWidth == Shipped().MachineHalfWidth && Own.MachineHalfLength == Shipped().MachineHalfLength);
	}
	TestEqual(TEXT("Names are different"), Names.Num(), Machines.Num());
	const FMachineStats& First = Machines[0]->Stats;
	TestTrue(TEXT("The first machine plays exactly like the accepted game"), First.Health == 1.f && First.WaterTank == 1.f && First.WaterUse == 1.f && First.LaneChangeTime == 1.f);
	return true;
}

RUN_TEST(FBeltTest, "Machines.TracksCloseUp")
bool FBeltTest::RunTest(const FString&)
{
	int32 Tested = 0;
	for (const UMachineDefinition* Machine : ShippedMode().GetMachines())
	{
		const FMachineBelt& Belt = Machine->Belt;
		if (!Belt.Link) { continue; }
		++Tested;
		if (!TestTrue(TEXT("The belt has links and a sensible size"), Belt.LinksOnEachSide >= 4 && Belt.Radius > 0.f && Belt.Front > Belt.Back)) { return false; }
		const double Step = Belt.Length() / 500.0;
		for (int32 Index = 0; Index < 500; ++Index)
		{
			const FTransform Here = Belt.At(Index * Step);
			const FTransform Next = Belt.At((Index + 1) * Step);
			const FVector Way = Next.GetLocation() - Here.GetLocation();
			if (FMath::Abs(Way.Size() - Step) > 0.05 * Step || FVector::DotProduct(Way.GetSafeNormal(), Here.GetRotation().GetForwardVector()) < 0.99)
			{
				AddError(FString::Printf(TEXT("The path jumps, or a link does not lie along it, at %.1f cm"), Index * Step));
			}
		}
		TestTrue(TEXT("It repeats"), Belt.At(Belt.Length() + 5.0).Equals(Belt.At(5.0), 0.01) && Belt.At(-5.0).Equals(Belt.At(Belt.Length() - 5.0), 0.01));
	}
	TestTrue(TEXT("A machine with tracks was tested"), Tested > 0);
	return true;
}

RUN_TEST(FShowMachineTest, "Machines.PartsAndSkins")
bool FShowMachineTest::RunTest(const FString&)
{
	UWorld* World = UWorld::CreateWorld(EWorldType::Game, false);
	ADrillMachine* Shown = World->SpawnActor<ADrillMachine>();
	auto Count = [Shown] { TInlineComponentArray<UStaticMeshComponent*> All(Shown); return All.Num(); };
	const int32 Empty = Count();
	TestTrue(TEXT("There are machines"), !ShippedMode().GetMachines().IsEmpty());
	TArray<int32> Counts;
	for (int32 Round = 0; Round < 3; ++Round)
	{
		int32 Index = 0;
		for (const UMachineDefinition* Machine : ShippedMode().GetMachines())
		{
			for (int32 Skin = 0; Skin < Machine->Skins.Num(); ++Skin, ++Index)
			{
				Shown->ShowMachine(Machine, Skin);
				const TArray<UStaticMeshComponent*> Pieces = Shown->GetPieces();
				TestEqual(TEXT("Every part is there"), Pieces.Num(), Machine->Parts.Num() + (Machine->Belt.Link ? 1 : 0));
				double HalfWidth = 0.0;
				for (const UStaticMeshComponent* Piece : Pieces)
				{
					TestTrue(TEXT("Every part wears the skin"), Piece->GetMaterial(0) == Machine->Skins[Skin].Material);
					TestTrue(TEXT("No part can collide"), Piece->GetCollisionEnabled() == ECollisionEnabled::NoCollision);
					HalfWidth = FMath::Max(HalfWidth, FMath::Abs(Piece->GetRelativeLocation().Y) + Piece->GetStaticMesh()->GetBoundingBox().GetExtent().Y * Piece->GetRelativeScale3D().Y);
				}
				TestTrue(TEXT("Fits into its lane"), HalfWidth > Shipped().MachineHalfWidth && HalfWidth < 0.5 * Shipped().LaneWidth);
				if (Round == 0) { Counts.Add(Count()); }
				TestEqual(TEXT("Changing machines leaves nothing behind"), Count(), Counts[Index]);
			}
		}
	}
	Shown->ShowMachine(nullptr, 0);
	TestEqual(TEXT("All parts go away"), Count(), Empty);
	World->DestroyWorld(false);
	return true;
}

RUN_TEST(FObstacleSizeTest, "Track.ObstaclesLookLikeTheyCollide")
bool FObstacleSizeTest::RunTest(const FString&)
{
	const UClass* Road = LoadClass<ARoadView>(nullptr, TEXT("/Game/Road/BP_Road.BP_Road_C"));
	if (!TestNotNull(TEXT("Road"), Road)) { return false; }
	for (const TPair<ETrackItem, TObjectPtr<UStaticMesh>>& Pair : Road->GetDefaultObject<ARoadView>()->GetItemMeshes())
	{
		if (!IsObstacle(Pair.Key)) { continue; }
		const FObstacleBalance& Rules = Shipped().GetObstacle(Pair.Key);
		const FVector Half = Pair.Value->GetBoundingBox().GetExtent();
		TestTrue(Pair.Value->GetName() + TEXT(" is about as wide as its collision"), FMath::Abs(Half.Y - Rules.HalfWidth) < 15.0);
		TestTrue(Pair.Value->GetName() + TEXT(" is about as long as its collision"), FMath::Abs(Half.X - Rules.HalfLength) < 15.0);
	}
	return true;
}

// Vibration

RUN_TEST(FHapticsTest, "Feedback.Vibration")
bool FHapticsTest::RunTest(const FString&)
{
	for (const ERunEvent Event : {ERunEvent::StarCollected, ERunEvent::WaterCollected, ERunEvent::ObstacleSmashed, ERunEvent::LaneChanged, ERunEvent::LowHealth, ERunEvent::LowWater, ERunEvent::WaterEmpty})
	{
		TestTrue(TEXT("Ordinary play does not vibrate"), Haptics::ForEvent(Event) == EHaptic::None);
	}
	for (const ERunState State : {ERunState::Menu, ERunState::Running, ERunState::Paused})
	{
		TestTrue(TEXT("Menus and pausing do not vibrate"), Haptics::ForState(State) == EHaptic::None);
	}
	TestTrue(TEXT("Nothing has no pattern"), Haptics::GetPattern(EHaptic::None).IsEmpty());

	TArray<TArray<int64>> Seen;
	for (const EHaptic Haptic : {Haptics::ForEvent(ERunEvent::ObstacleHit), Haptics::ForState(ERunState::Failed), Haptics::ForState(ERunState::Completed), EHaptic::SwitchedOn})
	{
		const TArray<int64> Pattern(Haptics::GetPattern(Haptic));
		int64 Total = 0;
		for (int32 Index = 0; Index < Pattern.Num(); ++Index)
		{
			Total += Pattern[Index];
			TestTrue(TEXT("Every pulse is long enough to feel"), Index % 2 == 0 || Pattern[Index] >= 30);
		}
		TestTrue(TEXT("Pairs of pause and pulse that begin at once"), Pattern.Num() >= 2 && Pattern.Num() % 2 == 0 && Pattern[0] == 0);
		TestTrue(TEXT("Short"), Total <= 500);
		TestFalse(TEXT("Different from the others"), Seen.Contains(Pattern));
		Seen.Add(Pattern);
	}
	return true;
}

RUN_TEST(FSaveTest, "Settings.AreKept")
bool FSaveTest::RunTest(const FString&)
{
	// Through memory, so that the player's own save file is left alone.
	for (const bool bVibration : {false, true})
	{
		URoadCrashSave* Save = NewObject<URoadCrashSave>();
		Save->bVibration = bVibration;
		Save->Quality = 2;
		Save->VolumeStep = 1;
		Save->BestEndlessScore = 1234;
		TArray<uint8> Bytes;
		TestTrue(TEXT("Saves"), UGameplayStatics::SaveGameToMemory(Save, Bytes));
		const URoadCrashSave* Loaded = Cast<URoadCrashSave>(UGameplayStatics::LoadGameFromMemory(Bytes));
		if (!TestNotNull(TEXT("Loads"), Loaded)) { return false; }
		TestEqual(TEXT("Vibration"), Loaded->bVibration, bVibration);
		TestTrue(TEXT("Everything else"), Loaded->Quality == 2 && Loaded->VolumeStep == 1 && Loaded->BestEndlessScore == 1234);
	}
	return true;
}

// Lifecycle

RUN_TEST(FLifecycleTest, "Run.Lifecycle")
bool FLifecycleTest::RunTest(const FString&)
{
	FRunSimulation Run;
	Run.Reset(Shipped(), ERunMode::Level, 9);
	Play(Run, 1.0);
	TestTrue(TEXT("Nothing moves in the menu"), Run.GetState() == ERunState::Menu && Run.GetDistance() == 0.0);
	TestFalse(TEXT("The menu cannot be paused"), Run.Pause());
	Run.Start();
	Play(Run, 2.0);
	TestTrue(TEXT("Runs"), Run.GetDistance() > 1000.0);
	TestTrue(TEXT("Pauses"), Run.Pause());
	const double Distance = Run.GetDistance();
	const float Water = Run.GetWater();
	Play(Run, 5.0);
	TestTrue(TEXT("Movement and water stop while paused"), Run.GetDistance() == Distance && Run.GetWater() == Water);
	TestFalse(TEXT("No steering while paused"), Run.ChangeLane(1));
	TestTrue(TEXT("Resumes"), Run.Resume());
	TestTrue(TEXT("The level can be completed"), PlayUntilState(Run, ERunState::Completed, 300.0, true));
	TestEqual(TEXT("Ends exactly at the finish"), Run.GetDistance(), Shipped().LevelLength());
	TestEqual(TEXT("Progress is full"), Run.GetLevelProgress(), 1.f);
	TestFalse(TEXT("A finished run cannot resume"), Run.Resume());
	Run.ReturnToMenu();
	TestTrue(TEXT("Back in the menu with a clean run"), Run.GetState() == ERunState::Menu && Run.GetStars() == 0 && Run.GetDistance() == 0.0);

	// The same object must give the same run every time, whatever was played on it before.
	FString First;
	for (int32 Round = 0; Round < 3; ++Round)
	{
		Run.Reset(Shipped(), Round == 1 ? ERunMode::Level : ERunMode::Endless, 9);
		Run.Start();
		Play(Run, 25.0);
		const FString Result = FString::Printf(TEXT("%.2f %.1f %d"), Run.GetDistance(), Run.GetHealth(), Run.GetScore());
		if (Round == 0) { First = Result; }
		if (Round == 2) { TestEqual(TEXT("Nothing leaks from one run into the next"), Result, First); }
	}
	return true;
}

#undef RUN_TEST

#endif // WITH_DEV_AUTOMATION_TESTS
