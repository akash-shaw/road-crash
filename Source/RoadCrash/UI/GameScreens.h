#pragma once

#include "Blueprint/UserWidget.h"
#include "GameScreens.generated.h"

class ARoadCrashGameMode;
class UBorder;
class UCampaign;
class UGameButton;
class UImage;
class ULevelDefinition;
class UMachineDefinition;
class UProgressBar;
class URoadCrashSettings;
class URunScreens;
class UScreenStyle;
class UScrollBox;
class USoundBase;
class UTextBlock;
class UVerticalBox;
class UWidget;
struct FMission;
struct FScreenBuilder;

/**
 * One screen. Build makes its layout once, and Refresh fills in what can change. Refresh is called when the screen opens
 * and when the options or the progress change, never each frame.
 */
UCLASS(Abstract)
class ROADCRASH_API UGameScreen : public UUserWidget
{
	GENERATED_BODY()

public:
	virtual void Refresh() {}
	virtual void OnShown() {}
	virtual void OnHidden() {}
	/** Nothing of the road can be seen, so it need not be drawn. */
	virtual bool CoversWorld() const { return false; }
	/** Seconds before it appears, because there is something to see first. */
	virtual float Wait() const { return 0.f; }

	TWeakObjectPtr<URunScreens> Screens;

protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;
	virtual UWidget* Build(const FScreenBuilder& B) PURE_VIRTUAL(UGameScreen::Build, return nullptr;);

	const UScreenStyle& Style() const;
	ARoadCrashGameMode& Game() const;
	URoadCrashSettings& Settings() const;
	const UCampaign* Campaign() const;

	void Play(USoundBase* Sound, float Volume = 1.f, float Pitch = 1.f);
	/** How large something is this long after it has landed: big at first, a little too small, then right. */
	static float Landing(float Seconds, float From = 2.f);

	/** Crowns the player has, for the corner of a screen. */
	UWidget* BuildPurse(const FScreenBuilder& B, bool bStars);
	void RefreshPurse();
	/** Back button, title and purse across the top. */
	UWidget* BuildHeader(const FScreenBuilder& B, const FText& Title, bool bPurse);
	/** A plate in the middle over a dark shade, which also catches touches. */
	UWidget* BuildCard(const FScreenBuilder& B, UWidget* Content);
	/** Lines for the missions of a level: a mark, the task and its crowns. bRun judges the current run. */
	void FillMissions(UVerticalBox* Box, const ULevelDefinition* Level, bool bRun, float Width);

	UPROPERTY(Transient) TObjectPtr<UTextBlock> CrownText;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> StarsText;
};

UCLASS()
class ROADCRASH_API UMenuScreen : public UGameScreen
{
	GENERATED_BODY()

public:
	virtual void Refresh() override;
	virtual void OnShown() override;

protected:
	virtual UWidget* Build(const FScreenBuilder& B) override;
	virtual void NativeTick(const FGeometry& Geometry, float DeltaSeconds) override;

private:
	/** The level that the large button starts: the first one that is open and not finished, or the last one. */
	const ULevelDefinition* NextLevel() const;

	UPROPERTY(Transient) TObjectPtr<UTextBlock> LevelText;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> LevelsText;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> EndlessText;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> GarageText;
	UPROPERTY(Transient) TObjectPtr<UProgressBar> CampaignBar;
	UPROPERTY(Transient) TObjectPtr<UImage> LogoImage;
	UPROPERTY(Transient) TObjectPtr<UImage> PlayImage;
	float Clock = 0.f;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> NoticeText;
	UPROPERTY(Transient) TObjectPtr<UWidget> NoticePlate;
};

/** The campaign as a road map with a postcard of every environment, and the roads of endless mode. */
UCLASS()
class ROADCRASH_API UPlayScreen : public UGameScreen
{
	GENERATED_BODY()

public:
	virtual void Refresh() override;
	virtual void OnShown() override;
	virtual bool CoversWorld() const override { return true; }

