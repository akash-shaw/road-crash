#include "Misc/AutomationTest.h"

#if WITH_DEV_AUTOMATION_TESTS

#include "Feedback/RunSoundscape.h"
#include "Game/RoadCrashGameMode.h"
#include "Game/RoadCrashSettings.h"
#include "Kismet/GameplayStatics.h"
#include "Player/DrillMachine.h"
#include "Player/MachineDefinition.h"
#include "Progress/Campaign.h"
#include "Progress/PlayerProgress.h"
#include "Progress/SaveStore.h"
#include "Progress/Tips.h"
#include "Road/RoadView.h"
#include "Run/RunBalance.h"
#include "Run/RunSimulation.h"
#include "UI/ScreenStyle.h"
#include "UObject/StrongObjectPtr.h"

#define PROGRESS_TEST(Name, Path) IMPLEMENT_SIMPLE_AUTOMATION_TEST(Name, "RoadCrash." Path, EAutomationTestFlags_ApplicationContextMask | EAutomationTestFlags::ProductFilter)

namespace
{
	constexpr double ProgressStep = 1.0 / 60.0;

	const ARoadCrashGameMode& ShippedGame()
	{
		UClass* Class = LoadClass<ARoadCrashGameMode>(nullptr, TEXT("/Game/Core/BP_GameMode.BP_GameMode_C"));
		checkf(Class, TEXT("BP_GameMode is missing"));
		return *Class->GetDefaultObject<ARoadCrashGameMode>();
	}

	/** Two levels in the first environment, one in the second and none in the third. */
	struct FSmallCampaign
	{
		TStrongObjectPtr<UCampaign> Campaign{NewObject<UCampaign>()};
		TStrongObjectPtr<UMachineDefinition> Free{NewObject<UMachineDefinition>()};
		TStrongObjectPtr<UMachineDefinition> Paid{NewObject<UMachineDefinition>()};

		FSmallCampaign()
		{
			const TCHAR* Ids[] = {TEXT("A1"), TEXT("A2"), TEXT("B1")};
			Campaign->Environments.SetNum(3);
			Campaign->StarsToGoOn = 4;
			for (int32 Index = 0; Index < 3; ++Index)
			{
				ULevelDefinition* Level = NewObject<ULevelDefinition>(Campaign.Get());
				Level->Id = Ids[Index];
				FMission& Mission = Level->Missions.AddDefaulted_GetRef();
				Mission.Id = FName(FString(Ids[Index]) + TEXT(".Clean"));
				Mission.Objective = EObjective::NoHits;
				Mission.Crowns = 2;
				Campaign->Environments[Index / 2].Levels.Add(Level);
			}
			Campaign->Environments[0].Id = TEXT("A");
			Campaign->Environments[1].Id = TEXT("B");
			Campaign->Environments[2].Id = TEXT("C");
			SetUp(*Free, TEXT("Free"), 0);
			SetUp(*Paid, TEXT("Paid"), 4);
		}

		static void SetUp(UMachineDefinition& Machine, const TCHAR* Id, int32 Price)
		{
			Machine.Id = Id;
			Machine.Price = Price;
			Machine.Skins.SetNum(2);
			Machine.Skins[0].Id = TEXT("Plain");
			Machine.Skins[1].Id = TEXT("Fancy");
			Machine.Skins[1].Price = 3;
		}

		const ULevelDefinition& Level(int32 Index) const { return *Campaign->Environments[Index / 2].Levels[Index % 2]; }
	};

	FRunSummary Finished(int32 Stars, float Health, int32 Hits)
	{
		FRunSummary Run;
		Run.bCompleted = true;
		Run.Score = 1000 + Stars;
		Run.Stars = Stars;
		Run.StarsInLevel = 100;
		Run.HealthFraction = Health;
		Run.Hits = Hits;
		return Run;
	}

	/** A slot of its own, so that no test ever touches a player's file. */
	struct FTestSlot
	{
		const FString Name = TEXT("RoadCrashAutomationTest");
		FTestSlot() { Clear(); }
		~FTestSlot() { Clear(); }
		void Clear() const
		{
			SaveStore::Flush();
			for (const FString& Slot : {Name, SaveStore::CopySlot(Name), SaveStore::DamagedSlot(Name)}) { UGameplayStatics::DeleteGameInSlot(Slot, 0); }
		}
		static void Damage(const FString& Slot, bool bCut)
		{
			TArray<uint8> Bytes;
			UGameplayStatics::LoadDataFromSlot(Bytes, Slot, 0);
			if (bCut) { Bytes.SetNum(Bytes.Num() / 2); }
			else { Bytes[Bytes.Num() / 2] ^= 0x5a; }
			UGameplayStatics::SaveDataToSlot(Bytes, Slot, 0);
		}
	};
}

// Progress

