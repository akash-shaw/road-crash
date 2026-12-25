#pragma once

#include "GameFramework/GameModeBase.h"
#include "Progress/PlayerProgress.h"
#include "Road/Journey.h"
#include "Run/RunBalance.h"
#include "Run/RunSimulation.h"
#include "RoadCrashGameMode.generated.h"

class UCampaign;
class UEnvironmentDefinition;
class ULevelDefinition;
class UMachineDefinition;
class URoadCrashSettings;
class UWeatherDefinition;
struct FStreamableHandle;

DECLARE_MULTICAST_DELEGATE_OneParam(FOnRunEvent, const FRunEvent&);
DECLARE_MULTICAST_DELEGATE_OneParam(FOnRunStateChanged, ERunState);

/**
 * Owns the current run and moves it forward each frame. Everything else reads the run from here, listens to the two
 * delegates, or asks for a change through the functions below.
 */
UCLASS(Blueprintable)
class ROADCRASH_API ARoadCrashGameMode : public AGameModeBase
{
	GENERATED_BODY()

public:
	ARoadCrashGameMode();

	virtual void InitGame(const FString& MapName, const FString& Options, FString& ErrorMessage) override;
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
	virtual void Tick(float DeltaSeconds) override;

	/** Begins a new run at once, whatever was happening before. A level is the one chosen last, or the first. */
	void StartRun(ERunMode Mode);
	/** Returns false if the level does not exist or is still locked. */
	bool StartLevel(FName Id);
	/** The same without asking whether it is open. For tests. */
	bool StartAnyLevel(FName Id);
	/** Endless mode in one environment of the campaign, or through all that are open (Journey). Returns false if it is still locked. */
	bool StartEndless(int32 Where);
	/** The same without asking. A journey goes through every environment that exists. For tests. */
	void StartAnyEndless(int32 Where);
	void RestartRun();
	void PauseRun();
	void ResumeRun();
	void ReturnToMenu();
	void ChangeLane(int32 Direction);

	const FRunSimulation& GetRun() const { return Run; }
	/** What this run has achieved so far. */
	FRunSummary GetSummary() const;
	const UCampaign* GetCampaign() const { return Campaign; }
	/** The level of the current run, or null in endless mode. */
	const ULevelDefinition* GetLevel() const;
	/** What the last run brought. Filled in when it ends. */
	const FRunRewards& GetRewards() const { return Rewards; }
	URoadCrashSettings* GetSettings() const;

	/** The player looks at something else. Pauses, and makes sure that nothing is lost if the app never comes back. */
	void OnAppHidden();

	/** Loads an environment of the campaign in the background, because it will probably be played next. */
	void Preload(int32 Index);

	// How the current run looks
	/** The environment around the machine. It changes during a journey. */
	const UEnvironmentDefinition* GetEnvironment() const { return Environment; }
	/** On a journey, the one that comes next, once it is loaded. */
	const UEnvironmentDefinition* GetNextEnvironment() const { return NextEnvironment; }
	const FJourney& GetJourney() const { return Journey; }
	/** Environment of the campaign for endless mode, or Journey. */
	int32 GetEndlessPlace() const { return EndlessPlace; }
	static constexpr int32 JourneyPlace = INDEX_NONE;
	const UWeatherDefinition* GetWeather() const;
	/** Something large is not used any more, such as an environment, so its memory should come back even during a run. */
	void CleanSoon() { bCleanSoon = true; }
	/** What to do about unused objects in this frame of a run. */
	enum class ECleaning : uint8 { Wait, Start, GoOn };
	static constexpr float LongestWithoutCleaning = 600.f;
	static ECleaning CleaningStep(bool bWanted, float Since, bool bStillGivingBack);
	/** The number of the level, or another for every endless run and stage. The sky is arranged after it. 0 in the menu. */
	int32 GetSkyNumber() const;
	const TArray<FName>& GetRoadside() const;
	/** The rules for the chosen machine. */
	const URunBalance& GetBalance() const;

