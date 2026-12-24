#pragma once

#include "GameFramework/GameModeBase.h"
#include "Run/RunSimulation.h"
#include "RoadCrashGameMode.generated.h"

class UMachineDefinition;
class URunBalance;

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

	/** Begins a new run at once, whatever was happening before. */
	void StartRun(ERunMode Mode);
	void RestartRun();
	void PauseRun();
	void ResumeRun();
	void ReturnToMenu();
	void ChangeLane(int32 Direction);

	const FRunSimulation& GetRun() const { return Run; }
	/** The rules for the chosen machine. */
	const URunBalance& GetBalance() const;

	const TArray<TObjectPtr<UMachineDefinition>>& GetMachines() const { return Machines; }
	/** The chosen machine, or null if the game mode has none. */
	const UMachineDefinition* GetMachine() const { return Machines.IsValidIndex(Machine) ? Machines[Machine].Get() : nullptr; }
	int32 GetSkin() const { return Skin; }
	/** Ends the current run and returns to the menu with this machine. */
	void ChooseMachine(int32 Index, int32 NewSkin);
	/** Changes with every new run and every return to the menu. */
	int32 GetRunNumber() const { return RunNumber; }
	/** Whether the run that just ended set a new best score. */
	bool WasNewBest() const { return bNewBest; }

	FOnRunEvent OnRunEvent;
	/** Also sent when a new run starts straight after another. */
	FOnRunStateChanged OnRunStateChanged;

protected:
	UPROPERTY(EditDefaultsOnly, Category = "Road Crash")
	TObjectPtr<URunBalance> Balance;

	/** The first one is the machine the game starts with. */
	UPROPERTY(EditDefaultsOnly, Category = "Road Crash")
	TArray<TObjectPtr<UMachineDefinition>> Machines;

private:
	void SetUpRun(ERunMode Mode);
	void SendEvents();
	void SendState();
	void OnAppHidden();
	void ApplyTestOptions();

	/** The balance with the statistics of the chosen machine. */
	UPROPERTY(Transient)
	TObjectPtr<URunBalance> MachineBalance;

	FRunSimulation Run;
	int32 Machine = 0;
	int32 Skin = 0;
	ERunState SentState = ERunState::Menu;
	int32 RunNumber = 0;
	bool bNewBest = false;
	FDelegateHandle BackgroundHandle;
	FDelegateHandle DeactivateHandle;
	double NextReport = 0.0;
};
