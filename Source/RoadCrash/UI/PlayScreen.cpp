#include "UI/GameScreens.h"

#include "Components/Border.h"
#include "Components/HorizontalBox.h"
#include "Components/Image.h"
#include "Components/Overlay.h"
#include "Components/ProgressBar.h"
#include "Components/SafeZone.h"
#include "Components/ScrollBox.h"
#include "Components/SizeBox.h"
#include "Components/TextBlock.h"
#include "Components/VerticalBox.h"
#include "Blueprint/WidgetTree.h"
#include "Game/RoadCrashGameMode.h"
#include "Game/RoadCrashSettings.h"
#include "Progress/Campaign.h"
#include "Road/WeatherDefinition.h"
#include "UI/ScreenStyle.h"

#define LOCTEXT_NAMESPACE "GameScreens"

namespace
{
	constexpr float ScreenWidth = 992.f;      // between the edges of a 1080 wide screen
	/** A postcard of something that is still locked. */
	const FLinearColor Unlit(0.20f, 0.23f, 0.33f, 1.f);
	const FName JourneyCard(TEXT("Journey"));
}

bool UPlayScreen::bEndlessFirst = false;

UWidget* UPlayScreen::Build(const FScreenBuilder& B)
{
	UOverlay* Root = B.Layers();
	B.Add(Root, B.Backdrop());
	USafeZone* Safe = B.Tree.ConstructWidget<USafeZone>();
	Safe->SetVisibility(ESlateVisibility::SelfHitTestInvisible);
	B.Add(Root, Safe);
	UVerticalBox* Rows = B.Column();
	Safe->AddChild(B.Plate(Rows, FLinearColor::Transparent, FMargin(UScreenStyle::Edge, 36.f, UScreenStyle::Edge, 60.f), 0.f));

	B.Add(Rows, BuildHeader(B, LOCTEXT("Drive", "DRIVE"), true));
	UHorizontalBox* Tabs = B.Row();
	LevelsTab = B.Button(TEXT("Flag"), LOCTEXT("Levels", "LEVELS"), 34, B.Style.Teal, [this] { ShowTab(false); });
	EndlessTab = B.Button(TEXT("Endless"), LOCTEXT("Endless", "ENDLESS"), 34, B.Style.Slate, [this] { ShowTab(true); });
	B.Add(Tabs, B.Sized(LevelsTab, 0.f, 128.f), 0.f, true);
	B.Add(Tabs, B.Sized(EndlessTab, 0.f, 128.f), UScreenStyle::Gap, true);
	B.Add(Rows, Tabs, 26.f);

	UOverlay* Pages = B.Layers();
	B.Add(Rows, Pages, 24.f, HAlign_Fill, true);
	LevelsPage = BuildLevelsPage(B);
	B.Add(Pages, LevelsPage);
	EndlessPage = BuildEndlessPage(B);
	B.Add(Pages, EndlessPage);

	UTextBlock* Label = nullptr;
	PlayButton = B.Button(TEXT("PlayDark"), FText::GetEmpty(), 56, B.Style.Yellow, [this]
	{
		if (bEndless) { Game().StartEndless(SelectedRoad); }
		else { Game().StartLevel(Selected); }
	}, &Label);
	PlayText = Label;
	B.Add(Rows, B.Sized(PlayButton, 0.f, 176.f), 24.f);
	return Root;
}

UWidget* UPlayScreen::BuildLevelsPage(const FScreenBuilder& B)
{
	UVerticalBox* Page = B.Column();
	LevelList = B.Tree.ConstructWidget<UScrollBox>();
	LevelList->SetScrollBarVisibility(ESlateVisibility::Collapsed);
	const UCampaign* All = Campaign();
	int32 Number = 1;   // counts on through all environments
	for (int32 Index = 0; All && Index < All->Environments.Num(); ++Index)
	{
		if (All->Environments[Index].Levels.IsEmpty()) { continue; }
		LevelList->AddChild(BuildEnvironment(B, Index, Number));
		Number += All->Environments[Index].Levels.Num();
	}
	B.Add(Page, LevelList, 0.f, HAlign_Fill, true);

	UVerticalBox* Detail = B.Column();
	UHorizontalBox* Head = B.Row();
	DetailTitle = B.Title(FText::GetEmpty(), 38, B.Style.Yellow);
	DetailFacts = B.Text(FText::GetEmpty(), 33, B.Style.Faded);
	B.Add(Head, DetailTitle, 0.f, true);
	B.Add(Head, DetailFacts, 16.f);
	B.Add(Detail, Head);
	DetailHint = B.Paragraph(FText::GetEmpty(), 32, B.Style.Paper, 880.f);
	B.Add(Detail, DetailHint, 0.f);
	UHorizontalBox* Goals = B.Row();
	for (int32 Goal = 0; Goal < 3; ++Goal)
	{
		UHorizontalBox* One = B.Row();
		GoalStars.Add(B.Icon(TEXT("Star"), 48.f));
		GoalTexts.Add(B.Text(FText::GetEmpty(), 34, B.Style.Paper));
		B.Add(One, GoalStars.Last());
		B.Add(One, GoalTexts.Last(), 10.f);
		B.Add(Goals, One, Goal == 0 ? 0.f : 22.f);
	}
	GoalRow = Goals;
	B.Add(Detail, Goals, 12.f);
	DetailMissions = B.Column();
	B.Add(Detail, DetailMissions, 10.f);
	B.Add(Page, B.Plate(Detail, B.Style.Ink, FMargin(32.f, 22.f, 32.f, 26.f)), 20.f);
	return Page;
}