PROGRESS_TEST(FUnlockTest, "Progress.StarsOpenLevels")
bool FUnlockTest::RunTest(const FString&)
{
	const FSmallCampaign Small;
	const UCampaign& Campaign = *Small.Campaign;
	FPlayerProgress Progress;
	TestTrue(TEXT("The first level is open"), Progress.IsLevelOpen(Campaign, TEXT("A1")));
	TestFalse(TEXT("The second is not"), Progress.IsLevelOpen(Campaign, TEXT("A2")));

	FRunSummary Failed = Finished(100, 0.f, 5);
	Failed.bCompleted = false;
	Progress.Record(Campaign, &Small.Level(0), Failed);
	TestTrue(TEXT("A failed run gives neither stars nor crowns"), Progress.AllStars() == 0 && Progress.GetCrowns() == 0);

	const FRunRewards First = Progress.Record(Campaign, &Small.Level(0), Finished(10, 0.2f, 3));
	TestEqual(TEXT("Finishing opens the next level"), First.OpenedLevel, FName(TEXT("A2")));
	TestEqual(TEXT("One star"), Progress.GetLevel(TEXT("A1")).Stars(), 1);
	Progress.Record(Campaign, &Small.Level(0), Finished(10, 0.9f, 1));
	Progress.Record(Campaign, &Small.Level(0), Finished(90, 0.2f, 1));
	TestEqual(TEXT("Goals from different runs add up"), Progress.GetLevel(TEXT("A1")).Stars(), 3);
	TestEqual(TEXT("The best score is kept, also from a run that failed"), Progress.GetLevel(TEXT("A1")).BestScore, 1100);

	TestFalse(TEXT("Stars alone do not open the next environment"), Progress.IsEnvironmentOpen(Campaign, 1));
	Progress.Record(Campaign, &Small.Level(1), Finished(0, 0.1f, 1));
	TestTrue(TEXT("Its last level and enough stars do"), Progress.IsLevelOpen(Campaign, TEXT("B1")));
	TestFalse(TEXT("An environment without levels never opens"), Progress.IsEnvironmentOpen(Campaign, 2));
	TestTrue(TEXT("Endless mode can use what is open"), Progress.OpenEnvironments(Campaign) == TArray<int32>({0, 1}) && FPlayerProgress().OpenEnvironments(Campaign) == TArray<int32>({0}));
	Progress.Record(Campaign, &Small.Level(2), Finished(0, 0.1f, 1));
	Small.Campaign->StarsToGoOn = 6;
	TestTrue(TEXT("What was played stays open, also if an update asks for more"), Progress.IsLevelOpen(Campaign, TEXT("B1")));
	TestFalse(TEXT("An unknown level is closed"), Progress.IsLevelOpen(Campaign, TEXT("Nowhere")));
	return true;
}

PROGRESS_TEST(FPaidOnceTest, "Progress.RewardsPayOnce")
bool FPaidOnceTest::RunTest(const FString&)
{
	const FSmallCampaign Small;
	const UCampaign& Campaign = *Small.Campaign;
	FPlayerProgress Progress;
	const FRunRewards First = Progress.Record(Campaign, &Small.Level(0), Finished(90, 1.f, 0));
	TestEqual(TEXT("First finish and mission"), First.Crowns(), 1 + 2);
	TestTrue(TEXT("The mission is done"), Progress.IsMissionDone(TEXT("A1.Clean")));
	const FRunRewards Again = Progress.Record(Campaign, &Small.Level(0), Finished(90, 1.f, 0));
	TestTrue(TEXT("The same run again changes nothing"), Again.Crowns() == 0 && Again.NewGoals == 0 && !Again.bNewBest && Progress.GetCrowns() == 3);
	Progress.Record(Campaign, &Small.Level(1), Finished(90, 1.f, 1));
	TestEqual(TEXT("A finish, and every star of the environment"), Progress.GetCrowns(), 3 + 1 + Campaign.CrownsForAllStars);

	FRunSummary Endless;
	Endless.Mode = ERunMode::Endless;
	Endless.Metres = 2 * Campaign.EndlessRecordMetres + 1;
	TestEqual(TEXT("Two marks passed at once"), Progress.Record(Campaign, nullptr, Endless).Crowns(), 2);
	TestEqual(TEXT("Not paid again"), Progress.Record(Campaign, nullptr, Endless).Crowns(), 0);
	Endless.Metres = 100 * Campaign.EndlessRecordMetres;
	Progress.Record(Campaign, nullptr, Endless);
	TestEqual(TEXT("Endless mode has a limit"), Progress.GetCrowns(), 4 + Campaign.CrownsForAllStars + Campaign.EndlessCrowns);
	return true;
}

PROGRESS_TEST(FMissionTest, "Progress.Missions")
bool FMissionTest::RunTest(const FString&)
{
	auto Judge = [](EObjective Objective, float Amount, const FRunSummary& Run)
	{
		FMission Mission;
		Mission.Objective = Objective;
		Mission.Amount = Amount;
		Mission.Machine = TEXT("Mammoth");
		return Mission.Judge(Run);
	};
	FRunSummary Going = Finished(20, 1.f, 0);
	Going.bCompleted = false;
	Going.LowestWater = 0.6f;
	Going.Machine = TEXT("Mammoth");
	TestTrue(TEXT("Nothing is lost while it can still be done"), Judge(EObjective::NoHits, 0.f, Going) == EMissionState::Open
		&& Judge(EObjective::Stars, 50.f, Going) == EMissionState::Open && Judge(EObjective::Water, 0.5f, Going) == EMissionState::Open);
	FRunSummary Hurt = Going;
	Hurt.Hits = 1;
	Hurt.LowestWater = 0.4f;
	Hurt.Machine = TEXT("Badger");
	TestTrue(TEXT("Lost for good"), Judge(EObjective::NoHits, 0.f, Hurt) == EMissionState::Missed && Judge(EObjective::Water, 0.5f, Hurt) == EMissionState::Missed
		&& Judge(EObjective::Machine, 0.f, Hurt) == EMissionState::Missed);
	FRunSummary Done = Finished(50, 0.75f, 0);
	Done.LowestWater = 0.5f;
	Done.Machine = TEXT("Mammoth");
	TestTrue(TEXT("Exactly enough is enough"), Judge(EObjective::NoHits, 0.f, Done) == EMissionState::Done && Judge(EObjective::Stars, 50.f, Done) == EMissionState::Done
		&& Judge(EObjective::Health, 0.75f, Done) == EMissionState::Done && Judge(EObjective::Water, 0.5f, Done) == EMissionState::Done && Judge(EObjective::Machine, 0.f, Done) == EMissionState::Done);
	return true;
}

