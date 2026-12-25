#pragma once

#include "CoreMinimal.h"

/** Set by Scripts/Package-Android.ps1 for the time of one build. Everything else is the Standard edition. */
#ifndef ROADCRASH_UNLOCKED
	#define ROADCRASH_UNLOCKED 0
#endif

/**
 * The game comes in two editions from the same source. In the Unlocked one every level, environment, machine and skin is open
 * from the start. It is a fixed answer to "may the player use this?" and never touches the saved game, so it also holds
 * after progress is lost, and nothing is marked as finished or earned. The rules of a run know nothing about it.
 */
namespace Edition
{
#if WITH_DEV_AUTOMATION_TESTS
	/** Lets a test look at the other edition for as long as this exists. */
	struct ROADCRASH_API FScope
	{
		explicit FScope(bool bUnlocked);
		~FScope();
	private:
		bool bBefore;
	};

	ROADCRASH_API bool IsUnlocked();
#else
	constexpr bool IsUnlocked() { return ROADCRASH_UNLOCKED != 0; }
#endif

	/** Stands in the game program, so that a finished APK can be asked what it is. */
	inline const TCHAR* Mark() { return ROADCRASH_UNLOCKED ? TEXT("RoadCrashEdition:Unlocked") : TEXT("RoadCrashEdition:Standard"); }
}
