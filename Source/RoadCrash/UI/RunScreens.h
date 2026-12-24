#pragma once

#include "Blueprint/UserWidget.h"
#include "Run/RunTypes.h"
#include "RunScreens.generated.h"

class ARoadCrashGameMode;
class UBorder;
class UButton;
class UFont;
class UImage;
class UMaterialInstanceDynamic;
class UMaterialInterface;
class UPanelWidget;
class UProgressBar;
class URoadCrashSettings;
class UTextBlock;
class UTexture2D;
class UVerticalBox;

/**
 * Every screen of the game: the display during a run, the menu, pause, result and settings.
 * It shows the run and passes on button presses; it holds no rules.
 * The layout is built here, so it can be reviewed and changed as text. Colours, icons and font come from the Blueprint.
 */
UCLASS(Blueprintable)
class ROADCRASH_API URunScreens : public UUserWidget
{
	GENERATED_BODY()

public:
	/** Closes the settings if they are open, and returns whether they were. */
	bool GoBack();

protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;
	virtual void NativeConstruct() override;
	virtual void NativeDestruct() override;
	virtual void NativeTick(const FGeometry& Geometry, float DeltaSeconds) override;

	UPROPERTY(EditDefaultsOnly, Category = "Look")
	TObjectPtr<UFont> Font;

	UPROPERTY(EditDefaultsOnly, Category = "Look")
	TObjectPtr<UTexture2D> HealthIcon;

	UPROPERTY(EditDefaultsOnly, Category = "Look")
	TObjectPtr<UTexture2D> WaterIcon;

	UPROPERTY(EditDefaultsOnly, Category = "Look")
	TObjectPtr<UTexture2D> StarIcon;

	UPROPERTY(EditDefaultsOnly, Category = "Look")
	TObjectPtr<UTexture2D> PauseIcon;

	/** Dust on the glass, drawn over the road and under the display. Needs a scalar parameter "Dust". */
	UPROPERTY(EditDefaultsOnly, Category = "Look")
	TObjectPtr<UMaterialInterface> DustMaterial;

	UPROPERTY(EditDefaultsOnly, Category = "Look")
	FLinearColor Ink = FLinearColor(0.027f, 0.035f, 0.06f);

	UPROPERTY(EditDefaultsOnly, Category = "Look")
	FLinearColor Paper = FLinearColor(1.f, 0.90f, 0.72f);

	UPROPERTY(EditDefaultsOnly, Category = "Look")
	FLinearColor Yellow = FLinearColor(1.f, 0.47f, 0.01f);

	UPROPERTY(EditDefaultsOnly, Category = "Look")
	FLinearColor Orange = FLinearColor(0.89f, 0.16f, 0.012f);

	UPROPERTY(EditDefaultsOnly, Category = "Look")
	FLinearColor Teal = FLinearColor(0.01f, 0.46f, 0.38f);

	UPROPERTY(EditDefaultsOnly, Category = "Look")
	FLinearColor Blue = FLinearColor(0.027f, 0.39f, 1.f);

	UPROPERTY(EditDefaultsOnly, Category = "Look")
	FLinearColor Red = FLinearColor(0.80f, 0.045f, 0.04f);

private:
	void OnRunEvent(const FRunEvent& Event);
	void OnRunStateChanged(ERunState State);
	void ShowPanel(UWidget* Panel);
	void ShowMessage(const FText& Text, const FLinearColor& Color, float Seconds);
	void UpdateNumbers(bool bForce);
	void UpdateSettings();

	// Small builders for the layout
	UTextBlock* MakeText(const FText& Text, int32 Size, const FLinearColor& Color, int32 Outline = 0);
	UImage* MakeIcon(UTexture2D* Texture, float Size);
	UProgressBar* MakeBar(const FLinearColor& Color);
	UButton* MakeButton(const FText& Text, const FLinearColor& Color, int32 TextSize, UTextBlock** OutText = nullptr);
	UBorder* MakeCard(UVerticalBox*& OutContent);
	UWidget* BuildDisplay();
	UWidget* BuildMenu();
	UWidget* BuildPause();
	UWidget* BuildResult();
	UWidget* BuildSettings();

	UFUNCTION() void PlayLevel();
	UFUNCTION() void PlayEndless();
	UFUNCTION() void OpenSettings();
	UFUNCTION() void CloseSettings();
	UFUNCTION() void Pause();
	UFUNCTION() void Resume();
	UFUNCTION() void Restart();
	UFUNCTION() void Menu();
	UFUNCTION() void QualityLow();
	UFUNCTION() void QualityMedium();
	UFUNCTION() void QualityHigh();
	UFUNCTION() void NextVolume();
	UFUNCTION() void ToggleVibration();

	TWeakObjectPtr<ARoadCrashGameMode> GameMode;
	TWeakObjectPtr<URoadCrashSettings> Settings;

	UPROPERTY(Transient) TObjectPtr<UWidget> DisplayPanel;
	UPROPERTY(Transient) TObjectPtr<UWidget> MenuPanel;
	UPROPERTY(Transient) TObjectPtr<UWidget> PausePanel;
	UPROPERTY(Transient) TObjectPtr<UWidget> ResultPanel;
	UPROPERTY(Transient) TObjectPtr<UWidget> SettingsPanel;
	/** Where the settings were opened from. */
	UPROPERTY(Transient) TObjectPtr<UWidget> PanelBehindSettings;

	UPROPERTY(Transient) TObjectPtr<UImage> DustImage;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> DustInstance;
	UPROPERTY(Transient) TObjectPtr<UProgressBar> HealthBar;
	UPROPERTY(Transient) TObjectPtr<UProgressBar> WaterBar;
	UPROPERTY(Transient) TObjectPtr<UProgressBar> LevelBar;
	UPROPERTY(Transient) TObjectPtr<UImage> HealthImage;
	UPROPERTY(Transient) TObjectPtr<UImage> WaterImage;
	UPROPERTY(Transient) TObjectPtr<UImage> StarImage;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> ScoreText;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> StarText;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> DistanceText;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> MessageText;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> LevelBestText;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> EndlessBestText;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> ResultTitle;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> ResultBest;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> ResultScore;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> ResultStars;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> ResultDistance;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> VolumeText;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> VibrationText;
	UPROPERTY(Transient) TArray<TObjectPtr<UButton>> QualityButtons;

	int32 ShownScore = -1;
	int32 ShownStars = -1;
	int32 ShownMetres = -1;
	float ShownHealth = 1.f;
	float ShownWater = 1.f;
	float ShownDust = -1.f;
	float StarPulse = 0.f;
	float WaterPulse = 0.f;
	float HealthPulse = 0.f;
	float MessageLeft = 0.f;
	float Clock = 0.f;
};