PROGRESS_TEST(FPurchaseTest, "Progress.Purchases")
bool FPurchaseTest::RunTest(const FString&)
{
	const FSmallCampaign Small;
	FPlayerProgress Progress;
	TestTrue(TEXT("The free machine is owned"), Progress.OwnsMachine(*Small.Free) && Progress.OwnsSkin(*Small.Free, 0));
	TestFalse(TEXT("Nothing without crowns"), Progress.Buy(*Small.Paid, 0));
	TestFalse(TEXT("What is locked cannot be chosen"), Progress.Choose(*Small.Paid, 0));
	Progress.Rewards.Add(TEXT("Gift"), 6);
	TestFalse(TEXT("A skin needs its machine"), Progress.Buy(*Small.Paid, 1));
	TestTrue(TEXT("Buys the machine"), Progress.Buy(*Small.Paid, 0));
	TestFalse(TEXT("Not twice"), Progress.Buy(*Small.Paid, 0));
	TestEqual(TEXT("Paid once"), Progress.GetCrowns(), 2);
	TestFalse(TEXT("Too expensive now"), Progress.Buy(*Small.Paid, 1));
	TestEqual(TEXT("A refused purchase costs nothing"), Progress.GetCrowns(), 2);
	TestTrue(TEXT("Chooses it"), Progress.Choose(*Small.Paid, 0) && Progress.Machine == Small.Paid->Id);
	Progress.Skins.Add(Small.Paid->Id, TEXT("Fancy"));
	TestEqual(TEXT("A skin that is not owned is not worn"), Progress.ChosenSkin(*Small.Paid), 0);
	TestFalse(TEXT("No such skin"), Progress.Buy(*Small.Free, 7));
	return true;
}

PROGRESS_TEST(FEconomyTest, "Progress.EverythingCanBeReached")
bool FEconomyTest::RunTest(const FString&)
{
	const UCampaign* Campaign = ShippedGame().GetCampaign();
	if (!TestNotNull(TEXT("The game has a campaign"), Campaign)) { return false; }
	int32 Income = Campaign->EndlessCrowns;
	TSet<FName> Ids;
	for (const FCampaignEnvironment& Environment : Campaign->Environments)
	{
		if (!Environment.Levels.IsEmpty()) { Income += Campaign->CrownsForAllStars; }
		for (const ULevelDefinition* Level : Environment.Levels)
		{
			if (!TestNotNull(TEXT("Level"), Level)) { return false; }
			bool bKnown = false;
			Ids.Add(Level->Id, &bKnown);
			TestFalse(TEXT("Level ids are different"), bKnown);
			Income += Level->Crowns;
			for (const FMission& Mission : Level->Missions)
			{
				Ids.Add(Mission.Id, &bKnown);
				TestFalse(TEXT("Mission ids are different"), bKnown);
				Income += Mission.Crowns;
			}
		}
	}
	int32 Prices = 0;
	for (const UMachineDefinition* Machine : ShippedGame().GetMachines())
	{
		Prices += Machine->Price;
		for (const FMachineSkin& Skin : Machine->Skins) { Prices += Skin.Price; }
	}
	AddInfo(FString::Printf(TEXT("%d crowns can be earned, everything costs %d"), Income, Prices));
	TestTrue(TEXT("Everything can be bought with what the game gives"), Income >= Prices);
	TestEqual(TEXT("The first machine is free"), ShippedGame().GetMachines()[0]->Price, 0);
	return true;
}

// Saved games

PROGRESS_TEST(FSaveRoundTripTest, "Save.KeepsEverything")
bool FSaveRoundTripTest::RunTest(const FString&)
{
	const FTestSlot Slot;
	const FSmallCampaign Small;
	ESaveState State = ESaveState::Good;
	TestNull(TEXT("No file at first"), SaveStore::Load(Slot.Name, State));
	TestTrue(TEXT("That is a new player"), State == ESaveState::None);

	URoadCrashSave* Save = NewObject<URoadCrashSave>();
	Save->Version = URoadCrashSave::CurrentVersion;
	Save->Quality = 2;
	Save->VolumeStep = 1;
	Save->MusicStep = 2;
	Save->bVibration = false;
	Save->bTips = false;
	Save->SeenTips.Add(FTip::Hit);
	Save->BestEndlessScore = 777;
	Save->BestJourneyScore = 888;
	Save->Progress.Record(*Small.Campaign, &Small.Level(0), Finished(90, 1.f, 0));
	Save->Progress.Rewards.Add(TEXT("Gift"), 10);
	Save->Progress.Buy(*Small.Paid, 0);
	Save->Progress.Buy(*Small.Paid, 1);
	Save->Progress.Choose(*Small.Paid, 1);
	const int32 Crowns = Save->Progress.GetCrowns();
	SaveStore::Store(*Save, Slot.Name);
	SaveStore::Flush();

	const URoadCrashSave* Read = SaveStore::Load(Slot.Name, State);
	if (!TestNotNull(TEXT("Read back"), Read)) { return false; }
	TestTrue(TEXT("Whole"), State == ESaveState::Good);
	TestTrue(TEXT("Options"), Read->Quality == 2 && Read->VolumeStep == 1 && Read->MusicStep == 2 && !Read->bVibration && Read->BestEndlessScore == 777 && Read->BestJourneyScore == 888);
	TestTrue(TEXT("Tips that were seen"), !Read->bTips && Read->SeenTips.Num() == 1 && Read->SeenTips.Contains(FTip::Hit));
	TestTrue(TEXT("Levels and missions"), Read->Progress.GetLevel(TEXT("A1")).Stars() == 3 && Read->Progress.GetLevel(TEXT("A1")).BestScore == 1090 && Read->Progress.IsMissionDone(TEXT("A1.Clean")));
	TestTrue(TEXT("Crowns, machine and skin"), Read->Progress.GetCrowns() == Crowns && Read->Progress.Machine == Small.Paid->Id && Read->Progress.ChosenSkin(*Small.Paid) == 1);
	FPlayerProgress Later = Read->Progress;
	TestEqual(TEXT("A restart does not pay a reward again"), Later.Record(*Small.Campaign, &Small.Level(0), Finished(90, 1.f, 0)).Crowns(), 0);
	return true;
}