UWidget* UPlayScreen::BuildEnvironment(const FScreenBuilder& B, int32 Index, int32 FirstNumber)
{
	const FCampaignEnvironment& Environment = Campaign()->Environments[Index];
	UVerticalBox* Group = B.Column();
	FHead& Head = Heads.AddDefaulted_GetRef();
	Head.Environment = Index;

	UOverlay* Card = B.Layers();
	Head.Card = B.Photo(B.Style.Postcards.FindRef(Environment.Id), FVector2D(ScreenWidth, 290.0));
	B.Add(Card, Head.Card);
	B.Add(Card, B.Title(Environment.Name.ToUpper(), 50, B.Style.Paper, 9), HAlign_Left, VAlign_Bottom, FMargin(30.f, 0.f, 0.f, 16.f));
	UHorizontalBox* Count = B.Row();
	Head.Stars = B.Title(FText::GetEmpty(), 27, B.Style.Paper);
	B.Add(Count, B.Icon(TEXT("Star"), 46.f));
	B.Add(Count, Head.Stars, 8.f);
	Head.StarPlate = B.Plate(Count, B.Style.Ink, FMargin(16.f, 6.f, 20.f, 6.f), 14.f);
	B.Add(Card, Head.StarPlate, HAlign_Right, VAlign_Top, FMargin(0.f, 22.f, 22.f, 0.f));
	UHorizontalBox* Closed = B.Row();
	Head.LockText = B.Paragraph(FText::GetEmpty(), 32, B.Style.Paper, 760.f);
	B.Add(Closed, B.Icon(TEXT("Lock"), 72.f));
	B.Add(Closed, Head.LockText, 18.f);
	Head.LockRow = Closed;
	B.Add(Card, Closed, HAlign_Left, VAlign_Top, FMargin(28.f, 28.f, 0.f, 0.f));
	B.Add(Group, Card, Index == 0 ? 0.f : 46.f);

	// The five levels stand along a piece of road.
	UOverlay* Road = B.Layers();
	B.Add(Road, B.Sized(B.Tiled(B.Style.RoadStrip, FVector2D(192.0, 96.0), false), 0.f, 96.f), HAlign_Fill, VAlign_Center);
	UHorizontalBox* Row = B.Row();
	for (int32 Level = 0; Level < Environment.Levels.Num(); ++Level)
	{
		B.Add(Row, BuildLevel(B, *Environment.Levels[Level], FirstNumber + Level), Level == 0 ? 0.f : 20.f, true);
	}
	B.Add(Road, Row);
	B.Add(Group, Road, 18.f);
	return Group;
}

UWidget* UPlayScreen::BuildLevel(const FScreenBuilder& B, const ULevelDefinition& Level, int32 Number)
{
	FPlate& Plate = Plates.AddDefaulted_GetRef();
	Plate.Level = Level.Id;
	UVerticalBox* Lines = B.Column();
	Plate.Number = B.Title(FText::AsNumber(Number), 54, B.Style.Paper);
	B.Add(Lines, Plate.Number, 0.f, HAlign_Center);
	UOverlay* Under = B.Layers();
	UHorizontalBox* Stars = B.Row();
	for (UImage*& Star : Plate.Stars)
	{
		Star = B.Icon(TEXT("Star"), 40.f);
		B.Add(Stars, Star);
	}
	Plate.StarRow = Stars;
	Plate.Lock = B.Icon(TEXT("Lock"), 48.f);
	B.Add(Under, Stars, HAlign_Center, VAlign_Center);
	B.Add(Under, Plate.Lock, HAlign_Center, VAlign_Center);
	B.Add(Lines, Under, 0.f, HAlign_Center);
	Plate.Button = B.Button(Lines, B.Style.Slate, [this, Id = Level.Id] { Select(Id); });
	Plate.Button->SetTouchMethod(EButtonTouchMethod::PreciseTap);   // a finger that moves scrolls the list instead
	return B.Sized(Plate.Button, 0.f, 182.f);
}

