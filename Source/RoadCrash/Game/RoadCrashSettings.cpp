#include "Game/RoadCrashSettings.h"

#include "Engine/Engine.h"
#include "HAL/IConsoleManager.h"
#include "Progress/Campaign.h"
#include "Progress/Tips.h"
#include "RoadCrash.h"
#include "Scalability.h"

#include UE_INLINE_GENERATED_CPP_BY_NAME(RoadCrashSettings)

namespace
{
	const TCHAR* PlayersSlot = TEXT("RoadCrash");

	/** Id of the level that the first version of the game had. */
	const FName FirstLevelEver(TEXT("Countryside1"));

	void SetVariable(const TCHAR* Name, int32 Value)
	{
		if (IConsoleVariable* Variable = IConsoleManager::Get().FindConsoleVariable(Name))
		{
			// The device profile set these at startup, and only a stronger source may replace its values.
			Variable->Set(Value, ECVF_SetByCode);
		}
	}
}

#if !UE_BUILD_SHIPPING
static TAutoConsoleVariable<FString> CVarSaveSlot(TEXT("RoadCrash.SaveSlot"), TEXT(""), TEXT("Another saved game for the next start, so that tests leave the player's alone."));
#endif

void URoadCrashSave::Upgrade(FName FirstLevelId)
{
	if (Version == 0 && BestLevelScore > 0)
	{
		// Whether that level was ever finished was not saved, so only the score can be kept.
		FLevelRecord& Record = Progress.Levels.FindOrAdd(FirstLevelId);
		Record.BestScore = FMath::Max(Record.BestScore, BestLevelScore);
	}
	if (Version < 3)
	{
		MusicStep = VolumeStep;   // who had switched the sound off does not want music now
	}
	if (Version < 4 && Progress.AllStars() > 0)
	{
		SeenTips.Append(FTip::Basics());
	}
	Progress.Clean();
	Quality = FMath::Clamp(Quality, -1, 2);
	VolumeStep = FMath::Clamp(VolumeStep, 0, URoadCrashSettings::MaxVolumeStep);
	MusicStep = FMath::Clamp(MusicStep, 0, URoadCrashSettings::MaxVolumeStep);
	// A file from a newer version keeps its number, so that version does not upgrade it again.
	Version = FMath::Max(Version, CurrentVersion);
}

void URoadCrashSettings::Deinitialize()
{
	SaveStore::Flush();
	Super::Deinitialize();
}

void URoadCrashSettings::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	Slot = PlayersSlot;
#if !UE_BUILD_SHIPPING
	if (!CVarSaveSlot.GetValueOnGameThread().IsEmpty())
	{
		Slot = CVarSaveSlot.GetValueOnGameThread();
	}
#endif
	Save = SaveStore::Load(Slot, SaveState);
	if (!Save)
	{
		Save = NewObject<URoadCrashSave>(this);
	}
	const int32 Before = Save->Version;
	Save->Upgrade(FirstLevelEver);
	UE_LOG(LogRoadCrash, Log, TEXT("Saved game: version %d, state %d, %d stars, %d crowns"), Before, static_cast<int32>(SaveState),
		Save->Progress.AllStars(), Save->Progress.GetCrowns());
	if (Save->Quality >= 0 && !GIsEditor)
	{
		ApplyQuality(Save->Quality);
	}
	else if (!GIsEditor)
	{
		ApplyFramePace(GetQuality() == 0 ? 30 : 60);
	}
}

int32 URoadCrashSettings::GetQuality() const
{
	return FMath::Clamp(Scalability::GetQualityLevels().EffectsQuality, 0, 2);
}

void URoadCrashSettings::SetQuality(int32 Quality)
{
	Save->Quality = FMath::Clamp(Quality, 0, 2);
	ApplyQuality(Save->Quality);
	Store();
	OnChanged.Broadcast();
}

void URoadCrashSettings::ApplyQuality(int32 Quality) const
{
	static const TCHAR* Groups[] = {
		TEXT("sg.ViewDistanceQuality"), TEXT("sg.AntiAliasingQuality"), TEXT("sg.ShadowQuality"),
		TEXT("sg.GlobalIlluminationQuality"), TEXT("sg.ReflectionQuality"), TEXT("sg.PostProcessQuality"),
		TEXT("sg.TextureQuality"), TEXT("sg.EffectsQuality"), TEXT("sg.FoliageQuality"), TEXT("sg.ShadingQuality")};
	for (const TCHAR* Group : Groups)
	{
		SetVariable(Group, Quality);
	}
	// Matches the render scale and frame rate of each tier in Config/DefaultDeviceProfiles.ini.
	// The output size stays as the phone's own tier chose it, because it cannot change while running.
	static const int32 RenderScale[] = {70, 70, 100};
	SetVariable(TEXT("sg.ResolutionQuality"), RenderScale[Quality]);
	const int32 FrameRate = Quality == 0 ? 30 : 60;
	ApplyFramePace(FrameRate);
	UE_LOG(LogRoadCrash, Log, TEXT("Quality preset %d applied, %d FPS"), Quality, FrameRate);
}