PROGRESS_TEST(FSaveDamageTest, "Save.SurvivesDamage")
bool FSaveDamageTest::RunTest(const FString&)
{
	for (const bool bCut : {false, true})
	{
		const FTestSlot Slot;
		URoadCrashSave* Save = NewObject<URoadCrashSave>();
		Save->Version = URoadCrashSave::CurrentVersion;
		Save->BestEndlessScore = 4321;
		SaveStore::Store(*Save, Slot.Name);
		SaveStore::Flush();

		ESaveState State = ESaveState::None;
		FTestSlot::Damage(Slot.Name, bCut);
		const URoadCrashSave* Read = SaveStore::Load(Slot.Name, State);
		TestTrue(TEXT("The copy takes over"), Read && Read->BestEndlessScore == 4321 && State == ESaveState::FromCopy);

		FTestSlot::Damage(SaveStore::CopySlot(Slot.Name), bCut);
		Read = SaveStore::Load(Slot.Name, State);
		TestTrue(TEXT("The main file was repaired at once"), Read && Read->BestEndlessScore == 4321 && State == ESaveState::Good);

		FTestSlot::Damage(Slot.Name, bCut);
		TestNull(TEXT("Nothing is made up when both are damaged"), SaveStore::Load(Slot.Name, State));
		TestTrue(TEXT("The loss is reported"), State == ESaveState::Lost);
		TestTrue(TEXT("The damaged file is kept"), UGameplayStatics::DoesSaveGameExist(SaveStore::DamagedSlot(Slot.Name), 0));
	}
	return true;
}

PROGRESS_TEST(FSaveStoppedTest, "Save.StoppedBetweenTwoFiles")
bool FSaveStoppedTest::RunTest(const FString&)
{
	const FTestSlot Slot;
	URoadCrashSave* Save = NewObject<URoadCrashSave>();
	Save->Version = URoadCrashSave::CurrentVersion;
	Save->BestEndlessScore = 100;
	SaveStore::Store(*Save, Slot.Name);
	SaveStore::Flush();
	TArray<uint8> Older;
	UGameplayStatics::LoadDataFromSlot(Older, Slot.Name, 0);
	Save->BestEndlessScore = 200;
	SaveStore::Store(*Save, Slot.Name);
	SaveStore::Flush();
	// As if only the copy had been written the second time
	UGameplayStatics::SaveDataToSlot(Older, Slot.Name, 0);
	ESaveState State = ESaveState::None;
	const URoadCrashSave* Read = SaveStore::Load(Slot.Name, State);
	TestTrue(TEXT("The newer file wins"), Read && Read->BestEndlessScore == 200 && State == ESaveState::Good);
	return true;
}

PROGRESS_TEST(FSaveUpgradeTest, "Save.UpgradesOldFiles")
bool FSaveUpgradeTest::RunTest(const FString&)
{
	const FTestSlot Slot;
	URoadCrashSave* Old = NewObject<URoadCrashSave>();
	Old->Quality = 0;
	Old->VolumeStep = 2;
	Old->BestLevelScore = 2500;
	Old->BestEndlessScore = 9000;
	// The accepted first version wrote the file directly, without an ending or a copy.
	UGameplayStatics::SaveGameToSlot(Old, Slot.Name, 0);
	ESaveState State = ESaveState::None;
	URoadCrashSave* Read = SaveStore::Load(Slot.Name, State);
	if (!TestNotNull(TEXT("An old file can be read"), Read)) { return false; }
	TestTrue(TEXT("It counts as whole"), State == ESaveState::Good);
	Read->Upgrade(TEXT("A1"));
	TestEqual(TEXT("Version"), Read->Version, URoadCrashSave::CurrentVersion);
	TestTrue(TEXT("Options and best scores stay"), Read->Quality == 0 && Read->VolumeStep == 2 && Read->BestEndlessScore == 9000 && Read->BestJourneyScore == 0 && Read->Progress.GetLevel(TEXT("A1")).BestScore == 2500);
	TestEqual(TEXT("The music is as loud as the sound was"), Read->MusicStep, 2);
	Read->Progress.Rewards.Add(TEXT("Gift"), 5);
	Read->MusicStep = 0;
	Read->Upgrade(TEXT("A1"));
	TestTrue(TEXT("Upgrading again changes nothing"), Read->MusicStep == 0 && Read->Progress.GetCrowns() == 5 && Read->Progress.GetLevel(TEXT("A1")).BestScore == 2500);
	return true;
}