UWidget* UPlayScreen::BuildRoad(const FScreenBuilder& B, int32 Where, FName Card, const FText& Name, FVector2D Size)
{
	FRoad& Road = Roads.AddDefaulted_GetRef();
	Road.Where = Where;
	UOverlay* Face = B.Layers();
	Road.Card = B.Photo(B.Style.Postcards.FindRef(Card), Size, 14.f);
	Road.Lock = B.Icon(TEXT("Lock"), 78.f);
	B.Add(Face, Road.Card);
	B.Add(Face, B.Title(Name, Size.X > 600.0 ? 46 : 34, B.Style.Paper, 8), HAlign_Left, VAlign_Bottom, FMargin(22.f, 0.f, 0.f, 10.f));
	B.Add(Face, Road.Lock, HAlign_Right, VAlign_Top, FMargin(0.f, 14.f, 14.f, 0.f));
	Road.Button = B.Button(Face, B.Style.Slate, [this, Where] { SelectRoad(Where); }, 9.f);
	Road.Button->SetTouchMethod(EButtonTouchMethod::PreciseTap);
	return B.Sized(Road.Button, 0.f, Size.Y);
}

UWidget* UPlayScreen::BuildEndlessPage(const FScreenBuilder& B)
{
	UVerticalBox* Page = B.Column();
	UScrollBox* List = B.Tree.ConstructWidget<UScrollBox>();
	List->SetScrollBarVisibility(ESlateVisibility::Collapsed);
	List->AddChild(BuildRoad(B, ARoadCrashGameMode::JourneyPlace, JourneyCard, LOCTEXT("Journey", "JOURNEY"), FVector2D(ScreenWidth, 250.0)));
	const UCampaign* All = Campaign();
	UHorizontalBox* Pair = nullptr;
	for (int32 Index = 0; All && Index < All->Environments.Num(); ++Index)
	{
		const FCampaignEnvironment& Environment = All->Environments[Index];
		if (Environment.Levels.IsEmpty()) { continue; }
		const bool bAlone = !Pair && Index == All->Environments.Num() - 1;   // the last of an odd number takes the whole row
		UWidget* Road = BuildRoad(B, Index, Environment.Id, Environment.Name.ToUpper(), FVector2D(bAlone ? ScreenWidth : 486.0, 226.0));
		if (!Pair)
		{
			Pair = B.Row();
			B.Add(Pair, Road, 0.f, true);
			UVerticalBox* Space = B.Column();
			B.Add(Space, Pair, 18.f);
			List->AddChild(Space);
		}
		else
		{
			B.Add(Pair, Road, 20.f, true);
			Pair = nullptr;
		}
	}
	B.Add(Page, List, 0.f, HAlign_Fill, true);

	UVerticalBox* About = B.Column();
	EndlessTitle = B.Title(FText::GetEmpty(), 38, B.Style.Yellow);
	EndlessHint = B.Paragraph(FText::GetEmpty(), 32, B.Style.Paper, 880.f);
	EndlessBest = B.Text(FText::GetEmpty(), 34, B.Style.Paper);
	EndlessNext = B.Text(FText::GetEmpty(), 34, B.Style.Faded);
	EndlessBar = B.Bar(B.Style.Yellow);
	B.Add(About, EndlessTitle);
	B.Add(About, EndlessHint, 0.f);
	UHorizontalBox* Records = B.Row();
	B.Add(Records, EndlessBest, 0.f, true);
	B.Add(Records, B.Icon(TEXT("Crown"), 48.f), 12.f);
	B.Add(Records, EndlessNext, 10.f);
	B.Add(About, Records, 10.f);
	B.Add(About, B.Sized(EndlessBar, 0.f, 26.f), 8.f);
	B.Add(Page, B.Plate(About, B.Style.Ink, FMargin(32.f, 22.f, 32.f, 28.f)), 20.f);
	return Page;
}

