#include "Game/RoadCrashGameMode.h"

#include "RoadCrash.h"

#include UE_INLINE_GENERATED_CPP_BY_NAME(RoadCrashGameMode)

void ARoadCrashGameMode::InitGame(const FString& MapName, const FString& Options, FString& ErrorMessage)
{
	Super::InitGame(MapName, Options, ErrorMessage);

	UE_LOG(LogRoadCrash, Log, TEXT("%s started on %s"), *GetClass()->GetName(), *MapName);
}