	/** Opens with endless mode instead of the levels. */
	static bool bEndlessFirst;

protected:
	virtual UWidget* Build(const FScreenBuilder& B) override;

private:
	void ShowTab(bool bInEndless);
	void Select(FName Level);
	void SelectRoad(int32 Where);
	UWidget* BuildEnvironment(const FScreenBuilder& B, int32 Index, int32 FirstNumber);
	UWidget* BuildLevel(const FScreenBuilder& B, const ULevelDefinition& Level, int32 Number);
	UWidget* BuildRoad(const FScreenBuilder& B, int32 Where, FName Card, const FText& Name, FVector2D Size);
	UWidget* BuildLevelsPage(const FScreenBuilder& B);
	UWidget* BuildEndlessPage(const FScreenBuilder& B);
	void RefreshLevels(const UCampaign& All);
	void RefreshEndless(const UCampaign& All);
	bool IsRoadOpen(int32 Where) const;

	/** What changes on the plate of one level. */
	struct FPlate
	{
		FName Level;
		UGameButton* Button = nullptr;
		UTextBlock* Number = nullptr;
		UImage* Stars[3] = {};
		UWidget* StarRow = nullptr;
		UImage* Lock = nullptr;
	};
	TArray<FPlate> Plates;
	FName Selected;

	/** The postcard above the levels of one environment. */
	struct FHead
	{
		int32 Environment = 0;
		UImage* Card = nullptr;
		UTextBlock* Stars = nullptr;
		UWidget* StarPlate = nullptr;
		UWidget* LockRow = nullptr;
		UTextBlock* LockText = nullptr;
	};
	TArray<FHead> Heads;

	/** One road of endless mode: an environment of the campaign, or the journey. */
	struct FRoad
	{
		int32 Where = 0;
		UGameButton* Button = nullptr;
		UImage* Card = nullptr;
		UImage* Lock = nullptr;
	};
	TArray<FRoad> Roads;
	int32 SelectedRoad = 0;
	bool bEndless = false;

	UPROPERTY(Transient) TObjectPtr<UGameButton> LevelsTab;
	UPROPERTY(Transient) TObjectPtr<UGameButton> EndlessTab;
	UPROPERTY(Transient) TObjectPtr<UWidget> LevelsPage;
	UPROPERTY(Transient) TObjectPtr<UWidget> EndlessPage;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> DetailTitle;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> DetailFacts;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> DetailHint;
	UPROPERTY(Transient) TObjectPtr<UWidget> GoalRow;
	UPROPERTY(Transient) TArray<TObjectPtr<UImage>> GoalStars;
	UPROPERTY(Transient) TArray<TObjectPtr<UTextBlock>> GoalTexts;
	UPROPERTY(Transient) TObjectPtr<UVerticalBox> DetailMissions;
	UPROPERTY(Transient) TObjectPtr<UGameButton> PlayButton;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> PlayText;
	UPROPERTY(Transient) TObjectPtr<UScrollBox> LevelList;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> EndlessTitle;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> EndlessHint;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> EndlessBest;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> EndlessNext;
	UPROPERTY(Transient) TObjectPtr<UProgressBar> EndlessBar;
};

/** Browsing, unlocking and choosing machines and skins, in the workshop that ADrillMachine shows around the machine. */
UCLASS()
class ROADCRASH_API UGarageScreen : public UGameScreen
{
	GENERATED_BODY()

public:
	virtual void Refresh() override;
	virtual void OnShown() override;
	virtual void OnHidden() override;

protected:
	virtual UWidget* Build(const FScreenBuilder& B) override;
	virtual void NativeTick(const FGeometry& Geometry, float DeltaSeconds) override;

private:
	void Browse(int32 Direction);
	void PickSkin(int32 Index);
	void Act();
	const UMachineDefinition* Machine() const;
	UWidget* BuildCard(const FScreenBuilder& B);
	UWidget* BuildSkin(const FScreenBuilder& B, int32 Number);

	int32 Index = 0;
	int32 Skin = 0;
	/** Seconds since something was unlocked. */
	float SinceUnlock = 100.f;

	/** What changes on the plate of one skin. */
	struct FSkinPlate
	{
		UGameButton* Button = nullptr;
		UBorder* Paint = nullptr;
		UBorder* SecondPaint = nullptr;
		UTextBlock* Name = nullptr;
		UTextBlock* State = nullptr;
		UImage* Crown = nullptr;
	};
	TArray<FSkinPlate> Skins;

