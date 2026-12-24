#include "Game/RoadCrashSettings.h"

#include "Engine/Engine.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "RoadCrash.h"
#include "Scalability.h"

#include UE_INLINE_GENERATED_CPP_BY_NAME(RoadCrashSettings)

namespace
{
	const TCHAR* SlotName = TEXT("RoadCrash");

	void SetVariable(const TCHAR* Name, int32 Value)
	{
		if (IConsoleVariable* Variable = IConsoleManager::Get().FindConsoleVariable(Name))
		{
			// The device profile set these at startup, and only a stronger source may replace its values.
			Variable->Set(Value, ECVF_SetByCode);
		}
	}
}

void URoadCrashSettings::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	Save = Cast<URoadCrashSave>(UGameplayStatics::LoadGameFromSlot(SlotName, 0));
	if (!Save)
	{
		Save = NewObject<URoadCrashSave>(this);
	}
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

void URoadCrashSettings::SetVibration(bool bEnabled)
{
	Save->bVibration = bEnabled;
	Store();
	OnChanged.Broadcast();
}

int32 URoadCrashSettings::GetBestScore(ERunMode Mode) const
{
	return Mode == ERunMode::Level ? Save->BestLevelScore : Save->BestEndlessScore;
}

bool URoadCrashSettings::SubmitScore(ERunMode Mode, int32 Score)
{
	int32& Best = Mode == ERunMode::Level ? Save->BestLevelScore : Save->BestEndlessScore;
	if (Score <= Best)
	{
		return false;
	}
	Best = Score;
	Store();
	return true;
}

void URoadCrashSettings::Store() const
{
	UGameplayStatics::AsyncSaveGameToSlot(Save, SlotName, 0);
}