void UPlayScreen::OnShown()
{
	bEndless = bEndlessFirst;
	const UCampaign* All = Campaign();
	const FPlayerProgress& Progress = Settings().GetProgress();
	if (!All) { return; }
	// The newest level that is open is usually the one the player came for.
	Selected = NAME_None;
	const FPlate* Shown = nullptr;
	for (const FPlate& Plate : Plates)
	{
		if (Selected.IsNone() || (Progress.IsLevelOpen(*All, Plate.Level) && Progress.GetLevel(Selected).IsFinished()))
		{
			Selected = Plate.Level;
			Shown = &Plate;
		}
	}
	if (Shown) { LevelList->ScrollWidgetIntoView(Shown->Button, false, EDescendantScrollDestination::Center); }
	SelectedRoad = Game().GetEndlessPlace();
	if (!IsRoadOpen(SelectedRoad)) { SelectedRoad = 0; }
}

bool UPlayScreen::IsRoadOpen(int32 Where) const
{
	const UCampaign* All = Campaign();
	const TArray<int32> Open = All ? Settings().GetProgress().OpenEnvironments(*All) : TArray<int32>();
	return Where == ARoadCrashGameMode::JourneyPlace ? Open.Num() > 1 : Open.Contains(Where);
}

void UPlayScreen::SelectRoad(int32 Where)
{
	SelectedRoad = Where;
	Refresh();
}

void UPlayScreen::ShowTab(bool bInEndless)
{
	bEndless = bInEndless;
	Refresh();
}

void UPlayScreen::Select(FName Level)
{
	Selected = Level;
	Refresh();
}

void UPlayScreen::Refresh()
{
	RefreshPurse();
	const UCampaign* All = Campaign();
	if (!All) { return; }
	const int32 Where = bEndless ? FMath::Max(0, SelectedRoad) : All->EnvironmentOf(Selected);
	if (Settings().GetProgress().IsEnvironmentOpen(*All, Where)) { Game().Preload(Where); }
	LevelsTab->SetColor(bEndless ? Style().Slate : Style().Teal);
	EndlessTab->SetColor(bEndless ? Style().Teal : Style().Slate);
	LevelsPage->SetVisibility(FScreenBuilder::ShownIf(!bEndless));
	EndlessPage->SetVisibility(FScreenBuilder::ShownIf(bEndless));
	if (bEndless) { RefreshEndless(*All); }
	else { RefreshLevels(*All); }
}

void UPlayScreen::RefreshEndless(const UCampaign& All)
{
	const FPlayerProgress& Progress = Settings().GetProgress();
	const bool bJourney = SelectedRoad == ARoadCrashGameMode::JourneyPlace;
	const bool bRoadOpen = IsRoadOpen(SelectedRoad);
	for (const FRoad& Road : Roads)
	{
		const bool bOpen = IsRoadOpen(Road.Where);
		Road.Button->SetColor(Road.Where == SelectedRoad ? Style().Teal : bOpen ? Style().Slate : Style().Locked);
		Road.Card->SetColorAndOpacity(bOpen ? FLinearColor::White : Unlit);
		Road.Lock->SetVisibility(FScreenBuilder::ShownIf(!bOpen));
	}
	EndlessTitle->SetText(bJourney ? LOCTEXT("Journey", "JOURNEY") : All.Environments.IsValidIndex(SelectedRoad) ? All.Environments[SelectedRoad].Name.ToUpper() : FText::GetEmpty());
	EndlessHint->SetText(bJourney ? (bRoadOpen ? LOCTEXT("JourneyText", "One endless road through every environment you have opened, with a tunnel between them.")
			: LOCTEXT("JourneyLocked", "Open a second environment in the levels first."))
		: bRoadOpen ? LOCTEXT("EndlessText", "Faster and faster until the machine breaks down. The weather changes with every run.")
		: LOCTEXT("RoadLocked", "Open this environment in the levels first."));
	const int32 Best = Settings().GetBestEndlessScore(bJourney);
	EndlessBest->SetText(Best > 0 ? FText::Format(LOCTEXT("EndlessBest", "Best score {0}"), Best) : LOCTEXT("NoBest", "No best score yet"));
	int32 Next = 1;
	while (Next <= All.EndlessCrowns && Progress.Rewards.Contains(FName(*FString::Printf(TEXT("Endless.%d"), Next)))) { ++Next; }
	const bool bMore = Next <= All.EndlessCrowns;
	EndlessNext->SetText(bMore ? FText::Format(LOCTEXT("NextCrown", "next at {0} m"), Next * All.EndlessRecordMetres) : LOCTEXT("AllCrowns", "all yours"));
	// How far the best run came on the way from the last crown to the next.
	EndlessBar->SetPercent(bMore ? FMath::Clamp(static_cast<float>(Progress.BestEndlessMetres - (Next - 1) * All.EndlessRecordMetres) / All.EndlessRecordMetres, 0.f, 1.f) : 1.f);
	PlayText->SetText(bRoadOpen ? LOCTEXT("Play", "PLAY") : LOCTEXT("LockedShort", "LOCKED"));
	PlayText->SetColorAndOpacity(bRoadOpen ? Style().Ink : Style().Faded);
	PlayButton->SetAvailable(bRoadOpen);
}