PROGRESS_TEST(FTipTest, "Progress.TipsExplainEverythingOnce")
bool FTipTest::RunTest(const FString&)
{
	TSet<FName> Explained = {FTip::Swipe, FTip::Crowns};   // at the start of a run, and with a result
	for (const ERunEvent Type : {ERunEvent::StarCollected, ERunEvent::ObstacleHit, ERunEvent::LowWater, ERunEvent::ToolboxCollected}) { Explained.Add(FTip::For({Type})); }
	for (int32 Item = 0; Item < static_cast<int32>(ETrackItem::Count); ++Item)
	{
		const ETrackItem Kind = static_cast<ETrackItem>(Item);
		if (IsPowerUp(Kind)) { Explained.Add(FTip::For({ERunEvent::PowerUpCollected, Kind})); }
	}
	TestTrue(TEXT("Nothing to say about a change of lanes"), FTip::For({ERunEvent::LaneChanged}).IsNone());
	TestEqual(TEXT("Every tip has its moment"), Explained.Num(), FTip::All().Num());
	const UScreenStyle* Look = LoadObject<UScreenStyle>(nullptr, TEXT("/Game/UI/DA_ScreenStyle.DA_ScreenStyle"));
	if (!TestNotNull(TEXT("Style"), Look)) { return false; }
	for (const FName Id : Explained)
	{
		const FTip* Tip = FTip::Find(Id);
		if (!TestNotNull(FString::Printf(TEXT("Tip %s"), *Id.ToString()), Tip)) { continue; }
		TestTrue(FString::Printf(TEXT("Picture of %s"), *Id.ToString()), Look->Icons.FindRef(Tip->Icon) != nullptr);
		TestTrue(FString::Printf(TEXT("%s can be read at a glance"), *Id.ToString()), Tip->Text.ToString().Len() <= 75);
	}

	const FSmallCampaign Small;
	URoadCrashSave* Fresh = NewObject<URoadCrashSave>();
	Fresh->Version = 3;
	Fresh->Upgrade(TEXT("A1"));
	TestTrue(TEXT("Somebody who never finished a level is told everything"), Fresh->bTips && Fresh->SeenTips.IsEmpty());
	URoadCrashSave* Veteran = NewObject<URoadCrashSave>();
	Veteran->Version = 3;
	Veteran->Progress.Record(*Small.Campaign, &Small.Level(0), Finished(90, 1.f, 0));
	Veteran->Upgrade(TEXT("A1"));
	TestTrue(TEXT("Others are not told how to steer"), Veteran->SeenTips.Contains(FTip::Swipe) && !Veteran->SeenTips.Contains(TEXT("Magnet")));
	TestEqual(TEXT("Nothing else changes"), Veteran->Progress.GetLevel(TEXT("A1")).Stars(), 3);
	return true;
}

PROGRESS_TEST(FMusicPartTest, "Sound.MusicGoesOnAtAPart")
bool FMusicPartTest::RunTest(const FString&)
{
	TestEqual(TEXT("From the start at first"), URunSoundscape::NextPart(0.f, 64.f), 0.f);
	TestEqual(TEXT("The next part after a short run"), URunSoundscape::NextPart(20.f, 64.f), 32.f, 0.1f);
	TestTrue(TEXT("From the start again after the last part"), URunSoundscape::NextPart(63.f, 64.f) < 1.f);
	TestTrue(TEXT("Never beyond the end"), URunSoundscape::NextPart(1000.f, 64.f) < 64.f);
	TestEqual(TEXT("Without a length"), URunSoundscape::NextPart(5.f, 0.f), 0.f);
	return true;
}

PROGRESS_TEST(FSaveCleanTest, "Save.RejectsImpossibleValues")
bool FSaveCleanTest::RunTest(const FString&)
{
	FPlayerProgress Progress;
	Progress.Rewards.Add(TEXT("Good"), 3);
	Progress.Rewards.Add(TEXT("Huge"), MAX_int32);
	Progress.Purchases.Add(TEXT("Negative"), -50);
	Progress.Levels.Add(TEXT("A1")).Goals = 0xff;
	Progress.Levels.Add(TEXT("A2")).Goals = 6;
	Progress.BestEndlessMetres = -5;
	TestTrue(TEXT("Something was wrong"), Progress.Clean());
	TestEqual(TEXT("Only real rewards count"), Progress.GetCrowns(), 3);
	TestTrue(TEXT("Only real goals count"), Progress.GetLevel(TEXT("A1")).Stars() == 3 && Progress.GetLevel(TEXT("A2")).Stars() == 0 && Progress.BestEndlessMetres == 0);
	TestFalse(TEXT("Clean afterwards"), Progress.Clean());
	return true;
}

// Levels

