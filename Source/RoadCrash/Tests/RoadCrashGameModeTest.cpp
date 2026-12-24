#include "Misc/AutomationTest.h"

#if WITH_DEV_AUTOMATION_TESTS

#include "Game/RoadCrashGameMode.h"
#include "Misc/ConfigCacheIni.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRoadCrashDefaultGameModeTest, "RoadCrash.Game.DefaultGameMode",
	EAutomationTestFlags_ApplicationContextMask | EAutomationTestFlags::ProductFilter)

/** Renaming or moving the class without updating the config would silently fall back to the engine's game mode. */
bool FRoadCrashDefaultGameModeTest::RunTest(const FString& Parameters)
{
	FString ConfiguredClass;
	GConfig->GetString(TEXT("/Script/EngineSettings.GameMapsSettings"), TEXT("GlobalDefaultGameMode"), ConfiguredClass, GEngineIni);
	return TestEqual(TEXT("Default game mode in DefaultEngine.ini"), ConfiguredClass, ARoadCrashGameMode::StaticClass()->GetPathName());
}

#if WITH_EDITOR

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRoadCrashBlueprintableTest, "RoadCrash.Game.GameModeIsBlueprintable",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FRoadCrashBlueprintableTest::RunTest(const FString& Parameters)
{
	return TestTrue(TEXT("Blueprints can extend ARoadCrashGameMode"),
		ARoadCrashGameMode::StaticClass()->GetBoolMetaDataHierarchical(TEXT("IsBlueprintBase")));
}

#endif // WITH_EDITOR

#endif // WITH_DEV_AUTOMATION_TESTS
