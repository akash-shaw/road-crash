#pragma once

#include "GameFramework/PlayerController.h"
#include "Player/SwipeDetector.h"
#include "RoadCrashPlayerController.generated.h"

class ARoadCrashGameMode;
class UInputAction;
class UInputMappingContext;
class URunScreens;
enum class ERunState : uint8;

/** Turns swipes and keys into requests to the run, and puts the screens on the display. */
UCLASS(Blueprintable)
class ROADCRASH_API ARoadCrashPlayerController : public APlayerController
{
	GENERATED_BODY()

public:
	ARoadCrashPlayerController();
	URunScreens* GetScreens() const { return Screens; }

protected:
	virtual void BeginPlay() override;
	virtual void SetupInputComponent() override;

	UPROPERTY(EditDefaultsOnly, Category = "Road Crash")
	TSubclassOf<URunScreens> ScreensClass;

	UPROPERTY(EditDefaultsOnly, Category = "Input")
	TObjectPtr<UInputMappingContext> Keys;

	UPROPERTY(EditDefaultsOnly, Category = "Input")
	TObjectPtr<UInputAction> LeftAction;

	UPROPERTY(EditDefaultsOnly, Category = "Input")
	TObjectPtr<UInputAction> RightAction;

	/** Closes the settings, or else pauses a run or resumes a paused one. Also the back action on Android. */
	UPROPERTY(EditDefaultsOnly, Category = "Input")
	TObjectPtr<UInputAction> PauseAction;

	/** Finger travel for a swipe, as part of the screen's shorter side. */
	UPROPERTY(EditDefaultsOnly, Category = "Input", meta = (ClampMin = 0.01, ClampMax = 0.5))
	float SwipeThreshold = 0.055f;

private:
	// Touches that begin on a button are taken by the button and never arrive here.
	void TouchBegan(ETouchIndex::Type Finger, FVector Position);
	void TouchMoved(ETouchIndex::Type Finger, FVector Position);
	void TouchEnded(ETouchIndex::Type Finger, FVector Position);
	void MoveLeft();
	void MoveRight();
	void TogglePause();
	void OnRunStateChanged(ERunState State);
	void Steer(int32 Direction);
	ARoadCrashGameMode* GetRunGameMode() const;

	FSwipeDetector Swipe;
	/** Only the first finger steers. */
	ETouchIndex::Type ActiveFinger = ETouchIndex::MAX_TOUCHES;

	UPROPERTY(Transient)
	TObjectPtr<URunScreens> Screens;
};
