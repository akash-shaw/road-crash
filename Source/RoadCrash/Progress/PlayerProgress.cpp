#include "Progress/PlayerProgress.h"

#include "Player/MachineDefinition.h"
#include "Progress/Campaign.h"
#include "Progress/Edition.h"

#include UE_INLINE_GENERATED_CPP_BY_NAME(PlayerProgress)

#define LOCTEXT_NAMESPACE "PlayerProgress"

FName FPlayerProgress::MissionKey(FName Id) { return FName(TEXT("Mission.") + Id.ToString()); }
FName FPlayerProgress::MachineKey(const UMachineDefinition& Definition) { return FName(TEXT("Machine.") + Definition.Id.ToString()); }
FName FPlayerProgress::SkinKey(const UMachineDefinition& Definition, int32 Skin)
{
	return FName(TEXT("Skin.") + Definition.Id.ToString() + TEXT(".") + Definition.Skins[Skin].Id.ToString());
}

int32 FPlayerProgress::GetCrowns() const
{
	int64 Sum = 0;
	for (const TPair<FName, int32>& Reward : Rewards) { Sum += Reward.Value; }
	for (const TPair<FName, int32>& Purchase : Purchases) { Sum -= Purchase.Value; }
	return static_cast<int32>(FMath::Clamp<int64>(Sum, 0, MAX_int32));
}

int32 FPlayerProgress::StarsIn(const UCampaign& Campaign, int32 Environment) const
{
	int32 Sum = 0;
	if (Campaign.Environments.IsValidIndex(Environment))
	{
		for (const ULevelDefinition* Level : Campaign.Environments[Environment].Levels) { Sum += Level ? GetLevel(Level->Id).Stars() : 0; }
	}
	return Sum;
}

int32 FPlayerProgress::AllStars() const
{
	int32 Sum = 0;
	for (const TPair<FName, FLevelRecord>& Level : Levels) { Sum += Level.Value.Stars(); }
	return Sum;
}

bool FPlayerProgress::IsEnvironmentOpen(const UCampaign& Campaign, int32 Environment) const
{
	if (!Campaign.Environments.IsValidIndex(Environment) || Campaign.Environments[Environment].Levels.IsEmpty())
	{
		return false;
	}
	// Played before means open for good, also if the order of environments changes in an update.
	if (Environment == 0 || Edition::IsUnlocked() || Campaign.Environments[Environment].Levels.ContainsByPredicate([this](const ULevelDefinition* Level) { return Level && GetLevel(Level->Id).IsFinished(); }))
	{
		return true;
	}
	const TArray<TObjectPtr<ULevelDefinition>>& Before = Campaign.Environments[Environment - 1].Levels;
	return !Before.IsEmpty() && Before.Last() && GetLevel(Before.Last()->Id).IsFinished() && StarsIn(Campaign, Environment - 1) >= Campaign.StarsToGoOn;
}

TArray<int32> FPlayerProgress::OpenEnvironments(const UCampaign& Campaign) const
{
	TArray<int32> Open;
	for (int32 Index = 0; Index < Campaign.Environments.Num(); ++Index)
	{
		if (IsEnvironmentOpen(Campaign, Index)) { Open.Add(Index); }
	}
	return Open;
}

bool FPlayerProgress::IsLevelOpen(const UCampaign& Campaign, FName Id) const
{
	const int32 Environment = Campaign.EnvironmentOf(Id);
	if (!IsEnvironmentOpen(Campaign, Environment))
	{
		return false;
	}
	if (Edition::IsUnlocked())
	{
		return true;
	}
	const TArray<TObjectPtr<ULevelDefinition>>& List = Campaign.Environments[Environment].Levels;
	const int32 Index = List.IndexOfByPredicate([Id](const ULevelDefinition* Level) { return Level && Level->Id == Id; });
	// Played before means open for good, also if the order of levels changes in an update.
	return Index == 0 || GetLevel(Id).IsFinished() || (List[Index - 1] && GetLevel(List[Index - 1]->Id).IsFinished());
}

bool FPlayerProgress::Pay(FName Name, int32 Crowns, const FText& Text, FRunRewards& Out)
{
	if (Rewards.Contains(Name))
	{
		return false;
	}
	Rewards.Add(Name, Crowns);
	Out.Lines.Add({Text, Crowns});
	return true;
}

