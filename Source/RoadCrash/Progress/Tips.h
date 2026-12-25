#pragma once

#include "CoreMinimal.h"

enum class ERunEvent : uint8;
struct FRunEvent;

/**
 * Short explanations that a new player sees once, at the moment they matter. They never stop the game. The saved game
 * remembers which were shown; see URoadCrashSettings.
 */
struct ROADCRASH_API FTip
{
	/** Kept in the saved game, so never rename one. */
	FName Id;
	/** Of the screen style. */
	FName Icon;
	FText Text;

	static const FName Swipe;
	static const FName Hit;
	static const FName Stars;
	static const FName Crowns;

	static const TArray<FTip>& All();
	static const FTip* Find(FName Id);
	/** The tip that explains this event, or none. */
	static FName For(const FRunEvent& Event);
	/** What somebody who has finished a level has learned already. */
	static const TArray<FName>& Basics();
};
