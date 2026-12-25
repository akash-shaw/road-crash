#pragma once

#include "Blueprint/UserWidget.h"
#include "Run/RunTypes.h"
#include "RunDisplay.generated.h"

class UBorder;
class UImage;
class UMaterialInstanceDynamic;
class UProgressBar;
class URunScreens;
class UTextBlock;
class UWidget;

/**
 * What is on the screen during a run: health, water, score, stars, progress, power-ups and missions. It shows the run and
 * decides nothing. Texts are laid out again only when their number changes.
 */
UCLASS()
class ROADCRASH_API URunDisplay : public UUserWidget
{
	GENERATED_BODY()

public:
	void OnRunEvent(const FRunEvent& Event);
	void OnRunStateChanged(ERunState State);

	TWeakObjectPtr<URunScreens> Screens;

protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;
	virtual void NativeTick(const FGeometry& Geometry, float DeltaSeconds) override;

private:
	void BeginRun();
	void ShowMessage(const FText& Text, const FLinearColor& Color, float Seconds);
	/** A road sign with the name of the level or the environment. */
	void ShowSign(const FText& Small, const FText& Large);
	/** Welcomes the player when a journey has reached another environment. */
	void ShowPlace();
	void ShowNumbers(bool bForce);
	void ShowPowerUps(bool bForce);
	void ShowMissions(bool bForce);
	void PopChip(ETrackItem Item);
	/** Explains something the first time it happens. One at a time. */
	void QueueTip(FName Id);
	void ShowTip(float DeltaSeconds);

	/** A power-up or toolbox that is active, with the time it has left. */
	struct FChip
	{
		UWidget* Widget = nullptr;
		UProgressBar* Bar = nullptr;
		UTextBlock* Seconds = nullptr;
		int32 ShownSeconds = -1;
		/** Pops when it is taken, also when that only starts its time again. */
		float Pulse = 0.f;
		bool bShown = false;
	};

	UPROPERTY(Transient) TObjectPtr<UWidget> Panel;
	UPROPERTY(Transient) TObjectPtr<UImage> DustImage;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> DustInstance;
	UPROPERTY(Transient) TObjectPtr<UProgressBar> HealthBar;
	UPROPERTY(Transient) TObjectPtr<UProgressBar> WaterBar;
	UPROPERTY(Transient) TObjectPtr<UProgressBar> LevelBar;
	UPROPERTY(Transient) TObjectPtr<UWidget> LevelRow;
	UPROPERTY(Transient) TObjectPtr<UImage> HealthImage;
	UPROPERTY(Transient) TObjectPtr<UImage> WaterImage;
	UPROPERTY(Transient) TObjectPtr<UImage> StarImage;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> ScoreText;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> StarText;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> DistanceText;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> MessageText;
	UPROPERTY(Transient) TObjectPtr<UWidget> Sign;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> SignSmall;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> SignLarge;
	UPROPERTY(Transient) TArray<TObjectPtr<UImage>> MissionMarks;

	UPROPERTY(Transient) TObjectPtr<UWidget> TipPlate;
	UPROPERTY(Transient) TObjectPtr<UImage> TipIcon;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> TipText;

	TArray<FName> Tips;
	/** Seconds that the first of them has been shown. */
	float TipAge = 0.f;
	bool bHasSteered = false;

	static constexpr int32 NumChips = 4;
	FChip Chips[NumChips];
	int32 ShownMissions[4] = {-1, -1, -1, -1};
	int32 ShownScore = -1;
	int32 ShownStars = -1;
	int32 ShownMetres = -1;
	float ShownHealth = 1.f;
	float ShownWater = 1.f;
	float ShownDust = -1.f;
	bool bLowHealthShown = false;
	float StarPulse = 0.f;
	float WaterPulse = 0.f;
	float HealthPulse = 0.f;
	float CrownPulse[2] = {};
	float MessageLeft = 0.f;
	float MessageAge = 0.f;
	/** Seconds since the sign came down. */
	float SignAge = 100.f;
	const void* ShownPlace = nullptr;
	/** The best score before this run. 0 once it has been beaten, or if there was none. */
	int32 BestToBeat = 0;
	float Clock = 0.f;
};
