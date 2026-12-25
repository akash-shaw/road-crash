#include "Misc/AutomationTest.h"

#if WITH_DEV_AUTOMATION_TESTS

#include "Feedback/RunSoundscape.h"
#include "Game/RoadCrashGameMode.h"
#include "Game/RoadCrashSettings.h"
#include "Kismet/GameplayStatics.h"
#include "Player/DrillMachine.h"
#include "Player/MachineDefinition.h"
#include "Progress/Campaign.h"
#include "Progress/Edition.h"
#include "Progress/PlayerProgress.h"
#include "Progress/SaveStore.h"
#include "Progress/Tips.h"
#include "Road/Journey.h"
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
	TestEqual(TEXT("The price of everything, as approved"), Prices, 85);
	TestEqual(TEXT("The first machine is free"), ShippedGame().GetMachines()[0]->Price, 0);
	return true;
}

// Editions

PROGRESS_TEST(FStandardEditionTest, "Edition.StandardHasToBeEarned")
bool FStandardEditionTest::RunTest(const FString&)
{
	const Edition::FScope Standard(false);
	const UCampaign& Campaign = *ShippedGame().GetCampaign();
	FPlayerProgress New;
	int32 Levels = 0;
	for (const FCampaignEnvironment& Environment : Campaign.Environments)
	{
		for (const ULevelDefinition* Level : Environment.Levels) { Levels += New.IsLevelOpen(Campaign, Level->Id); }
	}
	int32 Machines = 0;
	int32 Skins = 0;
	for (const UMachineDefinition* Machine : ShippedGame().GetMachines())
	{
		Machines += New.OwnsMachine(*Machine);
		for (int32 Skin = 0; Skin < Machine->Skins.Num(); ++Skin) { Skins += New.OwnsSkin(*Machine, Skin); }
	}
	TestEqual(TEXT("One level at first"), Levels, 1);
	TestEqual(TEXT("One environment, and so no journey"), New.OpenEnvironments(Campaign).Num(), 1);
	TestTrue(TEXT("One machine in its first paint"), Machines == 1 && Skins == 1);

	// A player from before the prices rose keeps what was bought, and every crown that was left.
	const UMachineDefinition& Mammoth = *ShippedGame().GetMachines()[2];
	FPlayerProgress Old;
	Old.Rewards.Add(TEXT("Level.Test"), 12);
	Old.Purchases.Add(TEXT("Machine.Mammoth"), 8);
	TestFalse(TEXT("Nothing is wrong with that saved game"), Old.Clean());
	TestTrue(TEXT("Bought stays bought"), Old.OwnsMachine(Mammoth) && Old.GetCrowns() == 4 && Old.PriceOf(Mammoth, 0) == 0 && !Old.Buy(Mammoth, 0) && Old.GetCrowns() == 4);
	return true;
}

