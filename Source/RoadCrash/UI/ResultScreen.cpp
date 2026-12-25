#include "UI/GameScreens.h"

#include "Blueprint/WidgetTree.h"
#include "Components/Border.h"
#include "Components/HorizontalBox.h"
#include "Components/Image.h"
#include "Components/Overlay.h"
#include "Components/ProgressBar.h"
#include "Components/SizeBox.h"
#include "Components/TextBlock.h"
#include "Components/VerticalBox.h"
#include "Game/RoadCrashGameMode.h"
#include "Game/RoadCrashSettings.h"
#include "Progress/Campaign.h"
#include "Progress/Tips.h"
#include "UI/ScreenStyle.h"

#define LOCTEXT_NAMESPACE "GameScreens"

namespace
{
	// When things happen after the card has arrived, in seconds
	constexpr float FirstStar = 0.35f;
	constexpr float StarGap = 0.38f;
	constexpr float CountStart = 0.3f;
	constexpr float CountTime = 1.1f;
	constexpr float Ticks = 14.f;           // while the score counts up
	constexpr float FirstReward = 1.65f;
	constexpr float RewardGap = 0.28f;
	bool Passed(float Before, float Now, float Moment) { return Before < Moment && Now >= Moment; }
}

UWidget* UResultScreen::Build(const FScreenBuilder& B)
{
	UVerticalBox* Content = B.Column();
	LevelText = B.Text(FText::GetEmpty(), 36, B.Style.Faded);
	B.Add(Content, LevelText, 0.f, HAlign_Center);
	TitleText = B.Title(FText::GetEmpty(), 62, B.Style.Yellow);
	B.Add(Content, TitleText, -6.f, HAlign_Center);

	UHorizontalBox* Goals = B.Row();
	for (int32 Place = 0; Place < 3; ++Place)
	{
		UVerticalBox* One = B.Column();
		const float Size = Place == 1 ? 200.f : 156.f;
		// The empty place of the star stays under it.
		UOverlay* Star = B.Layers();
		B.Add(Star, B.Icon(TEXT("Star"), Size, B.Style.Dim), HAlign_Center, VAlign_Center);
		GoalStars.Add(B.Icon(TEXT("Star"), Size));
		B.Add(Star, GoalStars.Last(), HAlign_Center, VAlign_Center);
		B.Add(One, Star, Place == 1 ? 0.f : 44.f, HAlign_Center);
		GoalTexts.Add(B.Text(FText::GetEmpty(), 34, B.Style.Paper));
		B.Add(One, GoalTexts.Last(), 0.f, HAlign_Center);
		B.Add(Goals, One, 0.f, true);
	}
	GoalRow = Goals;
	B.Add(Content, Goals, 6.f);

	UVerticalBox* Way = B.Column();
	UHorizontalBox* Line = B.Row();
	WayBar = B.Bar(B.Style.Orange);
	B.Add(Line, B.Sized(WayBar, 0.f, 36.f), 0.f, true);
	B.Add(Line, B.Icon(TEXT("Flag"), 60.f), 12.f);
	B.Add(Way, Line);
	WayText = B.Text(FText::GetEmpty(), 34, B.Style.Paper);
	B.Add(Way, WayText, 2.f, HAlign_Center);
	WayRow = Way;
	B.Add(Content, Way, 22.f);

	ScoreText = B.Title(FText::GetEmpty(), 92, B.Style.Paper);
	B.Add(Content, ScoreText, 8.f, HAlign_Center);
	BestText = B.Title(FText::GetEmpty(), 32, B.Style.Yellow);
	B.Add(Content, BestText, -10.f, HAlign_Center);
	FactsText = B.Text(FText::GetEmpty(), 34, B.Style.Faded);
	B.Add(Content, FactsText, 4.f, HAlign_Center);
	Rewards = B.Column();
	B.Add(Content, Rewards, 14.f);

	UOverlay* News = B.Layers();
	NewsCard = B.Photo(nullptr, FVector2D(818.0, 200.0));
	B.Add(News, B.Sized(NewsCard, 0.f, 200.f));
	UVerticalBox* Lines = B.Column();
	NewsTitle = B.Title(FText::GetEmpty(), 42, B.Style.Yellow, 8);
	NewsText = B.Paragraph(FText::GetEmpty(), 33, B.Style.Paper, 760.f);
	B.Add(Lines, NewsTitle);
	B.Add(Lines, NewsText);
	B.Add(News, B.Plate(Lines, FLinearColor(B.Style.Ink.R, B.Style.Ink.G, B.Style.Ink.B, 0.72f), FMargin(20.f, 6.f, 20.f, 10.f), 10.f), HAlign_Left, VAlign_Bottom, FMargin(14.f));   // reads on any picture
	NewsBox = News;
	B.Add(Content, News, 18.f);

	NextRow = B.Sized(B.Button(TEXT("PlayDark"), LOCTEXT("Next", "NEXT LEVEL"), 48, B.Style.Yellow, [this]
	{
		const ULevelDefinition* Next = Game().GetLevel() ? Campaign()->LevelAfter(Game().GetLevel()->Id) : nullptr;
		if (Next) { Game().StartLevel(Next->Id); }
	}), 0.f, 172.f);
	B.Add(Content, NextRow, 24.f);
	UHorizontalBox* Row = B.Row();
	UTextBlock* Label = nullptr;
	AgainButton = B.Button(NAME_None, FText::GetEmpty(), 36, B.Style.Slate, [this] { Game().RestartRun(); }, &Label);
	AgainText = Label;
	B.Add(Row, B.Sized(AgainButton, 0.f, UScreenStyle::ButtonHeight), 0.f, true);
	UGameButton* Leave = B.Button(NAME_None, LOCTEXT("Menu", "MENU"), 36, B.Style.Slate, [this] { Game().ReturnToMenu(); });
	Leave->SetSound(B.Style.BackSound);
	B.Add(Row, B.Sized(Leave, 0.f, UScreenStyle::ButtonHeight), 18.f, true);
	B.Add(Content, Row, 18.f);
	return BuildCard(B, Content);
}

