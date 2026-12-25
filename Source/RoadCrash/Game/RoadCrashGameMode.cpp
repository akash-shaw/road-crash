#include "Game/RoadCrashGameMode.h"

#include "Async/Async.h"
#include "Engine/AssetManager.h"
#include "Engine/Engine.h"
#include "Engine/StreamableManager.h"
#include "Engine/World.h"
#include "Game/RoadCrashSettings.h"
#include "HAL/IConsoleManager.h"
#include "GenericPlatform/GenericPlatformCrashContext.h"
#include "HAL/PlatformMemory.h"
#include "Misc/CoreDelegates.h"
#include "Player/MachineDefinition.h"
#include "Progress/Campaign.h"
#include "Progress/Edition.h"
#include "Road/EnvironmentDefinition.h"
#include "Road/WeatherDefinition.h"
#include "RoadCrash.h"
#include "Run/RunBalance.h"
#include "UObject/UObjectArray.h"

#include UE_INLINE_GENERATED_CPP_BY_NAME(RoadCrashGameMode)

#if !UE_BUILD_SHIPPING
// Used by Scripts/phone_benchmark.py and for testing by hand. They do not exist in a Shipping build.
static TAutoConsoleVariable<int32> CVarAutoplay(TEXT("RoadCrash.Autoplay"), 0, TEXT("1: the machine follows the safe route by itself."));
static TAutoConsoleVariable<int32> CVarInvulnerable(TEXT("RoadCrash.Invulnerable"), 0, TEXT("1: obstacles break without doing damage."));
static TAutoConsoleVariable<float> CVarWater(TEXT("RoadCrash.Water"), -1.f, TEXT("Holds the water at this value. -1: normal."));
static TAutoConsoleVariable<int32> CVarSeed(TEXT("RoadCrash.Seed"), 0, TEXT("Track seed for the next run. 0: a new one each time."));

static ARoadCrashGameMode* FindGameMode(UWorld* World) { return World ? World->GetAuthGameMode<ARoadCrashGameMode>() : nullptr; }

static FAutoConsoleCommandWithWorldAndArgs StartCommand(TEXT("RoadCrash.Start"), TEXT("Starts a run: RoadCrash.Start Level|Endless|Journey|<level id>|<environment id> [metres]. An environment id starts endless mode there."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		if (ARoadCrashGameMode* GameMode = FindGameMode(World))
		{
			const FName Id(Args.Num() > 0 ? *Args[0] : TEXT("Endless"));
			if (GameMode->GetCampaign() && GameMode->GetCampaign()->FindLevel(Id)) { GameMode->StartAnyLevel(Id); }
			else if (const int32 Place = !GameMode->GetCampaign() ? INDEX_NONE : GameMode->GetCampaign()->Environments.IndexOfByPredicate([Id](const FCampaignEnvironment& Each) { return Each.Id == Id; });
				Place != INDEX_NONE || Id == TEXT("Journey")) { GameMode->StartAnyEndless(Place); }
			else { GameMode->StartRun(Id == TEXT("Level") ? ERunMode::Level : ERunMode::Endless); }
			if (Args.Num() > 1)
			{
				const_cast<FRunSimulation&>(GameMode->GetRun()).SkipTo(FCString::Atod(*Args[1]) * RoadCrash::CmPerMetre);
			}
		}
	}));
static FAutoConsoleCommandWithWorldAndArgs FlowCommand(TEXT("RoadCrash.Do"), TEXT("RoadCrash.Do Pause|Resume|Restart|Menu|Left|Right"),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		ARoadCrashGameMode* GameMode = FindGameMode(World);
		if (!GameMode || Args.IsEmpty()) { return; }
		if (Args[0] == TEXT("Pause")) { GameMode->PauseRun(); }
		else if (Args[0] == TEXT("Resume")) { GameMode->ResumeRun(); }
		else if (Args[0] == TEXT("Restart")) { GameMode->RestartRun(); }
		else if (Args[0] == TEXT("Menu")) { GameMode->ReturnToMenu(); }
		else if (Args[0] == TEXT("Left")) { GameMode->ChangeLane(-1); }
		else if (Args[0] == TEXT("Right")) { GameMode->ChangeLane(1); }
		else if (Args[0] == TEXT("Hide")) { GameMode->OnAppHidden(); }
	}));
