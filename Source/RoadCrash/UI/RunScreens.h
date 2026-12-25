#pragma once

#include "Blueprint/UserWidget.h"
#include "Run/RunTypes.h"
#include "RunScreens.generated.h"

class ADrillMachine;
class ARoadCrashGameMode;
class UImage;
class UGameScreen;
class UOverlay;
class URoadCrashSettings;
class URunDisplay;
class UScreenStyle;

enum class EScreen : uint8
{
	Menu,
	/** Choosing a level or endless mode. */
	Play,
	Garage,
	Settings,
	Credits,
	Pause,
	Result,
	/** Asks before the game closes. */
	Leave,
	Count
};

/**
 * Holds every screen and decides which one is shown. Each screen is a class of its own in GameScreens.h, and is built when
 * it is first needed. Opening a screen from another one puts it on top, and going back returns there.
 */
UCLASS(Blueprintable)
class ROADCRASH_API URunScreens : public UUserWidget
{
	GENERATED_BODY()

public:
	/** What Android's back action does. Returns false if there is nothing to close here, so that a run can be paused or go on. */
	bool GoBack();
	/** bAtOnce shows it without its short entrance. */
	void Open(EScreen Screen, bool bAtOnce = false);
	/** The screen in front, or Count during a run. */
	EScreen GetOpen() const { return Stack.IsEmpty() ? EScreen::Count : Stack.Last(); }

	const UScreenStyle& GetStyle() const;
	ARoadCrashGameMode* GetGameMode() const { return GameMode.Get(); }
	URoadCrashSettings* GetSettings() const { return Settings.Get(); }
	ADrillMachine* GetMachine() const;
	/** Covers the screen for a moment and then shows it again, while everything behind it changes. */
	void DropCurtain();

protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;
	virtual void NativeConstruct() override;
	virtual void NativeDestruct() override;
	virtual void NativeTick(const FGeometry& Geometry, float DeltaSeconds) override;

	UPROPERTY(EditDefaultsOnly, Category = "Look")
	TObjectPtr<UScreenStyle> Style;

private:
	void OnRunStateChanged(ERunState State);
	void OnProgressChanged();
	/** Shows only the screen in front. */
	void Update(bool bAtOnce = false);
	UGameScreen* Find(EScreen Screen);

	TWeakObjectPtr<ARoadCrashGameMode> GameMode;
	TWeakObjectPtr<URoadCrashSettings> Settings;

	UPROPERTY(Transient)
	TObjectPtr<UOverlay> Root;

	UPROPERTY(Transient)
	TObjectPtr<URunDisplay> Display;

	UPROPERTY(Transient)
	TArray<TObjectPtr<UGameScreen>> Screens;

	UPROPERTY(Transient)
	TObjectPtr<UImage> Curtain;

	TArray<EScreen> Stack;
	float CurtainLeft = 0.f;
	/** The workshop was shown at the last change, so that a curtain hides the way in and out. */
	bool bInGarage = false;
	/** Seconds until the screen in front appears. */
	float Waiting = 0.f;
	/** 0 when a screen has just opened, 1 when it has arrived. */
	float Arrival = 1.f;
	int32 ShownRun = -1;
};
