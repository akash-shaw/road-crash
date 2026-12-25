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

	TWeakObjectPtr<URunScreens> Screens;

protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;
	virtual UWidget* Build(const FScreenBuilder& B) PURE_VIRTUAL(UGameScreen::Build, return nullptr;);

	const UScreenStyle& Style() const;
	ARoadCrashGameMode& Game() const;
	URoadCrashSettings& Settings() const;
	const UCampaign* Campaign() const;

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

protected:
	virtual UWidget* Build(const FScreenBuilder& B) override;

private:
	/** The level that the large button starts: the first one that is open and not finished, or the last one. */
	const ULevelDefinition* NextLevel() const;

	UPROPERTY(Transient) TObjectPtr<UTextBlock> LevelText;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> EndlessText;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> NoticeText;
	UPROPERTY(Transient) TObjectPtr<UWidget> NoticePlate;
};

/** Levels of every environment, and endless mode. */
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
	UWidget* BuildLevel(const FScreenBuilder& B, const ULevelDefinition& Level, int32 Number);

	/** What changes on the plate of one level. */
	struct FPlate
	{
		FName Level;
		UGameButton* Button = nullptr;
		UImage* Stars[3] = {};
		UWidget* StarRow = nullptr;
		UImage* Lock = nullptr;
	};
	TArray<FPlate> Plates;
	FName Selected;

	/** The line above the levels of one environment. */
	struct FHead
	{
		int32 Environment = 0;
		UTextBlock* Name = nullptr;
		UTextBlock* State = nullptr;
	};
	TArray<FHead> Heads;

	/** One road of endless mode: an environment of the campaign, or the journey. */
	struct FRoad
	{
		int32 Where = 0;
		UGameButton* Button = nullptr;
		UTextBlock* Name = nullptr;
		UImage* Lock = nullptr;
	};
	TArray<FRoad> Roads;
	int32 SelectedRoad = 0;
	bool IsRoadOpen(int32 Where) const;
	bool bEndless = false;

	UPROPERTY(Transient) TObjectPtr<UGameButton> LevelsTab;
	UPROPERTY(Transient) TObjectPtr<UGameButton> EndlessTab;
	UPROPERTY(Transient) TObjectPtr<UWidget> LevelsPage;
	UPROPERTY(Transient) TObjectPtr<UWidget> EndlessPage;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> DetailTitle;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> DetailHint;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> DetailBest;
	UPROPERTY(Transient) TObjectPtr<UVerticalBox> DetailMissions;
	UPROPERTY(Transient) TObjectPtr<UGameButton> PlayButton;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> PlayText;
	UPROPERTY(Transient) TObjectPtr<UScrollBox> LevelList;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> EndlessTitle;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> EndlessHint;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> EndlessBest;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> EndlessNext;
};

/** Browsing, unlocking and choosing machines and skins. The machine itself is the one that stands on the road. */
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

private:
	void Browse(int32 Direction);
	void PickSkin(int32 Index);
	void Act();
	const UMachineDefinition* Machine() const;

	int32 Index = 0;
	int32 Skin = 0;

	UPROPERTY(Transient) TObjectPtr<UTextBlock> NameText;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> MottoText;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> SkinText;
	UPROPERTY(Transient) TObjectPtr<UImage> LockImage;
	UPROPERTY(Transient) TArray<TObjectPtr<UProgressBar>> Bars;
	UPROPERTY(Transient) TArray<TObjectPtr<UTextBlock>> Values;
	UPROPERTY(Transient) TArray<TObjectPtr<UGameButton>> SkinButtons;
	UPROPERTY(Transient) TArray<TObjectPtr<UBorder>> SkinPaints;
	UPROPERTY(Transient) TArray<TObjectPtr<UImage>> SkinMarks;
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
	UPROPERTY(Transient) TArray<TObjectPtr<UGameButton>> VibrationButtons;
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

UCLASS()
class ROADCRASH_API UResultScreen : public UGameScreen
{
	GENERATED_BODY()

public:
	virtual void Refresh() override;

protected:
	virtual UWidget* Build(const FScreenBuilder& B) override;

private:
	UPROPERTY(Transient) TObjectPtr<UTextBlock> TitleText;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> LevelText;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> ScoreText;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> BestText;
	UPROPERTY(Transient) TObjectPtr<UTextBlock> FactsText;
	UPROPERTY(Transient) TObjectPtr<UWidget> GoalRow;
	UPROPERTY(Transient) TArray<TObjectPtr<UImage>> GoalStars;
	UPROPERTY(Transient) TArray<TObjectPtr<UTextBlock>> GoalTexts;
	UPROPERTY(Transient) TObjectPtr<UVerticalBox> Rewards;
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
