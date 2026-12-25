#include "Progress/Edition.h"

#include "HAL/IConsoleManager.h"

#if WITH_DEV_AUTOMATION_TESTS

static bool bUnlockedNow = ROADCRASH_UNLOCKED != 0;
#if !UE_BUILD_SHIPPING
static FAutoConsoleVariableRef UnlockedVariable(TEXT("RoadCrash.Unlocked"), bUnlockedNow, TEXT("1: look at the Unlocked edition. Go to the menu afterwards. Not in a Shipping build."));
#endif

Edition::FScope::FScope(bool bUnlocked) : bBefore(bUnlockedNow) { bUnlockedNow = bUnlocked; }
Edition::FScope::~FScope() { bUnlockedNow = bBefore; }
bool Edition::IsUnlocked() { return bUnlockedNow; }

#endif