void UPlayScreen::RefreshLevels(const UCampaign& All)
{
	const FPlayerProgress& Progress = Settings().GetProgress();
	for (const FPlate& Plate : Plates)
	{
		const bool bOpen = Progress.IsLevelOpen(All, Plate.Level);
		const FLevelRecord Record = Progress.GetLevel(Plate.Level);
		const bool bNext = bOpen && !Record.IsFinished();
		const bool bChosen = Plate.Level == Selected;
		Plate.Button->SetColor(bChosen ? Style().Teal : bNext ? Style().Yellow : bOpen ? Style().Slate : Style().Locked);
		Plate.Number->SetColorAndOpacity(FSlateColor(bChosen ? Style().Paper : bNext ? Style().Ink : bOpen ? Style().Paper : Style().Faded));
		Plate.StarRow->SetVisibility(FScreenBuilder::ShownIf(bOpen));
		Plate.Lock->SetVisibility(FScreenBuilder::ShownIf(!bOpen));
		for (int32 Star = 0; Star < 3; ++Star) { Plate.Stars[Star]->SetColorAndOpacity(Star < Record.Stars() ? FLinearColor::White : Style().Dim); }
	}
	for (const FHead& Head : Heads)
	{
		const FCampaignEnvironment& Environment = All.Environments[Head.Environment];
		const bool bOpen = Progress.IsEnvironmentOpen(All, Head.Environment);
		Head.Card->SetColorAndOpacity(bOpen ? FLinearColor::White : Unlit);
		Head.StarPlate->SetVisibility(FScreenBuilder::ShownIf(bOpen));
		Head.LockRow->SetVisibility(FScreenBuilder::ShownIf(!bOpen));
		Head.Stars->SetText(FText::Format(LOCTEXT("StarsHere", "{0} / {1}"), Progress.StarsIn(All, Head.Environment), 3 * Environment.Levels.Num()));
		if (!bOpen)
		{
			Head.LockText->SetText(FText::Format(LOCTEXT("StarsToOpen", "Finish {0} with {1} stars or more"), All.Environments[Head.Environment - 1].Name, All.StarsToGoOn));
		}
	}

	const ULevelDefinition* Level = All.FindLevel(Selected);
	if (!Level) { return; }
	const bool bOpen = Progress.IsLevelOpen(All, Selected);
	const FLevelRecord Record = Progress.GetLevel(Selected);
	const int32 Environment = All.EnvironmentOf(Selected);
	DetailTitle->SetText(FText::Format(LOCTEXT("NumberName", "{0}  {1}"), All.NumberOf(Selected), Level->Name.ToUpper()));
	DetailFacts->SetText(Record.BestScore > 0 ? FText::Format(LOCTEXT("BestScore", "Best {0}"), Record.BestScore)
		: FText::Format(LOCTEXT("Facts", "{0} m   {1}"), FMath::RoundToInt32(Level->LengthMetres), Level->Weather ? Level->Weather->Name : FText::GetEmpty()));
	DetailHint->SetText(bOpen ? Level->Hint : Progress.IsEnvironmentOpen(All, Environment) || Environment == 0 ? LOCTEXT("Locked", "Finish the level before this one to open it.")
		: FText::Format(LOCTEXT("LockedPlace", "Finish the last level of {0} and collect {1} stars there to open {2}."),
			All.Environments[Environment - 1].Name, All.StarsToGoOn, All.Environments[Environment].Name));
	const FText Names[] = {LOCTEXT("GoalFinish", "Finish"), FText::Format(LOCTEXT("GoalHealth", "{0} health left"), FText::AsPercent(All.HealthGoal)),
		FText::Format(LOCTEXT("GoalCollect", "{0} of the stars"), FText::AsPercent(All.StarGoal))};
	for (int32 Goal = 0; Goal < 3; ++Goal)
	{
		GoalStars[Goal]->SetColorAndOpacity((Record.Goals >> Goal) & 1 ? FLinearColor::White : Style().Slate);
		GoalTexts[Goal]->SetText(Names[Goal]);
	}
	FillMissions(DetailMissions, Level, false, 600.f);
	PlayText->SetText(bOpen ? LOCTEXT("Play", "PLAY") : LOCTEXT("LockedShort", "LOCKED"));
	PlayText->SetColorAndOpacity(bOpen ? Style().Ink : Style().Faded);
	PlayButton->SetAvailable(bOpen);
}

#undef LOCTEXT_NAMESPACE