PROGRESS_TEST(FLevelsTest, "Levels.FairAndSolvable")
bool FLevelsTest::RunTest(const FString&)
{
	const UCampaign* Campaign = ShippedGame().GetCampaign();
	if (!TestNotNull(TEXT("The game has a campaign"), Campaign)) { return false; }
	for (const FCampaignEnvironment& Environment : Campaign->Environments)
	{
		for (const ULevelDefinition* Level : Environment.Levels)
		{
			for (const UMachineDefinition* Machine : ShippedGame().GetMachines())
			{
				URunBalance* Balance = Machine->MakeBalance(ShippedGame().GetBaseBalance(), GetTransientPackage());
				Level->ApplyTo(*Balance);
				const FString Name = Level->Id.ToString() + TEXT(" with ") + Machine->Id.ToString();

				FTrackGenerator Track;
				Track.Reset(*Balance, ERunMode::Level, Level->Seed);
				Track.GenerateTo(Balance->LevelLength() + 10000.0);
				FTrackRow Previous{0.0, 0.0, RoadCrash::CentreLane};
				for (const FTrackRow& Row : Track.GetRows())
				{
					const double Time = (Row.Start - Previous.End - 2.0 * Balance->MachineHalfLength) / Balance->SpeedAt(ERunMode::Level, Row.Start);
					if (Time < Balance->ReactionTime * 0.98 + FMath::Abs(Row.SafeLane - Previous.SafeLane) * Balance->LaneChangeTime)
					{
						AddError(FString::Printf(TEXT("%s: only %.2f s before %.0f cm"), *Name, Time, Row.Start));
					}
					Previous = Row;
				}

				FRunSimulation Run;
				Run.Reset(*Balance, ERunMode::Level, Level->Seed);
				Run.Start();
				int32 Most[static_cast<int32>(ETrackItem::Count)] = {};
				for (double Time = 0.0; Time < 600.0 && Run.GetState() == ERunState::Running; Time += ProgressStep)
				{
					Run.SteerSafely();
					Run.Advance(ProgressStep);
					int32 Counts[static_cast<int32>(ETrackItem::Count)] = {};
					const double RoadEnd = ARoadView::RoadEnd(Run.GetDistance(), 3000.0, 8);
					for (const FTrackItem& Item : Run.GetTrack().GetItems()) { Counts[static_cast<int32>(Item.Type)] += Item.Distance < RoadEnd; }
					for (int32 Kind = 0; Kind < static_cast<int32>(ETrackItem::Count); ++Kind) { Most[Kind] = FMath::Max(Most[Kind], Counts[Kind]); }
				}
				for (int32 Kind = 0; Kind < static_cast<int32>(ETrackItem::Count); ++Kind)
				{
					const int32 Room = ARoadView::MaxShown(static_cast<ETrackItem>(Kind));
					TestTrue(FString::Printf(TEXT("%s: everything of kind %d can be drawn (%d of %d)"), *Name, Kind, Most[Kind], Room), Most[Kind] <= Room);
				}
				FRunSummary Summary = Run.GetSummary();
				Summary.Machine = Machine->Id;
				AddInfo(FString::Printf(TEXT("%s: %d of %d stars on the safe route, lowest water %.2f"), *Name, Summary.Stars, Summary.StarsInLevel, Summary.LowestWater));
				TestTrue(Name + TEXT(" has no more stars than it says"), Summary.Stars <= Summary.StarsInLevel);
				TestTrue(Name + TEXT(" can be finished without a hit"), Summary.bCompleted && Summary.Hits == 0 && Summary.HealthFraction == 1.f);
				TestTrue(Name + TEXT(" has enough water"), Summary.LowestWater > 0.f);
				TestTrue(Name + TEXT(" never puts the star goal out of reach"), Summary.Stars >= Campaign->StarsNeeded(Summary.StarsInLevel));
				for (const FMission& Mission : Level->Missions)
				{
					if (Mission.Objective == EObjective::Machine && Mission.Machine != Machine->Id) { continue; }
					TestTrue(Name + TEXT(" can do ") + Mission.Id.ToString(), Mission.Judge(Summary) == EMissionState::Done);
				}
			}
		}
	}
	return true;
}

PROGRESS_TEST(FCampaignTest, "Levels.CampaignGrows")
bool FCampaignTest::RunTest(const FString&)
{
	const UCampaign* Campaign = ShippedGame().GetCampaign();
	if (!TestNotNull(TEXT("The game has a campaign"), Campaign)) { return false; }
	TSet<int32> Seeds;
	const ULevelDefinition* First = nullptr;
	const ULevelDefinition* Last = nullptr;
	for (const FCampaignEnvironment& Environment : Campaign->Environments)
	{
		if (Environment.Levels.IsEmpty()) { continue; }
		TestEqual(Environment.Id.ToString() + TEXT(" has five levels"), Environment.Levels.Num(), 5);
		for (int32 Index = 0; Index < Environment.Levels.Num(); ++Index)
		{
			const ULevelDefinition* Level = Environment.Levels[Index];
			const FString Name = Level->Id.ToString();
			bool bKnown = false;
			Seeds.Add(Level->Seed, &bKnown);
			TestFalse(Name + TEXT(" has a track of its own"), bKnown);
			TestEqual(Name + TEXT(" has two missions"), Level->Missions.Num(), 2);
			if (Index > 0)
			{
				TestTrue(Name + TEXT(" is longer and harder than the one before"), Level->LengthMetres > Environment.Levels[Index - 1]->LengthMetres && Level->StartDifficulty > Environment.Levels[Index - 1]->StartDifficulty
					&& Level->EndDifficulty >= Environment.Levels[Index - 1]->EndDifficulty);
			}
			if (First && Index == 0)
			{
				TestTrue(Name + TEXT(" is harder than the first level of the last environment"), Level->EndDifficulty > First->EndDifficulty && Level->LengthMetres > First->LengthMetres);
				TestTrue(Name + TEXT(" lets the player breathe after the last level"), Level->EndDifficulty < Last->EndDifficulty);
			}
			if (Index == 0) { First = Level; }
			Last = Level;
		}
	}
	return true;
}

namespace
{
	/** A player for the test below. The numbers are assumptions, not measurements of people. */
	struct FPlayerKind
	{
		const TCHAR* Name;
		double Slowness;     // needs this part of the reaction time that the rules promise
		float Overlooks;     // the chance not to react to a row at all
		int32 Tries;         // plays a finished level this often again for goals and missions
	};

	/** One run of a level by this player. */
	FRunSummary PlayAs(const FPlayerKind& Player, const ULevelDefinition& Level, const URunBalance& Balance, FName Machine, FRandomStream& Luck)
	{
		constexpr double Step = 1.0 / 30.0;
		FRunSimulation Run;
		Run.Reset(Balance, ERunMode::Level, Level.Seed);
		Run.Start();
		double RowStart = -1.0;
		double Waited = 0.0;
		bool bOverlooked = false;
		while (Run.GetState() == ERunState::Running)
		{
			for (const FTrackRow& Row : Run.GetTrack().GetRows())
			{
				if (Row.End + Balance.MachineHalfLength > Run.GetDistance())
				{
					if (Row.Start != RowStart)
					{
						RowStart = Row.Start;
						Waited = 0.0;
						bOverlooked = Luck.FRand() < Player.Overlooks;
					}
					break;
				}
			}
			Waited += Step;
			if (!bOverlooked && Waited >= Balance.ReactionTime * Player.Slowness) { Run.SteerSafely(); }
			Run.Advance(Step);
		}
		FRunSummary Summary = Run.GetSummary();
		Summary.Machine = Machine;
		return Summary;
	}
}