void UResultScreen::OnShown()
{
	Clock = ShownClock = -Wait();
	bCrownTip = false;
}

void UResultScreen::Refresh()
{
	const FRunSummary Run = Game().GetSummary();
	const FRunRewards& Earned = Game().GetRewards();
	const ULevelDefinition* Level = Game().GetLevel();
	const UCampaign* All = Campaign();
	const ULevelDefinition* Next = Level && All ? All->LevelAfter(Level->Id) : nullptr;
	bFinale = Run.bCompleted && Level && All && !Next;
	TitleText->SetText(bFinale ? LOCTEXT("Finale", "THE ROAD IS YOURS!") : Run.bCompleted ? LOCTEXT("Completed", "ROAD CLEARED!") : LOCTEXT("Failed", "BROKEN DOWN"));
	FSlateFontInfo Letters = TitleText->GetFont();
	Letters.Size = bFinale ? 48 : 62;   // the last title is the longest
	TitleText->SetFont(Letters);
	TitleText->SetColorAndOpacity(FSlateColor(Run.bCompleted ? Style().Yellow : Style().Orange));
	LevelText->SetText(Level && All ? FText::Format(LOCTEXT("NumberAndName", "Level {0}   {1}"), All->NumberOf(Level->Id), Level->Name)
		: Game().GetJourney().IsOn() ? LOCTEXT("JourneyRun", "Journey") : LOCTEXT("EndlessRun", "Endless"));

	GoalRow->SetVisibility(FScreenBuilder::ShownIf(Run.bCompleted && All));
	WayRow->SetVisibility(FScreenBuilder::ShownIf(!Run.bCompleted && Level));
	if (All)
	{
		const uint8 Goals = All->GoalsOf(Run);
		const FText Names[] = {LOCTEXT("GoalFinish", "Finish"), FText::Format(LOCTEXT("GoalHealth", "{0} health left"), FText::AsPercent(Run.HealthFraction)),
			FText::Format(LOCTEXT("GoalStars", "{0} of {1} stars"), Run.Stars, All->StarsNeeded(Run.StarsInLevel))};
		for (int32 Place = 0; Place < 3; ++Place)
		{
			bDone[Place] = Run.bCompleted && (Goals >> Place) & 1;
			GoalTexts[Place]->SetText(Names[Place]);
			GoalTexts[Place]->SetColorAndOpacity(FSlateColor(bDone[Place] ? Style().Paper : Style().Faded));
		}
	}
	if (Level)
	{
		WayText->SetText(FText::Format(LOCTEXT("StillToGo", "{0} m to the finish"), FMath::Max(0, FMath::CeilToInt32(Level->LengthMetres) - Run.Metres)));
	}
	const int32 Best = Level ? Settings().GetProgress().GetLevel(Level->Id).BestScore : Settings().GetBestEndlessScore(Game().GetJourney().IsOn());
	BestText->SetText(Earned.bNewBest ? LOCTEXT("NewBest", "NEW BEST!") : FText::Format(LOCTEXT("Best", "BEST {0}"), Best));
	BestText->SetColorAndOpacity(FSlateColor(Earned.bNewBest ? Style().Yellow : Style().Faded));
	FactsText->SetText(FText::Format(LOCTEXT("ResultFacts", "{0} m    {1} {1}|plural(one=star,other=stars)    {2}"), Run.Metres, Run.Stars,
		Run.Hits == 0 ? LOCTEXT("NoHits", "no hits") : FText::Format(LOCTEXT("Hits", "{0} {0}|plural(one=hit,other=hits)"), Run.Hits)));

	FillRewards();
	FillNews();
	const bool bNext = Run.bCompleted && Next && Settings().GetProgress().IsLevelOpen(*All, Next->Id);
	NextRow->SetVisibility(FScreenBuilder::ShownIf(bNext));
	AgainText->SetText(Run.bCompleted ? LOCTEXT("Again", "AGAIN") : LOCTEXT("TryAgain", "TRY AGAIN"));
	AgainButton->SetColor(bNext || bFinale ? Style().Slate : Style().Yellow);
	AgainText->SetColorAndOpacity(FSlateColor(bNext || bFinale ? Style().Paper : Style().Ink));
	ShowAt(Clock, false);
}