	/** The rules before any machine or level has changed them. */
	const URunBalance& GetBaseBalance() const { return Balance ? *Balance : *GetDefault<URunBalance>(); }

	const TArray<TObjectPtr<UMachineDefinition>>& GetMachines() const { return Machines; }
	/** The chosen machine, or null if the game mode has none. */
	const UMachineDefinition* GetMachine() const { return Machines.IsValidIndex(Machine) ? Machines[Machine].Get() : nullptr; }
	int32 GetSkin() const { return Skin; }
	/** Ends the current run and returns to the menu with this machine. Does not ask whether the player owns it. */
	void ChooseMachine(int32 Index, int32 NewSkin);
	/** The garage is open. The road and the weather make room for the workshop around the machine. */
	void SetShowcase(bool bOn) { bShowcase = bOn; }
	bool IsShowcase() const { return bShowcase && Run.GetState() == ERunState::Menu; }
	/** Changes with every new run and every return to the menu. */
	int32 GetRunNumber() const { return RunNumber; }

	FOnRunEvent OnRunEvent;
	/** Also sent when a new run starts straight after another. */
	FOnRunStateChanged OnRunStateChanged;
	/** The soundscape hears the thunder, and the sky shows its lightning. */
	FSimpleMulticastDelegate OnLightning;

protected:
	UPROPERTY(EditDefaultsOnly, Category = "Road Crash")
	TObjectPtr<URunBalance> Balance;

	UPROPERTY(EditDefaultsOnly, Category = "Road Crash")
	TObjectPtr<UCampaign> Campaign;

	/** The first one is the machine the game starts with. */
	UPROPERTY(EditDefaultsOnly, Category = "Road Crash")
	TArray<TObjectPtr<UMachineDefinition>> Machines;

private:
	/** Seconds of running since unused objects were last cleared away. */
	float SinceCleaning = 0.f;
	bool bCleanSoon = false;

	void SetUpRun(ERunMode Mode);
	void SendEvents();
	void SendState();
	/** Gives what the current run has earned. Called once for each run that ends. */
	void SubmitRun();
	/** An endless run has no finish, so leaving it from the pause screen still counts. */
	void LeaveRun();
	void ApplyTestOptions();

	void MakeRunBalance(ERunMode Mode);
	void LoadEnvironment(ERunMode Mode);
	/** Loads the next environment of a journey in time, and changes to it inside the tunnel. */
	void Travel();

	/** The balance with the statistics of the chosen machine, and in a level with those of the level. */
	UPROPERTY(Transient)
	TObjectPtr<URunBalance> RunBalance;

	/** The level that is played, or that was played last. */
	UPROPERTY(Transient)
	TObjectPtr<const ULevelDefinition> Level;

	UPROPERTY(Transient)
	TObjectPtr<const UEnvironmentDefinition> Environment;

	UPROPERTY(Transient)
	TObjectPtr<const UEnvironmentDefinition> NextEnvironment;

	TSharedPtr<FStreamableHandle> Loading;
	/** Keeps what Preload has loaded until a run starts. */
	TSharedPtr<FStreamableHandle> Preloaded;
	FJourney Journey;
	/** The stops of the next journey. */
	TArray<int32> JourneyStops;
	int32 EndlessPlace = 0;

	/** What RunBalance was made for. */
	const void* BalanceMadeFor[2] = {};
	bool bBalanceForJourney = false;
	FRunRewards Rewards;
	int32 EndlessRuns = 0;

	FRunSimulation Run;
	int32 Machine = 0;
	int32 Skin = 0;
	bool bShowcase = false;
	ERunState SentState = ERunState::Menu;
	int32 RunNumber = 0;
	FDelegateHandle BackgroundHandle;
	FDelegateHandle DeactivateHandle;
	double NextReport = 0.0;
};