static FAutoConsoleCommandWithWorldAndArgs GiveCommand(TEXT("RoadCrash.Give"), TEXT("RoadCrash.Give WaterJet|Bumper|Magnet|Toolbox, or Crowns <number>, or Levels"),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		ARoadCrashGameMode* GameMode = FindGameMode(World);
		if (!GameMode || Args.IsEmpty()) { return; }
		const int64 Item = StaticEnum<ETrackItem>()->GetValueByNameString(Args[0]);
		if (Item != INDEX_NONE) { const_cast<FRunSimulation&>(GameMode->GetRun()).Give(static_cast<ETrackItem>(Item)); }
		else if (Args[0] == TEXT("Crowns"))
		{
			GameMode->GetSettings()->ChangeProgress([&Args](FPlayerProgress& Progress) { Progress.Rewards.Add(TEXT("Test"), Args.Num() > 1 ? FCString::Atoi(*Args[1]) : 50); });
		}
		else if (Args[0] == TEXT("Levels"))
		{
			GameMode->GetSettings()->ChangeProgress([GameMode](FPlayerProgress& Progress)
			{
				for (const FCampaignEnvironment& Environment : GameMode->GetCampaign()->Environments)
				{
					for (const ULevelDefinition* Level : Environment.Levels) { Progress.Levels.FindOrAdd(Level->Id).Goals |= 1; }
				}
			});
		}
	}));
static FAutoConsoleCommandWithWorldAndArgs VolumeCommand(TEXT("RoadCrash.Volume"), TEXT("Like the buttons of the settings: RoadCrash.Volume <sound 0-3> [music 0-3]"),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		ARoadCrashGameMode* GameMode = FindGameMode(World);
		if (!GameMode || Args.IsEmpty()) { return; }
		GameMode->GetSettings()->SetVolumeStep(FCString::Atoi(*Args[0]));
		GameMode->GetSettings()->SetMusicStep(FCString::Atoi(*Args.Last()));
	}));
static FAutoConsoleCommandWithWorldAndArgs MachineCommand(TEXT("RoadCrash.Machine"), TEXT("Chooses a machine and a skin: RoadCrash.Machine 0|1|2 [skin]"),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		ARoadCrashGameMode* GameMode = FindGameMode(World);
		if (GameMode && Args.Num() > 0) { GameMode->ChooseMachine(FCString::Atoi(*Args[0]), Args.Num() > 1 ? FCString::Atoi(*Args[1]) : 0); }
	}));
#endif

ARoadCrashGameMode::ARoadCrashGameMode()
{
	PrimaryActorTick.bCanEverTick = true;
}

const URunBalance& ARoadCrashGameMode::GetBalance() const
{
	return RunBalance ? *RunBalance : Balance ? *Balance : *GetDefault<URunBalance>();
}

void ARoadCrashGameMode::ChooseMachine(int32 Index, int32 NewSkin)
{
	if (!Machines.IsValidIndex(Index) || !Machines[Index])
	{
		return;
	}
	Machine = Index;
	Skin = NewSkin;
	const ERunMode Mode = Run.GetMode();
	SetUpRun(Mode);
	SendState();
}