PROGRESS_TEST(FUnlockedEditionTest, "Edition.UnlockedOpensEverythingAndEarnsNothing")
bool FUnlockedEditionTest::RunTest(const FString&)
{
	const Edition::FScope Unlocked(true);
	const UCampaign& Campaign = *ShippedGame().GetCampaign();
	const FTestSlot Slot;
	ESaveState State = ESaveState::Good;
	TestNull(TEXT("No file"), SaveStore::Load(Slot.Name, State));
	URoadCrashSave* Save = NewObject<URoadCrashSave>();
	Save->Upgrade(Campaign.FirstLevel()->Id);
	// Twice: with a new saved game, and after it was written, damaged and lost.
	for (int32 Round = 0; Round < 2; ++Round)
	{
		FPlayerProgress& Progress = Save->Progress;
		int32 Levels = 0;
		for (const FCampaignEnvironment& Environment : Campaign.Environments)
		{
			for (const ULevelDefinition* Level : Environment.Levels) { Levels += Progress.IsLevelOpen(Campaign, Level->Id) && !Progress.GetLevel(Level->Id).IsFinished() && Progress.GetLevel(Level->Id).BestScore == 0; }
		}
		TestEqual(TEXT("Every level is open and none is finished"), Levels, 35);
		TestEqual(TEXT("Every environment, and so the journey"), Progress.OpenEnvironments(Campaign).Num(), 7);
		TestFalse(TEXT("A level that does not exist stays closed"), Progress.IsLevelOpen(Campaign, TEXT("Nowhere")));
		int32 Machines = 0;
		int32 Skins = 0;
		for (const UMachineDefinition* Machine : ShippedGame().GetMachines())
		{
			Machines += Progress.OwnsMachine(*Machine);
			for (int32 Skin = 0; Skin < Machine->Skins.Num(); ++Skin)
			{
				FPlayerProgress Copy = Progress;
				Skins += Progress.OwnsSkin(*Machine, Skin) && Progress.PriceOf(*Machine, Skin) == 0 && !Progress.CanBuy(*Machine, Skin) && Copy.Choose(*Machine, Skin) && Copy.ChosenSkin(*Machine) == Skin;
			}
		}
		TestTrue(TEXT("Every machine and skin can be chosen and none can be bought"), Machines == 5 && Skins == 15);
		TestTrue(TEXT("Nothing is given away"), Progress.GetCrowns() == 0 && Progress.AllStars() == 0 && Progress.Rewards.IsEmpty() && Progress.Purchases.IsEmpty());

		SaveStore::Store(*Save, Slot.Name);
		SaveStore::Flush();
		FTestSlot::Damage(Slot.Name, true);
		FTestSlot::Damage(SaveStore::CopySlot(Slot.Name), true);
		TestNull(TEXT("Lost"), SaveStore::Load(Slot.Name, State));
		Save = NewObject<URoadCrashSave>();
		Save->Upgrade(Campaign.FirstLevel()->Id);
	}
	const ULevelDefinition& Last = *Campaign.Environments.Last().Levels.Last();
	FRunSummary Run = Finished(90, 1.f, 0);
	TestTrue(TEXT("Rewards are earned by playing, as ever"), Save->Progress.Record(Campaign, &Last, Run).Crowns() > 0 && Save->Progress.GetLevel(Last.Id).Stars() == 3);
	TestEqual(TEXT("And paid once"), Save->Progress.Record(Campaign, &Last, Run).Crowns(), 0);
	return true;
}

