#pragma once

#include "GameFramework/GameModeBase.h"
#include "RoadCrashGameMode.generated.h"

/** The project's default game mode, and the C++ parent for game mode Blueprints. It has no game rules yet. */
UCLASS(Blueprintable)
class ROADCRASH_API ARoadCrashGameMode : public AGameModeBase
{
	GENERATED_BODY()

public:
	virtual void InitGame(const FString& MapName, const FString& Options, FString& ErrorMessage) override;
};
