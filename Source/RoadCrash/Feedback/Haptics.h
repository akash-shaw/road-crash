#pragma once

#include "Run/RunTypes.h"

/** The few moments that are worth a vibration. Ordinary play, such as stars, water and lane changes, has none. */
enum class EHaptic : uint8
{
	None,
	Crash,
	Failed,
	Completed,
	/** The player switched vibration on, and feels at once that it works. */
	SwitchedOn
};

/**
 * Vibration on Android. Unreal's force feedback is not used: it does not tell Android what a vibration is for, so Android
 * treats it as touch feedback and stays silent when the player has turned that off for the phone. These vibrations are
 * marked as belonging to a game. Many phones have one fixed strength, so the moments differ in rhythm only.
 */
namespace Haptics
{
	ROADCRASH_API EHaptic ForEvent(ERunEvent Event);
	ROADCRASH_API EHaptic ForState(ERunState State);

	/** Milliseconds: pause, vibrate, pause, vibrate and so on. */
	ROADCRASH_API TConstArrayView<int64> GetPattern(EHaptic Haptic);

	/** Replaces a vibration that is still playing. Does nothing on other platforms. */
	void Play(EHaptic Haptic);
}
