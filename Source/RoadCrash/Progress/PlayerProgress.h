#pragma once

#include "Run/RunTypes.h"
#include "PlayerProgress.generated.h"

class UCampaign;
class ULevelDefinition;
class UMachineDefinition;

/** The best the player has done in one level. */
USTRUCT()
struct ROADCRASH_API FLevelRecord
{
	GENERATED_BODY()

	/** ELevelGoal bits. Each goal counts from the run that reached it, so they need not all come from one run. */
	UPROPERTY()
	uint8 Goals = 0;

	UPROPERTY()
	int32 BestScore = 0;

	bool IsFinished() const { return (Goals & 1) != 0; }
	int32 Stars() const { return FMath::CountBits(static_cast<uint32>(Goals & 7)); }
};

/** One line on the result screen. */
struct FRewardLine
{
	FText Text;
	int32 Crowns = 0;
};

/** What a finished run has changed. */
struct FRunRewards
{
	uint8 NewGoals = 0;
	bool bNewBest = false;
	TArray<FRewardLine> Lines;
	/** Set if this run opened it. */
	FName OpenedLevel;

	int32 Crowns() const
	{
		int32 Sum = 0;
		for (const FRewardLine& Line : Lines) { Sum += Line.Crowns; }
		return Sum;
	}
};

/**
 * Everything the player has earned, and the rules for earning and spending it. Knows nothing about screens or files.
 *
 * Crowns are not a counter. Each reward and each purchase is an entry with its own name, and the balance is their sum. So
 * a reward can never be paid twice and a purchase never charged twice, whatever is called again or loaded again.
 */
USTRUCT()
struct ROADCRASH_API FPlayerProgress
{
	GENERATED_BODY()

	UPROPERTY()
	TMap<FName, FLevelRecord> Levels;

	/** Name of the reward, and the crowns that were paid for it. */
	UPROPERTY()
	TMap<FName, int32> Rewards;

	/** Name of the machine or skin, and the crowns that it cost. */
	UPROPERTY()
	TMap<FName, int32> Purchases;

	UPROPERTY()
	FName Machine;

	/** The chosen skin of each machine. */
	UPROPERTY()
	TMap<FName, FName> Skins;

	UPROPERTY()
	int32 BestEndlessMetres = 0;

	int32 GetCrowns() const;
	FLevelRecord GetLevel(FName Id) const { return Levels.FindRef(Id); }
	/** Stars in one environment. */
	int32 StarsIn(const UCampaign& Campaign, int32 Environment) const;
	int32 AllStars() const;

	bool IsLevelOpen(const UCampaign& Campaign, FName Id) const;
	/** An environment that exists and that the player may enter. */
	bool IsEnvironmentOpen(const UCampaign& Campaign, int32 Environment) const;
	/** Their indices, in the order of the campaign. */
	TArray<int32> OpenEnvironments(const UCampaign& Campaign) const;
	bool IsMissionDone(FName Id) const { return Rewards.Contains(MissionKey(Id)); }

	/** Records a run that has ended. Calling it again with the same run changes nothing. Level is null in endless mode. */
	FRunRewards Record(const UCampaign& Campaign, const ULevelDefinition* Level, const FRunSummary& Run);

	bool OwnsMachine(const UMachineDefinition& Definition) const;
	/** The first skin comes with the machine. */
	bool OwnsSkin(const UMachineDefinition& Definition, int32 Skin) const;
	/** 0 when it is owned. A skin needs its machine first. */
	int32 PriceOf(const UMachineDefinition& Definition, int32 Skin) const;
	bool CanBuy(const UMachineDefinition& Definition, int32 Skin) const;
	/** Skin 0 buys the machine. Returns false and changes nothing if it is owned already or too expensive. */
	bool Buy(const UMachineDefinition& Definition, int32 Skin);
	/** Returns false if it is not owned. */
	bool Choose(const UMachineDefinition& Definition, int32 Skin);
	/** The skin to wear: the chosen one, or the first if that is gone or not owned. */
	int32 ChosenSkin(const UMachineDefinition& Definition) const;

	/** Removes values that no real game can have written. Returns whether there were any. */
	bool Clean();

private:
	bool Pay(FName Name, int32 Crowns, const FText& Text, FRunRewards& Out);
	static FName MissionKey(FName Id);
	static FName MachineKey(const UMachineDefinition& Definition);
	static FName SkinKey(const UMachineDefinition& Definition, int32 Skin);
};