void ARoadCrashGameMode::InitGame(const FString& MapName, const FString& Options, FString& ErrorMessage)
{
	Super::InitGame(MapName, Options, ErrorMessage);

	UE_LOG(LogRoadCrash, Log, TEXT("%s started on %s"), *GetClass()->GetName(), *MapName);
	FGenericCrashContext::SetGameData(TEXT("Edition"), Edition::Mark());
	// Before any other actor begins play, so that they can all read a valid run.
	if (const URoadCrashSettings* Settings = GetSettings())
	{
		const FPlayerProgress& Progress = Settings->GetProgress();
		const int32 Chosen = Machines.IndexOfByPredicate([&Progress](const UMachineDefinition* Each) { return Each && Each->Id == Progress.Machine && Progress.OwnsMachine(*Each); });
		Machine = FMath::Max(0, Chosen);
		Skin = GetMachine() ? Progress.ChosenSkin(*GetMachine()) : 0;
	}
	Level = Campaign ? Campaign->FirstLevel() : nullptr;
	LoadEnvironment(ERunMode::Level);
	SetUpRun(ERunMode::Level);
}

void ARoadCrashGameMode::BeginPlay()
{
	Super::BeginPlay();
	FCoreUObjectDelegates::GetPostGarbageCollect().AddWeakLambda(this, [this] { SinceCleaning = 0.f; });

	// These can arrive on another thread, and must not reach a game mode that is gone.
	TWeakObjectPtr<ARoadCrashGameMode> WeakThis(this);
	auto Hidden = [WeakThis]
	{
		if (IsInGameThread())
		{
			// At once, because the app may be suspended before a queued task gets its turn.
			if (ARoadCrashGameMode* GameMode = WeakThis.Get()) { GameMode->OnAppHidden(); }
			return;
		}
		AsyncTask(ENamedThreads::GameThread, [WeakThis]
		{
			if (ARoadCrashGameMode* GameMode = WeakThis.Get())
			{
				GameMode->OnAppHidden();
			}
		});
	};
	BackgroundHandle = FCoreDelegates::ApplicationWillEnterBackgroundDelegate.AddLambda(Hidden);
#if PLATFORM_ANDROID
	DeactivateHandle = FCoreDelegates::ApplicationWillDeactivateDelegate.AddLambda(Hidden);
#endif
}

void ARoadCrashGameMode::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	FCoreDelegates::ApplicationWillEnterBackgroundDelegate.Remove(BackgroundHandle);
	FCoreDelegates::ApplicationWillDeactivateDelegate.Remove(DeactivateHandle);
	Super::EndPlay(EndPlayReason);
}

void ARoadCrashGameMode::OnAppHidden()
{
	PauseRun();
	if (URoadCrashSettings* Settings = GetSettings(); Settings && Campaign && Run.GetMode() == ERunMode::Endless && Run.GetState() == ERunState::Paused)
	{
		Settings->KeepSafe(*Campaign, GetSummary(), Journey.IsOn());
	}
	SaveStore::Flush();   // Android may end the app without another word
}

URoadCrashSettings* ARoadCrashGameMode::GetSettings() const
{
	const UGameInstance* Game = GetGameInstance();
	return Game ? Game->GetSubsystem<URoadCrashSettings>() : nullptr;
}

const ULevelDefinition* ARoadCrashGameMode::GetLevel() const
{
	return Run.GetMode() == ERunMode::Level ? Level.Get() : nullptr;
}

FRunSummary ARoadCrashGameMode::GetSummary() const
{
	FRunSummary Summary = Run.GetSummary();
	Summary.Machine = GetMachine() ? GetMachine()->Id : NAME_None;
	return Summary;
}

ARoadCrashGameMode::ECleaning ARoadCrashGameMode::CleaningStep(bool bWanted, float Since, bool bStillGivingBack)
{
	if (bWanted || Since > LongestWithoutCleaning) { return ECleaning::Start; }
	return bStillGivingBack ? ECleaning::GoOn : ECleaning::Wait;
}

int32 ARoadCrashGameMode::GetSkyNumber() const
{
	return Run.GetState() == ERunState::Menu ? 0 : GetLevel() && Campaign ? Campaign->NumberOf(GetLevel()->Id) : EndlessRuns + Journey.Stage;
}