PROGRESS_TEST(FEditionRulesTest, "Edition.SameRulesInBoth")
bool FEditionRulesTest::RunTest(const FString&)
{
	auto Play = [](bool bUnlocked)
	{
		const Edition::FScope Scope(bUnlocked);
		FString Text;
		for (const UMachineDefinition* Machine : ShippedGame().GetMachines())
		{
			const URunBalance* Rules = Machine->MakeBalance(ShippedGame().GetBaseBalance(), GetTransientPackage());
			FRunSimulation Run;
			Run.Reset(*Rules, ERunMode::Endless, 8);
			Run.Start();
			Run.Give(ETrackItem::Toolbox);
			for (int32 Index = 0; Index < 3600; ++Index) { Run.Advance(ProgressStep); }
			Text += FString::Printf(TEXT("%.2f %.2f %.1f %.2f %d %d;"), Run.GetDistance(), Run.GetSpeed(), Run.GetHealth(), Run.GetWater(), Run.GetScore(), static_cast<int32>(Run.GetState()));
		}
		return Text;
	};
	const FString Standard = Play(false);
	TestEqual(TEXT("The same runs"), Play(true), Standard);
	TestTrue(TEXT("The machines do break down"), Standard.Contains(TEXT(" 0.0 ")));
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

PROGRESS_TEST(FLevelSpeedTest, "Speed.EveryLevelGetsFaster")
bool FLevelSpeedTest::RunTest(const FString&)
{
	const UCampaign* Campaign = ShippedGame().GetCampaign();
	float LastLevelEnd = 0.f;
	for (const FCampaignEnvironment& Environment : Campaign->Environments)
	{
		float Slower = 0.f;
		for (const ULevelDefinition* Level : Environment.Levels)
		{
			for (const UMachineDefinition* Machine : ShippedGame().GetMachines())
			{
				URunBalance& Rules = *Machine->MakeBalance(ShippedGame().GetBaseBalance(), GetTransientPackage());
				Level->ApplyTo(Rules);
				const FString Name = Level->Id.ToString() + TEXT(" with ") + Machine->Id.ToString();
				const double Length = Rules.LevelLength();
				auto Speed = [&Rules, Length](double Part) { return Rules.SpeedAt(ERunMode::Level, Part * Length); };
				const float First = Speed(0.0);
				const float Last = Speed(1.0);
				bool bSmooth = true;
				for (double Part = 0.01; Part <= 1.0; Part += 0.01) { bSmooth &= Speed(Part) > Speed(Part - 0.01) && Speed(Part) - Speed(Part - 0.01) < 0.02f * (Last - First); }
				TestTrue(Name + TEXT(" gets faster all the way, without a jump"), bSmooth);
				TestTrue(Name + TEXT(" keeps the limits"), First >= Rules.StartSpeed && Last <= Rules.MaxSpeed);
				TestTrue(Name + TEXT(" is clearly faster at the end"), Last > 1.35f * First);
				// The first version went evenly from 12.5 to 23 m/s with the difficulty.
				TestTrue(Name + TEXT(" gains more than it used to"), Last - First > 1.25f * 1050.f * (Level->EndDifficulty - Level->StartDifficulty));
				TestTrue(Name + TEXT(" has no sudden rush before the finish"), Speed(1.0) - Speed(0.9) < 0.1f * (Last - First));
				TestTrue(Name + TEXT(" starts faster than the level before"), First > Slower || Machine != ShippedGame().GetMachines()[0]);
				if (Machine == ShippedGame().GetMachines()[0])
				{
					Slower = First;
					LastLevelEnd = Last;
					AddInfo(FString::Printf(TEXT("%s: %.1f to %.1f m/s"), *Level->Id.ToString(), First / 100.f, Last / 100.f));
				}

				// Somebody who sees a row only after the one before, and needs most of the promised time, is never hit.
				FRunSimulation Run;
				Run.Reset(Rules, ERunMode::Level, Level->Seed);
				Run.Start();
				double RowStart = -1.0;
				double Waited = 0.0;
				while (Run.GetState() == ERunState::Running)
				{
					const FTrackRow* Row = Run.GetTrack().GetRows().FindByPredicate([&](const FTrackRow& Each) { return Each.End + Rules.MachineHalfLength > Run.GetDistance(); });
					Waited = Row && Row->Start == RowStart ? Waited + ProgressStep : 0.0;
					RowStart = Row ? Row->Start : RowStart;
					if (Waited >= 0.9 * Rules.ReactionTime) { Run.SteerSafely(); }
					Run.Advance(ProgressStep);
				}
				TestTrue(Name + TEXT(" is fair to a late player"), Run.GetState() == ERunState::Completed && Run.GetSummary().Hits == 0);
				TestEqual(Name + TEXT(" ends at full speed"), static_cast<float>(Run.GetSpeed()), Last, 2.f);
			}
		}
	}
	TestEqual(TEXT("The last level reaches the highest speed of the game"), LastLevelEnd, ShippedGame().GetBaseBalance().MaxSpeed);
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

PROGRESS_TEST(FBeginnerTest, "Levels.BeginnersHaveAChance")
bool FBeginnerTest::RunTest(const FString&)
{
	// One whole campaign depends too much on luck. This is the chance of a single run, from many.
	constexpr int32 Tries = 40;
	const FPlayerKind Beginner{TEXT("Beginner"), 0.9, 0.12f, 0};
	const UMachineDefinition& Badger = *ShippedGame().GetMachines()[0];
	int32 AllFinished = 0;
	int32 Fewest = Tries;
	FString Hardest;
	FString Chances;
	for (const FCampaignEnvironment& Environment : ShippedGame().GetCampaign()->Environments)
	{
		for (const ULevelDefinition* Level : Environment.Levels)
		{
			URunBalance* Rules = Badger.MakeBalance(ShippedGame().GetBaseBalance(), GetTransientPackage());
			Level->ApplyTo(*Rules);
			FRandomStream Luck(5);
			int32 Finished = 0;
			for (int32 Index = 0; Index < Tries; ++Index) { Finished += PlayAs(Beginner, *Level, *Rules, Badger.Id, Luck).bCompleted; }
			AllFinished += Finished;
			Chances += FString::Printf(TEXT(" %d"), 100 * Finished / Tries);
			if (Finished < Fewest)
			{
				Fewest = Finished;
				Hardest = Level->Id.ToString();
			}
		}
	}
	AddInfo(FString::Printf(TEXT("A beginner finishes %d%% of the runs, at least %d%% (%s). Each level:%s"), 100 * AllFinished / (35 * Tries), 100 * Fewest / Tries, *Hardest, *Chances));
	TestTrue(TEXT("Every level can be finished after a few tries"), 100 * Fewest / Tries >= 15);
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
	Balance->BumperTime = Balance->ToolboxTime = 1000.f;   // what they do, not how long; that is the next test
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

PROGRESS_TEST(FProtectionTimeTest, "PowerUps.ProtectionRunsOut")
bool FProtectionTimeTest::RunTest(const FString&)
{
	URunBalance* Balance = DuplicateObject(&ShippedGame().GetBaseBalance(), GetTransientPackage());
	Balance->SecondsBetweenPowerUps = Balance->SecondsBetweenToolboxes = 0.f;
	for (const ETrackItem Kind : {ETrackItem::WaterJet, ETrackItem::Bumper, ETrackItem::Magnet, ETrackItem::Toolbox})
	{
		TestTrue(TEXT("Every one has a time that is worth having and not for ever"), Balance->PowerUpTime(Kind) >= 5.f && Balance->PowerUpTime(Kind) <= 30.f);
		double Lasted[3] = {};
		int32 Count = 0;
		for (const double Step : {1.0 / 30.0, 1.0 / 60.0, 1.0 / 120.0})
		{
			FRunSimulation Run;
			Run.Reset(*Balance, ERunMode::Endless, 4);
			Run.Start();
			Run.Give(Kind);
			int32 Ended = 0;
			while (Run.GetPowerUp(Kind) > 0.0 && Lasted[Count] < 60.0)
			{
				Run.SteerSafely();
				Run.Advance(Step);
				Lasted[Count] += Step;
				// Half way: a long stop costs nothing, and a second one starts the time again without adding up.
				if (Count == 1 && FMath::IsNearlyEqual(Lasted[1], 3.0, 0.5 * Step))
				{
					const double Left = Run.GetPowerUp(Kind);
					Run.Pause();
					for (int32 Index = 0; Index < 600; ++Index) { Run.Advance(Step); }
					TestEqual(TEXT("A pause stops its time"), Run.GetPowerUp(Kind), Left);
					Run.Resume();
					Run.Give(Kind);
					Run.Give(Kind);
					TestEqual(TEXT("A second one does not add up"), Run.GetPowerUp(Kind), static_cast<double>(Balance->PowerUpTime(Kind)), 0.001);
				}
			}
			for (const FRunEvent& Event : Run.GetEvents()) { Ended += Event.Type == ERunEvent::PowerUpEnded && Event.Item == Kind; }
			TestEqual(TEXT("Its end is announced once"), Ended, 1);
			++Count;
		}
		TestTrue(TEXT("As long as promised at every frame rate"), FMath::Abs(Lasted[0] - Balance->PowerUpTime(Kind)) < 0.05 && FMath::Abs(Lasted[2] - Balance->PowerUpTime(Kind)) < 0.05
			&& FMath::Abs(Lasted[1] - 3.0 - Balance->PowerUpTime(Kind)) < 0.05);
	}

	auto WaitFor = [](FRunSimulation& Run, double Seconds) { for (double Time = 0.0; Time < Seconds; Time += ProgressStep) { Run.SteerSafely(); Run.Advance(ProgressStep); } };
	auto Crash = [](FRunSimulation& Run, ERunEvent Until)
	{
		Run.GetEvents().Reset();
		for (int32 Index = 0; Index < 30000 && Run.GetState() == ERunState::Running; ++Index)
		{
			Run.Advance(ProgressStep);
			if (Run.GetEvents().ContainsByPredicate([Until](const FRunEvent& Event) { return Event.Type == Until; })) { return true; }
		}
		return false;
	};
	FRunSimulation Run;
	Run.Reset(*Balance, ERunMode::Endless, 3);
	Run.Start();
	Run.Give(ETrackItem::Bumper);
	WaitFor(Run, Balance->BumperTime + 0.1);
	TestTrue(TEXT("After its time the bumper stops nothing"), Crash(Run, ERunEvent::ObstacleHit) && Run.GetHealth() < Balance->MaxHealth);

	Run.Reset(*Balance, ERunMode::Endless, 3);
	Run.Start();
	Run.Give(ETrackItem::Toolbox);
	WaitFor(Run, Balance->ToolboxTime + 0.1);
	TestFalse(TEXT("After its time the toolbox repairs nothing"), Crash(Run, ERunEvent::Repaired));
	TestTrue(TEXT("The breakdown is final"), Run.GetState() == ERunState::Failed && !Run.WasRepaired());

	// Another one may be found until the one repair of the run is used up. Then there are none, also not on the road.
	Balance->SecondsBetweenToolboxes = ShippedGame().GetBaseBalance().SecondsBetweenToolboxes;
	Run.Reset(*Balance, ERunMode::Endless, 3);
	Run.Start();
	Run.SetInvulnerable(true);
	int32 Found = 0;
	for (int32 Index = 0; Index < 60 * 240; ++Index)
	{
		Run.SteerSafely();
		Run.Advance(ProgressStep);
		for (const FRunEvent& Event : Run.GetEvents()) { Found += Event.Type == ERunEvent::ToolboxCollected; }
		Run.GetEvents().Reset();
	}
	TestTrue(TEXT("Toolboxes keep coming while none was needed"), Found >= 3);
	Run.SetInvulnerable(false);
	Run.Give(ETrackItem::Toolbox);
	Balance->ToolboxTime = 1000.f;
	Run.Give(ETrackItem::Toolbox);
	TestTrue(TEXT("It repairs"), Crash(Run, ERunEvent::Repaired));
	Run.SetInvulnerable(true);
	bool bAny = false;
	for (int32 Index = 0; Index < 60 * 200; ++Index)
	{
		Run.SteerSafely();
		Run.Advance(ProgressStep);
		bAny |= Run.HasToolbox() || Run.GetTrack().GetItems().ContainsByPredicate([](const FTrackItem& Item) { return Item.Type == ETrackItem::Toolbox; });
	}
	Run.Give(ETrackItem::Toolbox);
	TestFalse(TEXT("No second repair in a run"), bAny || Run.HasToolbox());
	return true;
}

PROGRESS_TEST(FTunnelTimeTest, "PowerUps.TimeGoesOnThroughATunnel")
bool FTunnelTimeTest::RunTest(const FString&)
{
	URunBalance* Balance = DuplicateObject(&ShippedGame().GetBaseBalance(), GetTransientPackage());
	Balance->SecondsBetweenPowerUps = Balance->SecondsBetweenToolboxes = 0.f;
	const FJourney Journey;
	Balance->StageMetres = static_cast<float>(Journey.StageLength / RoadCrash::CmPerMetre);
	FRunSimulation Run;
	Run.Reset(*Balance, ERunMode::Endless, 6);
	Run.Start();
	Run.SkipTo(Journey.StageLength - 4000.0);
	Run.SetInvulnerable(true);
	const ETrackItem Kinds[] = {ETrackItem::WaterJet, ETrackItem::Bumper, ETrackItem::Magnet, ETrackItem::Toolbox};
	for (const ETrackItem Kind : Kinds) { Run.Give(Kind); }
	double Time = 0.0;
	for (; Run.GetDistance() < Journey.StageLength + 4000.0; Time += ProgressStep) { Run.SteerSafely(); Run.Advance(ProgressStep); }
	for (const ETrackItem Kind : Kinds) { TestEqual(TEXT("Neither lost nor started again"), Run.GetPowerUp(Kind), Balance->PowerUpTime(Kind) - Time, 0.05); }

	Balance->LevelLengthMetres = 300.f;
	Run.Reset(*Balance, ERunMode::Level, 6);
	Run.Start();
	for (const ETrackItem Kind : Kinds) { TestEqual(TEXT("Nothing is left after a restart"), Run.GetPowerUp(Kind), 0.0); }
	Run.SkipTo(29000.0);
	for (const ETrackItem Kind : Kinds) { Run.Give(Kind); }
	for (int32 Index = 0; Index < 120; ++Index) { Run.Advance(ProgressStep); }
	TestTrue(TEXT("Finished"), Run.GetState() == ERunState::Completed);
	for (const ETrackItem Kind : Kinds) { TestEqual(TEXT("Nothing is left after the finish"), Run.GetPowerUp(Kind), 0.0); }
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