void URoadCrashSettings::ApplyFramePace(int32 FrameRate) const
{
	// The pacer alone lets some frames of the 30 FPS preset arrive late.
	SetVariable(TEXT("t.MaxFPS"), FrameRate);
#if PLATFORM_ANDROID
	SetVariable(TEXT("rhi.SyncInterval"), 60 / FrameRate);
	// At 60 FPS, keep a 120 Hz screen at 120 Hz. Android would lower it to 60, and a frame that is only slightly late would
	// then wait for a whole frame. t.MaxFPS still limits the game to 60.
	const bool bFastScreen = FrameRate == 60 && FAndroidMisc::GetSupportedNativeDisplayRefreshRates().Contains(120);
	if (GEngine)
	{
		GEngine->Exec(nullptr, *FString::Printf(TEXT("r.SetFramePace %d"), bFastScreen ? 120 : FrameRate));
	}
#endif
}

void URoadCrashSettings::SetVolumeStep(int32 Step)
{
	Save->VolumeStep = FMath::Clamp(Step, 0, MaxVolumeStep);
	Store();
	OnChanged.Broadcast();
}

float URoadCrashSettings::GetVolume() const
{
	return FMath::Square(static_cast<float>(Save->VolumeStep) / MaxVolumeStep);
}

void URoadCrashSettings::SetMusicStep(int32 Step)
{
	Save->MusicStep = FMath::Clamp(Step, 0, MaxVolumeStep);
	Store();
	OnChanged.Broadcast();
}

float URoadCrashSettings::GetMusicVolume() const
{
	return FMath::Square(static_cast<float>(Save->MusicStep) / MaxVolumeStep);
}

void URoadCrashSettings::SetVibration(bool bEnabled)
{
	Save->bVibration = bEnabled;
	Store();
	OnChanged.Broadcast();
}

void URoadCrashSettings::SetTips(bool bEnabled)
{
	if (bEnabled && !Save->bTips) { Save->SeenTips.Reset(); }
	Save->bTips = bEnabled;
	Store();
	OnChanged.Broadcast();
}

void URoadCrashSettings::TipShown(FName Id)
{
	bool bKnown = false;
	Save->SeenTips.Add(Id, &bKnown);
	bTipsToStore |= !bKnown;
}

void URoadCrashSettings::KeepTips()
{
	if (bTipsToStore)
	{
		Store();
	}
}

FRunRewards URoadCrashSettings::SubmitRun(const UCampaign& Campaign, const ULevelDefinition* Level, const FRunSummary& Run, bool bJourney)
{
	FRunRewards Rewards = Save->Progress.Record(Campaign, Level, Run);
	if (!Level)
	{
		int32& Best = bJourney ? Save->BestJourneyScore : Save->BestEndlessScore;
		Rewards.bNewBest = Run.Score > Best;
		Best = FMath::Max(Best, Run.Score);
	}
	Store();
	OnProgressChanged.Broadcast();
	return Rewards;
}

void URoadCrashSettings::KeepSafe(const UCampaign& Campaign, const FRunSummary& Run, bool bJourney)
{
	const FPlayerProgress Progress = Save->Progress;
	int32& Best = bJourney ? Save->BestJourneyScore : Save->BestEndlessScore;
	const int32 BestBefore = Best;
	Save->Progress.Record(Campaign, nullptr, Run);
	Best = FMath::Max(Best, Run.Score);
	Store();
	Save->Progress = Progress;
	Best = BestBefore;
}

bool URoadCrashSettings::Buy(const UMachineDefinition& Definition, int32 Skin)
{
	if (!Save->Progress.Buy(Definition, Skin))
	{
		return false;
	}
	Store();
	OnProgressChanged.Broadcast();
	return true;
}

bool URoadCrashSettings::Choose(const UMachineDefinition& Definition, int32 Skin)
{
	if (!Save->Progress.Choose(Definition, Skin))
	{
		return false;
	}
	Store();
	OnProgressChanged.Broadcast();
	return true;
}

#if !UE_BUILD_SHIPPING
void URoadCrashSettings::ChangeProgress(TFunctionRef<void(FPlayerProgress&)> Change)
{
	Change(Save->Progress);
	Store();
	OnProgressChanged.Broadcast();
}
#endif

void URoadCrashSettings::Store() const
{
	SaveStore::Store(*Save, Slot);
	bTipsToStore = false;
}