PROGRESS_TEST(FPlayersTest, "Levels.PlayersOfEverySkillGetThrough")
bool FPlayersTest::RunTest(const FString&)
{
	const UCampaign* Campaign = ShippedGame().GetCampaign();
	if (!TestNotNull(TEXT("The game has a campaign"), Campaign)) { return false; }
	const TArray<TObjectPtr<UMachineDefinition>>& Machines = ShippedGame().GetMachines();
	const FPlayerKind Players[] = {{TEXT("Beginner"), 0.9, 0.12f, 0}, {TEXT("Casual"), 0.8, 0.05f, 1}, {TEXT("Regular"), 0.6, 0.02f, 4}, {TEXT("Expert"), 0.4, 0.002f, 12}};
	for (const FPlayerKind& Player : Players)
	{
		FRandomStream Luck(11);
		FPlayerProgress Progress;
		TMap<FString, URunBalance*> Rules;
		int32 Runs = 0;
		int32 Failed = 0;
		int32 MostTries = 0;
		int32 Earned = 0;
		FString Hardest;
		FString Bought;
		// Plays with what the missions ask for, if it is there, otherwise with the first machine.
		auto Play = [&](const ULevelDefinition& Level)
		{
			const UMachineDefinition* Machine = Machines[0];
			for (const FMission& Mission : Level.Missions)
			{
				const TObjectPtr<UMachineDefinition>* Wanted = Machines.FindByPredicate([&](const UMachineDefinition* One) { return One->Id == Mission.Machine; });
				if (Mission.Objective == EObjective::Machine && !Progress.IsMissionDone(Mission.Id) && Wanted && Progress.OwnsMachine(**Wanted)) { Machine = *Wanted; }
			}
			URunBalance*& Balance = Rules.FindOrAdd(Machine->Id.ToString() + Level.Id.ToString());
			if (!Balance)
			{
				Balance = Machine->MakeBalance(ShippedGame().GetBaseBalance(), GetTransientPackage());
				Level.ApplyTo(*Balance);
			}
			const FRunSummary Run = PlayAs(Player, Level, *Balance, Machine->Id, Luck);
			Earned += Progress.Record(*Campaign, &Level, Run).Crowns();
			++Runs;
			Failed += !Run.bCompleted;
			for (const UMachineDefinition* Next : Machines)
			{
				if (!Progress.OwnsMachine(*Next) && Progress.Buy(*Next, 0)) { Bought += FString::Printf(TEXT(", %s after %s"), *Next->Id.ToString(), *Level.Id.ToString()); }
			}
			return Run.bCompleted;
		};
		for (int32 Place = 0; Place < Campaign->Environments.Num(); ++Place)
		{
			const FCampaignEnvironment& Environment = Campaign->Environments[Place];
			for (const ULevelDefinition* Level : Environment.Levels)
			{
				int32 Tries = 1;
				while (!Play(*Level) && Tries < 30) { ++Tries; }
				if (Tries > MostTries)
				{
					MostTries = Tries;
					Hardest = Level->Id.ToString();
				}
				auto Complete = [&] { return Progress.GetLevel(Level->Id).Stars() == 3 && !Level->Missions.ContainsByPredicate([&](const FMission& One) { return !Progress.IsMissionDone(One.Id); }); };
				for (int32 Again = 0; Again < Player.Tries && !Complete(); ++Again) { Play(*Level); }
			}
			// Goes back for the stars that open the next road.
			for (int32 Again = 0; Again < 60 && Progress.StarsIn(*Campaign, Place) < Campaign->StarsToGoOn; ++Again)
			{
				const ULevelDefinition* Worst = nullptr;
				for (const ULevelDefinition* Level : Environment.Levels) { if (Progress.GetLevel(Level->Id).Stars() < 3) { Worst = Level; break; } }
				if (!Worst) { break; }
				Play(*(Again % 2 ? Environment.Levels[Again / 2 % Environment.Levels.Num()].Get() : Worst));
			}
			TestTrue(FString::Printf(TEXT("%s gets through %s"), Player.Name, *Environment.Id.ToString()), Progress.StarsIn(*Campaign, Place) >= Campaign->StarsToGoOn && Progress.GetLevel(Environment.Levels.Last()->Id).IsFinished());
		}
		AddInfo(FString::Printf(TEXT("%s: %d runs, %d broken down, at most %d tries (%s), %d of %d stars, %d crowns without endless mode%s"), Player.Name, Runs, Failed, MostTries, *Hardest, Progress.AllStars(), 3 * Campaign->NumLevels(), Earned, *Bought));
		TestTrue(FString::Printf(TEXT("%s is not stuck at any level"), Player.Name), MostTries <= 12);
		TestTrue(FString::Printf(TEXT("%s can buy a machine"), Player.Name), Progress.Purchases.Num() > 0);
	}
	return true;
}

// Power-ups