const UWeatherDefinition* ARoadCrashGameMode::GetWeather() const
{
	if (!Campaign || Campaign->EndlessWeathers.IsEmpty())
	{
		return nullptr;
	}
	if (Run.GetState() == ERunState::Menu)
	{
		return Campaign->EndlessWeathers[0];   // always the same, so that machines can be judged in the same light
	}
	const TArray<TObjectPtr<UWeatherDefinition>>& Weathers = Environment && !Environment->EndlessWeathers.IsEmpty() ? Environment->EndlessWeathers : Campaign->EndlessWeathers;
	return GetLevel() ? GetLevel()->Weather.Get() : Weathers[(FMath::Max(0, EndlessRuns - 1) + Journey.Stage) % Weathers.Num()].Get();
}

const TArray<FName>& ARoadCrashGameMode::GetRoadside() const
{
	static const TArray<FName> None;
	return GetLevel() && !GetLevel()->Roadside.IsEmpty() ? GetLevel()->Roadside : Environment ? Environment->EndlessRoadside : None;
}

void ARoadCrashGameMode::Preload(int32 Index)
{
	if (Campaign && Campaign->Environments.IsValidIndex(Index) && !Campaign->Environments[Index].Environment.IsNull())
	{
		Preloaded = UAssetManager::GetStreamableManager().RequestAsyncLoad(Campaign->Environments[Index].Environment.ToSoftObjectPath());
	}
}

void ARoadCrashGameMode::LoadEnvironment(ERunMode Mode)
{
	Journey.Stage = 0;
	Journey.Stops.Reset();
	NextEnvironment = nullptr;
	Loading.Reset();
	int32 Index = INDEX_NONE;
	if (Campaign && Mode == ERunMode::Level && Level)
	{
		Index = Campaign->EnvironmentOf(Level->Id);
	}
	else if (Campaign && Mode == ERunMode::Endless)
	{
		if (EndlessPlace == JourneyPlace) { Journey.Stops = JourneyStops; }
		Index = Journey.Stops.IsEmpty() ? FMath::Max(0, EndlessPlace) : Journey.StopOf(0);
	}
	if (Campaign && Campaign->Environments.IsValidIndex(Index) && !Campaign->Environments[Index].Environment.IsNull())
	{
		// Only the environment that is played stays in memory, and on a journey also the next one for a while.
		const double Began = FPlatformTime::Seconds();
		Environment = Campaign->Environments[Index].Environment.LoadSynchronous();
		UE_LOG(LogRoadCrash, Log, TEXT("%s ready after %.0f ms"), *Campaign->Environments[Index].Id.ToString(), 1000.0 * (FPlatformTime::Seconds() - Began));
	}
	Preloaded.Reset();
}

void ARoadCrashGameMode::MakeRunBalance(ERunMode Mode)
{
	const void* Wanted[] = {GetMachine(), Mode == ERunMode::Level ? Level.Get() : nullptr};
	const bool bJourney = Mode == ERunMode::Endless && Journey.IsOn();
	if (RunBalance && Wanted[0] == BalanceMadeFor[0] && Wanted[1] == BalanceMadeFor[1] && bJourney == bBalanceForJourney)
	{
		return;
	}
	bBalanceForJourney = bJourney;
	BalanceMadeFor[0] = Wanted[0];
	BalanceMadeFor[1] = Wanted[1];
	const URunBalance& Base = Balance ? *Balance : *GetDefault<URunBalance>();
	RunBalance = GetMachine() ? GetMachine()->MakeBalance(Base, this) : DuplicateObject(&Base, this);
	if (Wanted[1])
	{
		Level->ApplyTo(*RunBalance);
	}
	RunBalance->StageMetres = bJourney ? static_cast<float>(Journey.StageLength / RoadCrash::CmPerMetre) : 0.f;
}

void ARoadCrashGameMode::SetUpRun(ERunMode Mode)
{
	MakeRunBalance(Mode);
	int32 Seed = Mode == ERunMode::Level && Level ? Level->Seed : FMath::Rand32() & MAX_int32;
#if !UE_BUILD_SHIPPING
	if (CVarSeed.GetValueOnGameThread() != 0)
	{
		Seed = CVarSeed.GetValueOnGameThread();
	}
#endif
	Run.Reset(GetBalance(), Mode, Seed);
	Rewards = FRunRewards();
	++RunNumber;
}