void UResultScreen::FillRewards()
{
	Rewards->ClearChildren();
	RewardRows.Reset();
	const FScreenBuilder B{*WidgetTree, Style()};
	for (const FRewardLine& Line : Game().GetRewards().Lines)
	{
		UHorizontalBox* Row = B.Row();
		B.Add(Row, B.Icon(TEXT("Check"), 46.f));
		B.Add(Row, B.Text(Line.Text, 34, Style().Paper), 14.f, true);
		B.Add(Row, B.Title(FText::Format(LOCTEXT("Plus", "+{0}"), Line.Crowns), 32, Style().Yellow));
		B.Add(Row, B.Icon(TEXT("Crown"), 54.f), 8.f);
		B.Add(Rewards, Row, 2.f);
		RewardRows.Add(Row);
	}
}

void UResultScreen::FillNews()
{
	const UCampaign* All = Campaign();
	const ULevelDefinition* Level = Game().GetLevel();
	const FPlayerProgress& Progress = Settings().GetProgress();
	FName Card;
	FText Title;
	FText Text;
	bEnvironmentOpened = false;
	if (All && Level && Game().GetSummary().bCompleted)
	{
		const int32 Here = All->EnvironmentOf(Level->Id);
		const int32 Opened = All->EnvironmentOf(Game().GetRewards().OpenedLevel);
		if (bFinale)
		{
			Card = TEXT("Journey");
			Title = LOCTEXT("FinaleTitle", "EVERY ROAD DRIVEN");
			Text = FText::Format(LOCTEXT("FinaleText", "{0} of {1} stars. Thank you for playing!"), Progress.AllStars(), 3 * All->NumLevels());
		}
		else if (Opened != INDEX_NONE && Opened != Here)
		{
			bEnvironmentOpened = true;
			Card = All->Environments[Opened].Id;
			Title = FText::Format(LOCTEXT("Opened", "{0} IS OPEN!"), All->Environments[Opened].Name.ToUpper());
		}
		else if (All->Environments.IsValidIndex(Here + 1) && Level == All->Environments[Here].Levels.Last() && !Progress.IsEnvironmentOpen(*All, Here + 1))
		{
			Text = FText::Format(LOCTEXT("MoreStars", "{0} more {0}|plural(one=star,other=stars) in {1} will open {2}."), All->StarsToGoOn - Progress.StarsIn(*All, Here),
				All->Environments[Here].Name, All->Environments[Here + 1].Name);
		}
	}
	if (Title.IsEmpty() && Text.IsEmpty() && Game().GetRewards().Crowns() > 0 && (bCrownTip || Settings().WantsTip(FTip::Crowns)))
	{
		Text = FTip::Find(FTip::Crowns)->Text;
		bCrownTip = true;   // this screen is filled in again when the progress changes
		Settings().TipShown(FTip::Crowns);
		Settings().KeepTips();
	}
	NewsBox->SetVisibility(FScreenBuilder::ShownIf(!Title.IsEmpty() || !Text.IsEmpty()));
	NewsCard->GetParent()->SetVisibility(FScreenBuilder::ShownIf(!Card.IsNone()));
	if (!Card.IsNone())
	{
		FSlateBrush Brush = NewsCard->GetBrush();
		Brush.SetResourceObject(Style().Postcards.FindRef(Card));
		NewsCard->SetBrush(Brush);
	}
	NewsTitle->SetText(Title);
	NewsTitle->SetVisibility(FScreenBuilder::ShownIf(!Title.IsEmpty()));
	NewsText->SetText(Text);
	NewsText->SetVisibility(FScreenBuilder::ShownIf(!Text.IsEmpty()));
}