PROGRESS_TEST(FPowerUpTest, "PowerUps.TimesAndEffects")
bool FPowerUpTest::RunTest(const FString&)
{
	URunBalance* Balance = DuplicateObject(&ShippedGame().GetBaseBalance(), GetTransientPackage());
	Balance->SecondsBetweenPowerUps = Balance->SecondsBetweenToolboxes = 0.f;
	Balance->SecondsBetweenBottles = 100000.f;
	auto Begin = [Balance](int32 Seed)
	{
		FRunSimulation Run;
		Run.Reset(*Balance, ERunMode::Endless, Seed);
		Run.Start();
		return Run;
	};
	auto Play = [](FRunSimulation& Run, double Seconds) { for (double Time = 0.0; Time < Seconds; Time += ProgressStep) { Run.SteerSafely(); Run.Advance(ProgressStep); } };

	FRunSimulation Run = Begin(3);
	Run.Give(ETrackItem::WaterJet);
	const float Water = Run.GetWater();
	Play(Run, 0.5 * Balance->WaterJetTime);
	TestTrue(TEXT("The jet uses no water"), Run.GetWater() >= Water);
	const double Left = Run.GetPowerUp(ETrackItem::WaterJet);
	Run.Pause();
	Run.Advance(5.0);
	TestEqual(TEXT("A pause stops its time"), Run.GetPowerUp(ETrackItem::WaterJet), Left);
	Run.Resume();
	Run.Give(ETrackItem::Magnet);
	Run.Give(ETrackItem::WaterJet);
	TestTrue(TEXT("The same kind starts again and does not add up"), FMath::IsNearlyEqual(Run.GetPowerUp(ETrackItem::WaterJet), static_cast<double>(Balance->WaterJetTime), 0.001));
	TestTrue(TEXT("Different kinds run together"), Run.GetPowerUp(ETrackItem::Magnet) > 0.0);
	Play(Run, FMath::Max(Balance->WaterJetTime, Balance->MagnetTime) + 0.2);
	TestTrue(TEXT("Both end"), Run.GetPowerUp(ETrackItem::WaterJet) == 0.0 && Run.GetPowerUp(ETrackItem::Magnet) == 0.0);

	FRunSimulation Plain = Begin(9);
	FRunSimulation Pulling = Begin(9);
	Pulling.Give(ETrackItem::Magnet);
	Play(Plain, Balance->MagnetTime);
	Play(Pulling, Balance->MagnetTime);
	TestTrue(TEXT("The magnet never collects fewer stars"), Pulling.GetStars() >= Plain.GetStars());

	Run.Give(ETrackItem::Bumper);
	Run.Give(ETrackItem::Toolbox);
	Run.Reset(*Balance, ERunMode::Endless, 3);
	TestTrue(TEXT("Nothing is carried into the next run"), Run.GetPowerUp(ETrackItem::Bumper) == 0.0 && !Run.HasToolbox() && !Run.WasRepaired());
	return true;
}

PROGRESS_TEST(FRepairTest, "PowerUps.BumperAndToolbox")
bool FRepairTest::RunTest(const FString&)
{
	URunBalance* Balance = DuplicateObject(&ShippedGame().GetBaseBalance(), GetTransientPackage());
	Balance->SecondsBetweenPowerUps = Balance->SecondsBetweenToolboxes = 0.f;
	auto Until = [](FRunSimulation& Run, ERunEvent Type)
	{
		for (double Time = 0.0; Time < 400.0 && Run.GetState() == ERunState::Running; Time += ProgressStep)
		{
			Run.Advance(ProgressStep);
			if (Run.GetEvents().ContainsByPredicate([Type](const FRunEvent& Event) { return Event.Type == Type; })) { return true; }
			Run.GetEvents().Reset();
		}
		return false;
	};
	FRunSimulation Run;
	Run.Reset(*Balance, ERunMode::Endless, 3);
	Run.Start();
	Run.Give(ETrackItem::Bumper);
	TestTrue(TEXT("The bumper is used"), Until(Run, ERunEvent::BumperUsed));
	TestTrue(TEXT("It takes the damage once"), Run.GetHealth() == Balance->MaxHealth && Run.GetPowerUp(ETrackItem::Bumper) == 0.0 && Run.GetSummary().Hits == 0);
	Run.GetEvents().Reset();
	TestTrue(TEXT("The next hit counts"), Until(Run, ERunEvent::ObstacleHit));

	Run.Reset(*Balance, ERunMode::Endless, 3);
	Run.Start();
	Run.Give(ETrackItem::Toolbox);
	TestTrue(TEXT("The toolbox saves a broken machine"), Until(Run, ERunEvent::Repaired));
	TestTrue(TEXT("It goes on with part of its health"), Run.GetState() == ERunState::Running && FMath::IsNearlyEqual(Run.GetHealthFraction(), Balance->RepairedFraction, 0.01f));
	TestTrue(TEXT("It is protected for a moment, and the toolbox is used up"), Run.IsRecovering() && !Run.HasToolbox() && Run.WasRepaired());
	Run.GetEvents().Reset();
	Run.Give(ETrackItem::Toolbox);
	TestFalse(TEXT("Only one repair in a run"), Until(Run, ERunEvent::Repaired));
	TestTrue(TEXT("The second breakdown is final"), Run.GetState() == ERunState::Failed);
	return true;
}

// Camera

PROGRESS_TEST(FCameraPauseTest, "Camera.ArrivesDuringAPause")
bool FCameraPauseTest::RunTest(const FString&)
{
	// A pause in the first moments of a run used to freeze the camera on its way from the menu.
	float Blend = 0.f;
	for (int32 Index = 0; Index < 6; ++Index) { Blend = ADrillMachine::NextCameraBlend(Blend, ERunState::Running, static_cast<float>(ProgressStep), 0.8f); }
	TestTrue(TEXT("Still on its way after 0.1 s"), Blend > 0.f && Blend < 1.f);
	for (int32 Index = 0; Index < 180; ++Index) { Blend = ADrillMachine::NextCameraBlend(Blend, ERunState::Paused, static_cast<float>(ProgressStep), 0.8f); }
	TestEqual(TEXT("Arrives while paused"), Blend, 1.f);
	for (int32 Index = 0; Index < 180; ++Index) { Blend = ADrillMachine::NextCameraBlend(Blend, ERunState::Menu, static_cast<float>(ProgressStep), 0.8f); }
	TestEqual(TEXT("Returns in the menu"), Blend, 0.f);
	return true;
}

#endif