FRunRewards FPlayerProgress::Record(const UCampaign& Campaign, const ULevelDefinition* Level, const FRunSummary& Run)
{
	FRunRewards Out;
	if (!Level)
	{
		BestEndlessMetres = FMath::Max(BestEndlessMetres, Run.Metres);
		for (int32 Step = 1; Step <= Campaign.EndlessCrowns && Step * Campaign.EndlessRecordMetres <= Run.Metres; ++Step)
		{
			Pay(FName(*FString::Printf(TEXT("Endless.%d"), Step)), 1, FText::Format(LOCTEXT("Endless", "{0} m drilled"), Step * Campaign.EndlessRecordMetres), Out);
		}
		return Out;
	}

	const ULevelDefinition* Next = Campaign.LevelAfter(Level->Id);
	const bool bNextWasOpen = Next && IsLevelOpen(Campaign, Next->Id);
	FLevelRecord& Record = Levels.FindOrAdd(Level->Id);
	const uint8 Goals = Campaign.GoalsOf(Run);
	Out.NewGoals = Goals & ~Record.Goals;
	Record.Goals |= Goals;
	Out.bNewBest = Run.Score > Record.BestScore;
	Record.BestScore = FMath::Max(Record.BestScore, Run.Score);

	if (Run.bCompleted)
	{
		Pay(FName(TEXT("Level.") + Level->Id.ToString()), Level->Crowns, LOCTEXT("FirstFinish", "First finish"), Out);
		for (const FMission& Mission : Level->Missions)
		{
			if (Mission.Judge(Run) == EMissionState::Done)
			{
				Pay(MissionKey(Mission.Id), Mission.Crowns, Mission.Describe(), Out);
			}
		}
		const int32 Environment = Campaign.EnvironmentOf(Level->Id);
		if (Campaign.Environments.IsValidIndex(Environment) && StarsIn(Campaign, Environment) >= 3 * Campaign.Environments[Environment].Levels.Num())
		{
			Pay(FName(TEXT("AllStars.") + Campaign.Environments[Environment].Id.ToString()), Campaign.CrownsForAllStars,
				FText::Format(LOCTEXT("AllStars", "Every star of {0}"), Campaign.Environments[Environment].Name), Out);
		}
	}
	if (Next && !bNextWasOpen && IsLevelOpen(Campaign, Next->Id))
	{
		Out.OpenedLevel = Next->Id;
	}
	return Out;
}

bool FPlayerProgress::OwnsMachine(const UMachineDefinition& Definition) const
{
	return Definition.Price <= 0 || Edition::IsUnlocked() || Purchases.Contains(MachineKey(Definition));
}

bool FPlayerProgress::OwnsSkin(const UMachineDefinition& Definition, int32 Skin) const
{
	return Definition.Skins.IsValidIndex(Skin) && OwnsMachine(Definition)
		&& (Skin == 0 || Edition::IsUnlocked() || Definition.Skins[Skin].Price <= 0 || Purchases.Contains(SkinKey(Definition, Skin)));
}

int32 FPlayerProgress::PriceOf(const UMachineDefinition& Definition, int32 Skin) const
{
	if (!Definition.Skins.IsValidIndex(Skin) || OwnsSkin(Definition, Skin))
	{
		return 0;
	}
	return Skin == 0 ? Definition.Price : Definition.Skins[Skin].Price;
}

bool FPlayerProgress::CanBuy(const UMachineDefinition& Definition, int32 Skin) const
{
	return Definition.Skins.IsValidIndex(Skin) && !OwnsSkin(Definition, Skin) && (Skin == 0 || OwnsMachine(Definition)) && GetCrowns() >= PriceOf(Definition, Skin);
}

bool FPlayerProgress::Buy(const UMachineDefinition& Definition, int32 Skin)
{
	if (!CanBuy(Definition, Skin))
	{
		return false;
	}
	Purchases.Add(Skin == 0 ? MachineKey(Definition) : SkinKey(Definition, Skin), PriceOf(Definition, Skin));
	return true;
}

bool FPlayerProgress::Choose(const UMachineDefinition& Definition, int32 Skin)
{
	if (!OwnsSkin(Definition, Skin))
	{
		return false;
	}
	Machine = Definition.Id;
	Skins.Add(Definition.Id, Definition.Skins[Skin].Id);
	return true;
}

int32 FPlayerProgress::ChosenSkin(const UMachineDefinition& Definition) const
{
	const FName Chosen = Skins.FindRef(Definition.Id);
	const int32 Index = Definition.Skins.IndexOfByPredicate([Chosen](const FMachineSkin& Skin) { return Skin.Id == Chosen; });
	return Index != INDEX_NONE && OwnsSkin(Definition, Index) ? Index : 0;
}

bool FPlayerProgress::Clean()
{
	int32 Bad = 0;
	for (TMap<FName, int32>* Entries : {&Rewards, &Purchases})
	{
		for (auto It = Entries->CreateIterator(); It; ++It)
		{
			if (It->Key.IsNone() || It->Value < 0 || It->Value > 1000) { It.RemoveCurrent(); ++Bad; }
		}
	}
	for (auto It = Levels.CreateIterator(); It; ++It)
	{
		FLevelRecord& Record = It->Value;
		// Health and stars without the finish cannot happen.
		const uint8 Goals = (Record.Goals & 1) != 0 ? Record.Goals & 7 : 0;
		Bad += It->Key.IsNone() || Record.Goals != Goals || Record.BestScore < 0;
		Record.Goals = Goals;
		Record.BestScore = FMath::Max(0, Record.BestScore);
		if (It->Key.IsNone()) { It.RemoveCurrent(); }
	}
	Bad += BestEndlessMetres < 0;
	BestEndlessMetres = FMath::Max(0, BestEndlessMetres);
	return Bad > 0;
}

#undef LOCTEXT_NAMESPACE