void UResultScreen::NativeTick(const FGeometry& Geometry, float DeltaSeconds)
{
	Super::NativeTick(Geometry, DeltaSeconds);
	const float End = FirstReward + RewardGap * (RewardRows.Num() + 2) + 1.f;
	if (Clock < End)
	{
		Clock += FMath::Min(DeltaSeconds, 0.05f);
		ShowAt(Clock, true);
	}
}

void UResultScreen::ShowAt(float Time, bool bSound)
{
	const float Before = ShownClock;
	ShownClock = Time;
	const FRunSummary Run = Game().GetSummary();
	TitleText->SetRenderScale(FVector2D(Landing(Time, 1.4f)));
	for (int32 Place = 0; Place < 3; ++Place)
	{
		const float Moment = FirstStar + StarGap * Place;
		const bool bThere = bDone[Place] && Time >= Moment - 0.16f;
		GoalStars[Place]->SetRenderOpacity(bThere ? 1.f : 0.f);
		if (bThere)
		{
			GoalStars[Place]->SetRenderScale(FVector2D(Landing(Time - Moment + 0.16f, 2.6f)));
		}
		if (bSound && bDone[Place] && Passed(Before, Time, Moment)) { Play(Style().StampSound, 1.f, 1.f + 0.12f * Place); }
	}

	const float Counted = FMath::Clamp((Time - CountStart) / CountTime, 0.f, 1.f);
	const float Part = 1.f - FMath::Square(1.f - Counted);
	ScoreText->SetText(FText::AsNumber(FMath::RoundToInt32(Run.Score * Part)));
	if (WayRow->GetVisibility() != ESlateVisibility::Collapsed) { WayBar->SetPercent(Part * Game().GetRun().GetLevelProgress()); }
	if (bSound && Counted > 0.f && Counted < 1.f && FMath::FloorToInt32(Counted * Ticks) != FMath::FloorToInt32(FMath::Clamp((Before - CountStart) / CountTime, 0.f, 1.f) * Ticks))
	{
		Play(Style().TickSound, 0.6f, 0.9f + 0.3f * Counted);
	}

	const bool bNewBest = Game().GetRewards().bNewBest;
	constexpr float BestAt = CountStart + CountTime;
	BestText->SetRenderOpacity(!bNewBest || Time >= BestAt ? 1.f : 0.f);
	if (bNewBest) { BestText->SetRenderScale(FVector2D(Landing(Time - BestAt, 2.f))); }
	if (bSound && bNewBest && Passed(Before, Time, BestAt)) { Play(Style().NewBestSound, 0.8f); }

	for (int32 Row = 0; Row < RewardRows.Num(); ++Row)
	{
		const float Moment = FirstReward + RewardGap * Row;
		const float Way = FMath::Clamp((Time - Moment) / 0.18f, 0.f, 1.f);
		RewardRows[Row]->SetRenderOpacity(Way);
		RewardRows[Row]->SetRenderTranslation(FVector2D(60.0 * FMath::Square(1.f - Way), 0.0));
		if (bSound && Passed(Before, Time, Moment)) { Play(Style().CrownSound, 0.8f, 1.f + 0.08f * Row); }
	}
	const float NewsAt = FirstReward + RewardGap * RewardRows.Num() + 0.1f;
	const float News = FMath::Clamp((Time - NewsAt) / 0.2f, 0.f, 1.f);
	NewsBox->SetRenderOpacity(News);
	NewsBox->SetRenderScale(FVector2D(0.94f + 0.06f * News));
	if (bSound && bEnvironmentOpened && Passed(Before, Time, NewsAt)) { Play(Style().UnlockSound); }
}

#undef LOCTEXT_NAMESPACE