bool ARoadCrashGameMode::StartLevel(FName Id)
{
	const URoadCrashSettings* Settings = GetSettings();
	return Campaign && Settings && Settings->GetProgress().IsLevelOpen(*Campaign, Id) && StartAnyLevel(Id);
}

bool ARoadCrashGameMode::StartAnyLevel(FName Id)
{
	const ULevelDefinition* Found = Campaign ? Campaign->FindLevel(Id) : nullptr;
	if (!Found)
	{
		return false;
	}
	Level = Found;
	StartRun(ERunMode::Level);
	return true;
}

bool ARoadCrashGameMode::StartEndless(int32 Where)
{
	const URoadCrashSettings* Settings = GetSettings();
	if (!Campaign || !Settings)
	{
		return false;
	}
	const TArray<int32> Open = Settings->GetProgress().OpenEnvironments(*Campaign);
	if (Where == JourneyPlace ? Open.Num() < 2 : !Open.Contains(Where))
	{
		return false;
	}
	JourneyStops = Open;
	EndlessPlace = Where;
	StartRun(ERunMode::Endless);
	return true;
}

void ARoadCrashGameMode::StartAnyEndless(int32 Where)
{
	JourneyStops.Reset();
	for (int32 Index = 0; Campaign && Index < Campaign->Environments.Num(); ++Index)
	{
		if (!Campaign->Environments[Index].Environment.IsNull()) { JourneyStops.Add(Index); }
	}
	EndlessPlace = Where;
	StartRun(ERunMode::Endless);
}

void ARoadCrashGameMode::Travel()
{
	if (!Journey.IsOn() || !Campaign)
	{
		return;
	}
	const double Left = Journey.NextChange() - Run.GetDistance();
	if (!NextEnvironment && Left < FJourney::LoadAhead)
	{
		const TSoftObjectPtr<UEnvironmentDefinition>& Wanted = Campaign->Environments[Journey.StopOf(Journey.Stage + 1)].Environment;
		if (!Loading)
		{
			Loading = UAssetManager::GetStreamableManager().RequestAsyncLoad(Wanted.ToSoftObjectPath());
		}
		if (Loading && Left < FJourney::NeededAhead)
		{
			Loading->WaitUntilComplete();   // a very slow phone would rather stop for a moment than show no road
		}
		if (!Loading || Loading->HasLoadCompleted())
		{
			NextEnvironment = Wanted.LoadSynchronous();
			Loading.Reset();
		}
	}
	if (NextEnvironment && Left < FJourney::ChangeBefore)
	{
		Environment = NextEnvironment;
		NextEnvironment = nullptr;
		++Journey.Stage;
		UE_LOG(LogRoadCrash, Log, TEXT("Stage %d: %s"), Journey.Stage, *Environment->GetName());
	}
}

void ARoadCrashGameMode::StartRun(ERunMode Mode)
{
	LoadEnvironment(Mode);
	SetUpRun(Mode);
	EndlessRuns += Mode == ERunMode::Endless;
	Run.Start();
	NextReport = 0.0;
	UE_LOG(LogRoadCrash, Log, TEXT("Run started: %s, seed %d"), GetLevel() ? *GetLevel()->Id.ToString() : Mode == ERunMode::Level ? TEXT("level") : TEXT("endless"), Run.GetSeed());
	SendState();
}

void ARoadCrashGameMode::SubmitRun()
{
	URoadCrashSettings* Settings = Campaign && (GetLevel() || Run.GetMode() == ERunMode::Endless) ? GetSettings() : nullptr;
	if (Settings)
	{
		Rewards = Settings->SubmitRun(*Campaign, GetLevel(), GetSummary(), Journey.IsOn());
	}
}

void ARoadCrashGameMode::LeaveRun()
{
	if (Run.GetMode() == ERunMode::Endless && (Run.GetState() == ERunState::Paused || Run.GetState() == ERunState::Running))
	{
		SubmitRun();
	}
}

