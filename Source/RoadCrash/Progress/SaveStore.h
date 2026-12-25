#pragma once

#include "CoreMinimal.h"

class URoadCrashSave;

/** How the saved game was found. */
enum class ESaveState : uint8
{
	/** No file: a new player. */
	None,
	Good,
	/** The main file was damaged, and the second copy was used. */
	FromCopy,
	/** Nothing could be read. The damaged file was kept under another name. */
	Lost
};

/**
 * Reads and writes the saved game safely. Every save is written twice, first the copy and then the main file, so one of
 * them is always whole even if the app is stopped in between. A checksum at the end tells whether a file is whole. Older
 * versions of the game ignore that ending and can still read the main file.
 */
namespace SaveStore
{
	/** Adds the ending with the checksum. */
	ROADCRASH_API void Seal(TArray<uint8>& Bytes);
	/** Null if the bytes are damaged. Files without an ending come from before it existed. */
	ROADCRASH_API URoadCrashSave* Open(const TArray<uint8>& Bytes);

	ROADCRASH_API URoadCrashSave* Load(const FString& Slot, ESaveState& OutState);
	/** Returns at once and writes in the background, in order. */
	ROADCRASH_API void Store(URoadCrashSave& Save, const FString& Slot);
	/** Waits until everything has been written. For tests, and before the app may be stopped. */
	ROADCRASH_API void Flush();

	ROADCRASH_API FString CopySlot(const FString& Slot);
	ROADCRASH_API FString DamagedSlot(const FString& Slot);
}