	UPROPERTY(Transient) TObjectPtr<UTextBlock> NameText;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> MottoText;
	UPROPERTY(Transient) TObjectPtr<UWidget> LockPlate;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> LockText;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> UnlockedText;
	UPROPERTY(Transient) TArray<TObjectPtr<UImage>> Dots;
	UPROPERTY(Transient) TArray<TObjectPtr<UProgressBar>> Bars;
	UPROPERTY(Transient) TArray<TObjectPtr<UTextBlock>> Values;
	UPROPERTY(Transient) TObjectPtr<UGameButton> ActButton;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> ActText;
	UPROPERTY(Transient) TObjectPtr<UImage> ActIcon;
};

UCLASS()
class ROADCRASH_API USettingsScreen : public UGameScreen
{
	GENERATED_BODY()

public:
	virtual void Refresh() override;

protected:
	virtual UWidget* Build(const FScreenBuilder& B) override;

private:
	UPROPERTY(Transient) TArray<TObjectPtr<UGameButton>> QualityButtons;
	UPROPERTY(Transient) TArray<TObjectPtr<UGameButton>> VolumeButtons;
	UPROPERTY(Transient) TArray<TObjectPtr<UGameButton>> MusicButtons;
	UPROPERTY(Transient) TArray<TObjectPtr<UGameButton>> VibrationButtons;
	UPROPERTY(Transient) TArray<TObjectPtr<UGameButton>> TipButtons;
};

UCLASS()
class ROADCRASH_API UCreditsScreen : public UGameScreen
{
	GENERATED_BODY()

protected:
	virtual UWidget* Build(const FScreenBuilder& B) override;
};

UCLASS()
class ROADCRASH_API UPauseScreen : public UGameScreen
{
	GENERATED_BODY()

public:
	virtual void Refresh() override;

protected:
	virtual UWidget* Build(const FScreenBuilder& B) override;

private:
	UPROPERTY(Transient) TObjectPtr<UTextBlock> LevelText;
	UPROPERTY(Transient) TObjectPtr<UVerticalBox> Missions;
};

/** The end of a run. Stars land one after the other, the score counts up, and then come the rewards. */
UCLASS()
class ROADCRASH_API UResultScreen : public UGameScreen
{
	GENERATED_BODY()

public:
	virtual void Refresh() override;
	virtual void OnShown() override;
	virtual float Wait() const override { return ResultWait; }

protected:
	virtual UWidget* Build(const FScreenBuilder& B) override;
	virtual void NativeTick(const FGeometry& Geometry, float DeltaSeconds) override;

private:
	void FillRewards();
	/** Postcard and text of what this run has opened, or what is still missing. */
	void FillNews();
	/** Shows everything as it is at this time after the screen appeared. bSound: moments since the last call are heard. */
	void ShowAt(float Time, bool bSound);

	static constexpr float ResultWait = 1.f;
	float Clock = 0.f;
	float ShownClock = 0.f;
	bool bDone[3] = {};
	bool bEnvironmentOpened = false;
	bool bCrownTip = false;
	bool bFinale = false;

	UPROPERTY(Transient) TObjectPtr<UTextBlock> TitleText;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> LevelText;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> ScoreText;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> BestText;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> FactsText;
	UPROPERTY(Transient) TObjectPtr<UWidget> GoalRow;
	UPROPERTY(Transient) TArray<TObjectPtr<UImage>> GoalStars;
	UPROPERTY(Transient) TArray<TObjectPtr<UTextBlock>> GoalTexts;
	UPROPERTY(Transient) TObjectPtr<UWidget> WayRow;
	UPROPERTY(Transient) TObjectPtr<UProgressBar> WayBar;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> WayText;
	UPROPERTY(Transient) TObjectPtr<UVerticalBox> Rewards;
	UPROPERTY(Transient) TArray<TObjectPtr<UWidget>> RewardRows;
	UPROPERTY(Transient) TObjectPtr<UWidget> NewsBox;
	UPROPERTY(Transient) TObjectPtr<UImage> NewsCard;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> NewsTitle;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> NewsText;
	UPROPERTY(Transient) TObjectPtr<UWidget> NextRow;
	UPROPERTY(Transient) TObjectPtr<UGameButton> AgainButton;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> AgainText;
};

UCLASS()
class ROADCRASH_API ULeaveScreen : public UGameScreen
{
	GENERATED_BODY()

protected:
	virtual UWidget* Build(const FScreenBuilder& B) override;
};
