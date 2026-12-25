#include "Progress/SaveStore.h"

#include "Game/RoadCrashSettings.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/Crc.h"
#include "RoadCrash.h"
#include "Tasks/Pipe.h"

namespace
{
	/** At the very end of the file: these letters, then the checksum of everything before them. */
	constexpr uint8 Mark[] = {'R', 'C', 'S', '1'};
	constexpr int32 EndingSize = sizeof(Mark) + sizeof(uint32);
	/** The letters every Unreal save begins with. */
	constexpr uint8 Unreal[] = {'G', 'V', 'A', 'S'};

	/** Runs one write after another, away from the game thread. */
	UE::Tasks::FPipe& Writer()
	{
		static UE::Tasks::FPipe Pipe(TEXT("RoadCrashSave"));
		return Pipe;
	}
}

FString SaveStore::CopySlot(const FString& Slot) { return Slot + TEXT("_Copy"); }
FString SaveStore::DamagedSlot(const FString& Slot) { return Slot + TEXT("_Damaged"); }

void SaveStore::Seal(TArray<uint8>& Bytes)
{
	const uint32 Checksum = FCrc::MemCrc32(Bytes.GetData(), Bytes.Num());
	Bytes.Append(Mark, sizeof(Mark));
	Bytes.Append(reinterpret_cast<const uint8*>(&Checksum), sizeof(Checksum));
}

URoadCrashSave* SaveStore::Open(const TArray<uint8>& Bytes)
{
	if (Bytes.Num() < 64 || FMemory::Memcmp(Bytes.GetData(), Unreal, sizeof(Unreal)) != 0)
	{
		return nullptr;
	}
	TArray<uint8> Content = Bytes;
	const uint8* Ending = Bytes.GetData() + Bytes.Num() - EndingSize;
	const bool bSealed = FMemory::Memcmp(Ending, Mark, sizeof(Mark)) == 0;
	if (bSealed)
	{
		uint32 Checksum = 0;
		FMemory::Memcpy(&Checksum, Ending + sizeof(Mark), sizeof(Checksum));
		Content.SetNum(Bytes.Num() - EndingSize);
		if (Checksum != FCrc::MemCrc32(Content.GetData(), Content.Num()))
		{
			return nullptr;
		}
	}
	URoadCrashSave* Save = Cast<URoadCrashSave>(UGameplayStatics::LoadGameFromMemory(Content));
	// A file of this version always has an ending. Without one it was cut off.
	return Save && (bSealed || Save->Version == 0) ? Save : nullptr;
}

URoadCrashSave* SaveStore::Load(const FString& Slot, ESaveState& OutState)
{
	Flush();
	TArray<uint8> Main;
	TArray<uint8> Copy;
	const bool bMain = UGameplayStatics::DoesSaveGameExist(Slot, 0) && UGameplayStatics::LoadDataFromSlot(Main, Slot, 0);
	const bool bCopy = UGameplayStatics::DoesSaveGameExist(CopySlot(Slot), 0) && UGameplayStatics::LoadDataFromSlot(Copy, CopySlot(Slot), 0);
	URoadCrashSave* FromMain = bMain ? Open(Main) : nullptr;
	URoadCrashSave* FromCopy = bCopy ? Open(Copy) : nullptr;
	if (FromMain && (!FromCopy || FromCopy->SaveCount <= FromMain->SaveCount))
	{
		OutState = ESaveState::Good;
		return FromMain;
	}
	if (bMain && !FromMain)
	{
		UE_LOG(LogRoadCrash, Warning, TEXT("The saved game is damaged. It was kept as %s"), *DamagedSlot(Slot));
		UGameplayStatics::SaveDataToSlot(Main, DamagedSlot(Slot), 0);
	}
	if (FromCopy)
	{
		// Repair the main file at once. The next save begins with the copy, and until then the copy is the only whole file.
		UGameplayStatics::SaveDataToSlot(Copy, Slot, 0);
		// A whole but older main file means that the app was stopped between the two writes. Nothing was lost.
		OutState = bMain && !FromMain ? ESaveState::FromCopy : ESaveState::Good;
		return FromCopy;
	}
	OutState = bMain || bCopy ? ESaveState::Lost : ESaveState::None;
	return nullptr;
}

void SaveStore::Store(URoadCrashSave& Save, const FString& Slot)
{
	++Save.SaveCount;
	TArray<uint8> Bytes;
	if (!UGameplayStatics::SaveGameToMemory(&Save, Bytes))
	{
		UE_LOG(LogRoadCrash, Error, TEXT("The game could not be saved"));
		return;
	}
	Seal(Bytes);
	Writer().Launch(TEXT("SaveRoadCrash"), [Bytes = MoveTemp(Bytes), Slot]
	{
		// The main file only after its copy is whole.
		if (!UGameplayStatics::SaveDataToSlot(Bytes, CopySlot(Slot), 0) || !UGameplayStatics::SaveDataToSlot(Bytes, Slot, 0))
		{
			UE_LOG(LogRoadCrash, Error, TEXT("The saved game could not be written"));
		}
	});
}

void SaveStore::Flush()
{
	Writer().WaitUntilEmpty();
}