void ARoadCrashGameMode::RestartRun()
{
	LeaveRun();
	StartRun(Run.GetMode());
}

void ARoadCrashGameMode::PauseRun()
{
	if (Run.Pause())
	{
		SendState();
	}
}

void ARoadCrashGameMode::ResumeRun()
{
	if (Run.Resume())
	{
		SendState();
	}
}

void ARoadCrashGameMode::ReturnToMenu()
{
	LeaveRun();
	Journey.Stops.Reset();   // the menu stands in the environment that was reached
	Journey.Stage = 0;
	NextEnvironment = nullptr;
	Loading.Reset();
	SetUpRun(Run.GetMode());
	SendState();
}

void ARoadCrashGameMode::ChangeLane(int32 Direction)
{
	Run.ChangeLane(Direction);
}

void ARoadCrashGameMode::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (Run.GetState() == ERunState::Running)
	{
		ApplyTestOptions();
		Run.Advance(DeltaSeconds);
		Travel();
		// Unreal looks for unused objects about once a minute, which takes two or three frames on a phone. During a run that
		// happens only when the scenery of an environment has just been cleared away, or after a very long time.
		SinceCleaning += DeltaSeconds;
		if (GEngine)
		{
			switch (CleaningStep(bCleanSoon, SinceCleaning, IsIncrementalPurgePending()))
			{
			case ECleaning::Start:
				bCleanSoon = false;
				SinceCleaning = 0.f;
				GEngine->ForceGarbageCollection(false);
				break;
			case ECleaning::Wait:
				GEngine->DelayGarbageCollection();
				break;
			default:
				break;   // the engine goes on giving memory back, a little in each frame
			}
		}
	}
	SendEvents();
	if (Run.GetState() != SentState)
	{
		if (Run.GetState() == ERunState::Failed || Run.GetState() == ERunState::Completed)
		{
			SubmitRun();
			UE_LOG(LogRoadCrash, Log, TEXT("Run ended: %s at %d m, %d stars, score %d, %d crowns"),
				Run.GetState() == ERunState::Completed ? TEXT("completed") : TEXT("failed"), Run.GetMetres(), Run.GetStars(), Run.GetScore(), Rewards.Crowns());
		}
		SendState();
	}
}

void ARoadCrashGameMode::ApplyTestOptions()
{
#if !UE_BUILD_SHIPPING
	Run.SetInvulnerable(CVarInvulnerable.GetValueOnGameThread() != 0);
	if (CVarWater.GetValueOnGameThread() >= 0.f)
	{
		Run.SetWater(CVarWater.GetValueOnGameThread());
	}
	if (CVarAutoplay.GetValueOnGameThread() == 0)
	{
		return;
	}
	Run.SteerSafely();
	const double Now = GetWorld()->GetTimeSeconds();
	if (Now >= NextReport)
	{
		NextReport = Now + 60.0;
		UE_LOG(LogRoadCrash, Log, TEXT("Run report: %d m, %d actors, %d objects, %d track items, health %.0f, water %.0f, %.0f MB used"),
			Run.GetMetres(), GetWorld()->GetActorCount(), GUObjectArray.GetObjectArrayNumMinusAvailable(), Run.GetTrack().GetItems().Num(),
			Run.GetHealth(), Run.GetWater(), FPlatformMemory::GetStats().UsedPhysical / 1048576.0);
	}
#endif
}

void ARoadCrashGameMode::SendEvents()
{
	// Moved out first, because a listener may start a new run.
	TArray<FRunEvent> Events = MoveTemp(Run.GetEvents());
	for (const FRunEvent& Event : Events)
	{
		OnRunEvent.Broadcast(Event);
	}
	if (Run.GetEvents().IsEmpty())
	{
		Events.Reset();
		Run.GetEvents() = MoveTemp(Events);   // keeps its memory for the next frame
	}
}

void ARoadCrashGameMode::SendState()
{
	SentState = Run.GetState();
	OnRunStateChanged.Broadcast(SentState);
}
