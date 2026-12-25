#include "UI/GameScreens.h"

#include "Blueprint/WidgetTree.h"
#include "Brushes/SlateRoundedBoxBrush.h"
#include "Components/Border.h"
#include "Components/HorizontalBox.h"
#include "Components/Image.h"
#include "Components/Overlay.h"
#include "Components/ProgressBar.h"
#include "Components/SafeZone.h"
#include "Components/ScrollBox.h"
#include "Components/SizeBox.h"
#include "Components/Spacer.h"
#include "Components/TextBlock.h"
#include "Components/VerticalBox.h"
#include "Game/RoadCrashGameMode.h"
#include "Game/RoadCrashSettings.h"
#include "Kismet/GameplayStatics.h"
#include "Kismet/KismetSystemLibrary.h"
#include "Player/DrillMachine.h"
#include "Player/MachineDefinition.h"
#include "Progress/Campaign.h"
#include "Road/WeatherDefinition.h"
#include "Run/RunBalance.h"
#include "UI/RunScreens.h"
#include "UI/ScreenStyle.h"

#include UE_INLINE_GENERATED_CPP_BY_NAME(GameScreens)

#define LOCTEXT_NAMESPACE "GameScreens"

namespace
{
	/** Something that is not there yet: a star not earned, a mission not done. */
	const FLinearColor Dim(0.09f, 0.11f, 0.17f, 0.9f);

	ESlateVisibility ShownIf(bool bShown) { return bShown ? ESlateVisibility::SelfHitTestInvisible : ESlateVisibility::Collapsed; }
}

// Shared

const UScreenStyle& UGameScreen::Style() const { return Screens->GetStyle(); }
ARoadCrashGameMode& UGameScreen::Game() const { return *Screens->GetGameMode(); }
URoadCrashSettings& UGameScreen::Settings() const { return *Screens->GetSettings(); }
const UCampaign* UGameScreen::Campaign() const { return Game().GetCampaign(); }

TSharedRef<SWidget> UGameScreen::RebuildWidget()
{
	if (!WidgetTree->RootWidget && Screens.IsValid())
	{
		const FScreenBuilder B{*WidgetTree, Style()};
		WidgetTree->RootWidget = Build(B);
	}
	return Super::RebuildWidget();
}

UWidget* UGameScreen::BuildPurse(const FScreenBuilder& B, bool bStars)
{
	UHorizontalBox* Row = B.Row();
	if (bStars)
	{
		StarsText = B.Title(FText::GetEmpty(), 30, B.Style.Paper);
		B.Add(Row, B.Icon(TEXT("Star"), 58.f));
		B.Add(Row, StarsText, 10.f);
	}
	CrownText = B.Title(FText::GetEmpty(), 30, B.Style.Paper);
	B.Add(Row, B.Icon(TEXT("Crown"), 60.f), bStars ? 30.f : 0.f);
	B.Add(Row, CrownText, 10.f);
	UBorder* Plate = B.Plate(Row, B.Style.Ink, FMargin(24.f, 10.f, 28.f, 10.f), 18.f);
	Plate->SetVisibility(ESlateVisibility::HitTestInvisible);
	return Plate;
}

void UGameScreen::RefreshPurse()
{
	const FPlayerProgress& Progress = Settings().GetProgress();
	if (CrownText) { CrownText->SetText(FText::AsNumber(Progress.GetCrowns())); }
	if (StarsText) { StarsText->SetText(FText::AsNumber(Progress.AllStars())); }
}

UWidget* UGameScreen::BuildHeader(const FScreenBuilder& B, const FText& Title, bool bPurse)
{
	UHorizontalBox* Row = B.Row();
	B.Add(Row, B.Sized(B.Button(TEXT("Back"), FText::GetEmpty(), 42, B.Style.Slate, [this] { Screens->GoBack(); }), 140.f, 136.f));
	B.Add(Row, B.Title(Title, 50, B.Style.Paper, 6), 32.f, true);
	if (bPurse) { B.Add(Row, BuildPurse(B, false)); }
	return Row;
}

UWidget* UGameScreen::BuildCard(const FScreenBuilder& B, UWidget* Content)
{
	UOverlay* Layers = B.Layers();
	UBorder* Shade = B.Plate(nullptr, FLinearColor(B.Style.Ink.R, B.Style.Ink.G, B.Style.Ink.B, 0.62f), FMargin(0.f), 0.f);
	B.Add(Layers, Shade);
	UVerticalBox* Rows = B.Column();
	B.Add(Rows, B.StripeBand(30.f));
	B.Add(Rows, B.Plate(Content, B.Style.Asphalt, FMargin(52.f, 40.f, 52.f, 52.f), 0.f));
	UBorder* Frame = B.Plate(Rows, B.Style.Ink, FMargin(9.f), 14.f);
	USafeZone* Safe = B.Tree.ConstructWidget<USafeZone>();
	Safe->SetVisibility(ESlateVisibility::SelfHitTestInvisible);
	UOverlay* Middle = B.Layers();
	B.Add(Middle, B.Sized(Frame, 940.f, 0.f), HAlign_Center, VAlign_Center);
	Safe->AddChild(Middle);
	B.Add(Layers, Safe);
	return Layers;
}

void UGameScreen::FillMissions(UVerticalBox* Box, const ULevelDefinition* Level, bool bRun, float Width)
{
	Box->ClearChildren();
	const FScreenBuilder B{*WidgetTree, Style()};
	const FRunSummary Summary = Game().GetSummary();
	for (int32 Index = 0; Level && Index < Level->Missions.Num(); ++Index)
	{
		const FMission& Mission = Level->Missions[Index];
		const bool bPaid = Settings().GetProgress().IsMissionDone(Mission.Id);
		const EMissionState State = bRun ? Mission.Judge(Summary) : bPaid ? EMissionState::Done : EMissionState::Open;
		UHorizontalBox* Row = B.Row();
		B.Add(Row, B.Icon(State == EMissionState::Done ? TEXT("Check") : State == EMissionState::Missed ? TEXT("Cross") : TEXT("Open"), 52.f));
		B.Add(Row, B.Paragraph(Mission.Describe(), 34, State == EMissionState::Missed ? Style().Faded : Style().Paper, Width), 18.f, true);
		if (bPaid)
		{
			B.Add(Row, B.Text(LOCTEXT("Earned", "EARNED"), 28, Style().Faded), 12.f);
		}
		else
		{
			B.Add(Row, B.Title(FText::Format(LOCTEXT("Plus", "+{0}"), Mission.Crowns), 28, Style().Yellow), 12.f);
			B.Add(Row, B.Icon(TEXT("Crown"), 50.f), 6.f);
		}
		B.Add(Box, Row, Index == 0 ? 0.f : 8.f);
	}
}

// Menu

UWidget* UMenuScreen::Build(const FScreenBuilder& B)
{
	USafeZone* Safe = B.Tree.ConstructWidget<USafeZone>();
	Safe->SetVisibility(ESlateVisibility::SelfHitTestInvisible);
	UOverlay* Layers = B.Layers();
	Safe->AddChild(Layers);

	constexpr float Edge = UScreenStyle::Edge;
	B.Add(Layers, B.Sized(B.Button(TEXT("Gear"), FText::GetEmpty(), 48, B.Style.Slate, [this] { Screens->Open(EScreen::Settings); }), 140.f, 140.f),
		HAlign_Left, VAlign_Top, FMargin(Edge, 36.f, 0.f, 0.f));
	B.Add(Layers, BuildPurse(B, true), HAlign_Right, VAlign_Top, FMargin(0.f, 58.f, Edge, 0.f));

	UVerticalBox* Top = B.Column();
	B.Add(Top, B.Picture(B.Style.Logo, FVector2D(880.0, 440.0)), 0.f, HAlign_Center);
	NoticeText = B.Paragraph(FText::GetEmpty(), 32, B.Style.Paper, 860.f);
	NoticeText->SetJustification(ETextJustify::Center);
	NoticePlate = B.Plate(NoticeText, B.Style.Ink, FMargin(32.f, 20.f, 32.f, 24.f));
	B.Add(Top, NoticePlate, 0.f, HAlign_Center);
	B.Add(Layers, Top, HAlign_Center, VAlign_Top, FMargin(0.f, 210.f, 0.f, 0.f));

	UVerticalBox* Bottom = B.Column();
	// The large plate leads on. It says which level is next.
	UHorizontalBox* Play = B.Row();
	B.Add(Play, B.Icon(TEXT("Play"), 130.f, B.Style.Ink));
	UVerticalBox* Lines = B.Column();
	B.Add(Lines, B.Title(LOCTEXT("Play", "PLAY"), 74, B.Style.Ink));
	LevelText = B.Text(FText::GetEmpty(), 38, B.Style.Ink);
	B.Add(Lines, LevelText, -12.f);
	B.Add(Play, Lines, 26.f);
	B.Add(Bottom, B.Sized(B.Button(Play, B.Style.Yellow, [this]
	{
		if (const ULevelDefinition* Level = NextLevel()) { Game().StartLevel(Level->Id); }
	}), 0.f, 236.f));

	UHorizontalBox* Second = B.Row();
	auto AddMode = [&B, Second](FName Icon, const FText& Name, UTextBlock** OutLine, float Before, TFunction<void()> Action)
	{
		UVerticalBox* Inside = B.Column();
		B.Add(Inside, B.Icon(Icon, 84.f), 0.f, HAlign_Center);
		B.Add(Inside, B.Title(Name, 32, B.Style.Paper), 0.f, HAlign_Center);
		if (OutLine)
		{
			*OutLine = B.Text(FText::GetEmpty(), 27, B.Style.Faded);
			B.Add(Inside, *OutLine, -4.f, HAlign_Center);
		}
		B.Add(Second, B.Sized(B.Button(Inside, B.Style.Slate, MoveTemp(Action)), 0.f, 208.f), Before, true, VAlign_Fill);
	};
	UTextBlock* Best = nullptr;
	AddMode(TEXT("Flag"), LOCTEXT("Levels", "LEVELS"), nullptr, 0.f, [this] { UPlayScreen::bEndlessFirst = false; Screens->Open(EScreen::Play); });
	AddMode(TEXT("Endless"), LOCTEXT("Endless", "ENDLESS"), &Best, UScreenStyle::Gap, [this] { UPlayScreen::bEndlessFirst = true; Screens->Open(EScreen::Play); });
	AddMode(TEXT("Garage"), LOCTEXT("Garage", "GARAGE"), nullptr, UScreenStyle::Gap, [this] { Screens->Open(EScreen::Garage); });
	EndlessText = Best;
	B.Add(Bottom, Second, UScreenStyle::Gap);
	B.Add(Layers, Bottom, HAlign_Fill, VAlign_Bottom, FMargin(Edge, 0.f, Edge, 90.f));
	return Safe;
}

const ULevelDefinition* UMenuScreen::NextLevel() const
{
	const UCampaign* List = Campaign();
	const ULevelDefinition* Best = List ? List->FirstLevel() : nullptr;
	const FPlayerProgress& Progress = Settings().GetProgress();
	for (const ULevelDefinition* Level = Best; Level && Progress.IsLevelOpen(*List, Level->Id); Level = List->LevelAfter(Level->Id))
	{
		Best = Level;
		if (!Progress.GetLevel(Level->Id).IsFinished()) { break; }
	}
	return Best;
}

void UMenuScreen::Refresh()
{
	RefreshPurse();
	if (const ULevelDefinition* Level = NextLevel())
	{
		LevelText->SetText(Level->Name.ToUpper());
		Game().Preload(Campaign()->EnvironmentOf(Level->Id));
	}
	const int32 Best = Settings().GetBestEndlessScore();
	EndlessText->SetText(Best > 0 ? FText::Format(LOCTEXT("Best", "BEST {0}"), Best) : LOCTEXT("HowFar", "HOW FAR?"));
	const ESaveState State = Settings().GetSaveState();
	NoticeText->SetText(State == ESaveState::FromCopy ? LOCTEXT("FromCopy", "Your saved game was damaged. A second copy was used, so the last run may be missing.")
		: State == ESaveState::Lost ? LOCTEXT("Lost", "Your saved game could not be read. A new one was started, and the damaged file was kept.") : FText::GetEmpty());
	NoticePlate->SetVisibility(ShownIf(State == ESaveState::FromCopy || State == ESaveState::Lost));
}

// Levels and endless mode

bool UPlayScreen::bEndlessFirst = false;

UWidget* UPlayScreen::BuildLevel(const FScreenBuilder& B, const ULevelDefinition& Level, int32 Number)
{
	FPlate& Plate = Plates.AddDefaulted_GetRef();
	Plate.Level = Level.Id;
	UHorizontalBox* Row = B.Row();
	B.Add(Row, B.Sized(B.Title(FText::AsNumber(Number), 48, B.Style.Paper), 108.f, 0.f));
	UVerticalBox* Lines = B.Column();
	B.Add(Lines, B.Title(Level.Name.ToUpper(), 32, B.Style.Paper));
	B.Add(Lines, B.Text(FText::Format(LOCTEXT("Facts", "{0} m   {1}"), FMath::RoundToInt32(Level.LengthMetres), Level.Weather ? Level.Weather->Name : FText::GetEmpty()), 30, B.Style.Faded), -2.f);
	B.Add(Row, Lines, 0.f, true);
	UHorizontalBox* Stars = B.Row();
	for (UImage*& Star : Plate.Stars)
	{
		Star = B.Icon(TEXT("Star"), 62.f);
		B.Add(Stars, Star, 2.f);
	}
	Plate.StarRow = Stars;
	B.Add(Row, Stars);
	Plate.Lock = B.Icon(TEXT("Lock"), 66.f);
	B.Add(Row, Plate.Lock, 10.f);
	Plate.Button = B.Button(B.Sized(Row, 904.f, 0.f), B.Style.Slate, [this, Id = Level.Id] { Select(Id); });
	Plate.Button->SetTouchMethod(EButtonTouchMethod::PreciseTap);   // a finger that moves scrolls the list instead
	return B.Sized(Plate.Button, 0.f, 146.f);
}

UWidget* UPlayScreen::Build(const FScreenBuilder& B)
{
	UOverlay* Root = B.Layers();
	UBorder* Back = B.Plate(nullptr, B.Style.Asphalt, FMargin(0.f), 0.f);   // opaque, and catches touches
	B.Add(Root, Back);
	USafeZone* Safe = B.Tree.ConstructWidget<USafeZone>();
	Safe->SetVisibility(ESlateVisibility::SelfHitTestInvisible);
	B.Add(Root, Safe);
	UVerticalBox* Rows = B.Column();
	Safe->AddChild(B.Plate(Rows, FLinearColor::Transparent, FMargin(UScreenStyle::Edge, 36.f, UScreenStyle::Edge, 60.f), 0.f));

	B.Add(Rows, BuildHeader(B, LOCTEXT("Drive", "DRIVE"), true));
	UHorizontalBox* Tabs = B.Row();
	LevelsTab = B.Button(TEXT("Flag"), LOCTEXT("Levels", "LEVELS"), 34, B.Style.Teal, [this] { ShowTab(false); });
	EndlessTab = B.Button(TEXT("Endless"), LOCTEXT("Endless", "ENDLESS"), 34, B.Style.Slate, [this] { ShowTab(true); });
	B.Add(Tabs, B.Sized(LevelsTab, 0.f, 132.f), 0.f, true);
	B.Add(Tabs, B.Sized(EndlessTab, 0.f, 132.f), UScreenStyle::Gap, true);
	B.Add(Rows, Tabs, 30.f);

	UOverlay* Pages = B.Layers();
	B.Add(Rows, Pages, 26.f, HAlign_Fill, true);

	// Levels: a list, and below it the details of the chosen one
	UVerticalBox* Levels = B.Column();
	UScrollBox* List = B.Tree.ConstructWidget<UScrollBox>();
	List->SetScrollBarVisibility(ESlateVisibility::Collapsed);
	LevelList = List;
	const UCampaign* All = Campaign();
	int32 Number = 0;   // counts on through all environments
	for (int32 Index = 0; All && Index < All->Environments.Num(); ++Index)
	{
		const FCampaignEnvironment& Environment = All->Environments[Index];
		UVerticalBox* Group = B.Column();
		UHorizontalBox* Line = B.Row();
		FHead& Head = Heads.AddDefaulted_GetRef();
		Head.Environment = Index;
		Head.Name = B.Title(Environment.Name.ToUpper(), 36, B.Style.Yellow);
		Head.State = B.Text(FText::GetEmpty(), 30, B.Style.Faded);
		B.Add(Line, Head.Name, 8.f, true);
		B.Add(Line, Head.State, 0.f);
		B.Add(Group, Line, Index == 0 ? 0.f : 30.f);
		for (const ULevelDefinition* Level : Environment.Levels)
		{
			B.Add(Group, BuildLevel(B, *Level, ++Number), 12.f);
		}
		List->AddChild(Group);
	}
	B.Add(Levels, List, 0.f, HAlign_Fill, true);
	UVerticalBox* Detail = B.Column();
	DetailTitle = B.Title(FText::GetEmpty(), 40, B.Style.Yellow);
	DetailHint = B.Paragraph(FText::GetEmpty(), 34, B.Style.Paper, 880.f);
	DetailBest = B.Text(FText::GetEmpty(), 30, B.Style.Faded);
	DetailMissions = B.Column();
	B.Add(Detail, DetailTitle);
	B.Add(Detail, DetailHint, 0.f);
	B.Add(Detail, DetailBest, 2.f);
	B.Add(Detail, DetailMissions, 14.f);
	B.Add(Levels, B.Plate(Detail, B.Style.Ink, FMargin(32.f, 24.f, 32.f, 28.f)), 22.f);
	LevelsPage = Levels;
	B.Add(Pages, Levels);

	// Endless
	UVerticalBox* Endless = B.Column();
	UScrollBox* RoadList = B.Tree.ConstructWidget<UScrollBox>();
	RoadList->SetScrollBarVisibility(ESlateVisibility::Collapsed);
	auto AddRoad = [this, &B, RoadList](int32 Where, const FText& Name)
	{
		FRoad& Road = Roads.AddDefaulted_GetRef();
		Road.Where = Where;
		UHorizontalBox* Row = B.Row();
		Road.Name = B.Title(Name, 36, B.Style.Paper);
		Road.Lock = B.Icon(TEXT("Lock"), 62.f);
		B.Add(Row, Road.Name, 14.f, true);
		B.Add(Row, Road.Lock);
		Road.Button = B.Button(B.Sized(Row, 904.f, 0.f), B.Style.Slate, [this, Where] { SelectRoad(Where); });
		Road.Button->SetTouchMethod(EButtonTouchMethod::PreciseTap);
		UVerticalBox* Space = B.Column();
		B.Add(Space, B.Sized(Road.Button, 0.f, 116.f), Roads.Num() == 1 ? 0.f : 12.f);
		RoadList->AddChild(Space);
	};
	AddRoad(ARoadCrashGameMode::JourneyPlace, LOCTEXT("Journey", "JOURNEY"));
	for (int32 Index = 0; All && Index < All->Environments.Num(); ++Index)
	{
		if (!All->Environments[Index].Levels.IsEmpty()) { AddRoad(Index, All->Environments[Index].Name.ToUpper()); }
	}
	B.Add(Endless, RoadList, 0.f, HAlign_Fill, true);
	UVerticalBox* About = B.Column();
	EndlessTitle = B.Title(FText::GetEmpty(), 40, B.Style.Yellow);
	EndlessHint = B.Paragraph(FText::GetEmpty(), 34, B.Style.Paper, 880.f);
	EndlessBest = B.Text(FText::GetEmpty(), 34, B.Style.Paper);
	EndlessNext = B.Paragraph(FText::GetEmpty(), 32, B.Style.Faded, 880.f);
	B.Add(About, EndlessTitle);
	B.Add(About, EndlessHint, 0.f);
	B.Add(About, EndlessBest, 10.f);
	B.Add(About, EndlessNext, 2.f);
	B.Add(Endless, B.Plate(About, B.Style.Ink, FMargin(32.f, 24.f, 32.f, 28.f)), 22.f);
	EndlessPage = Endless;
	B.Add(Pages, Endless);

	UTextBlock* Label = nullptr;
	PlayButton = B.Button(TEXT("PlayDark"), FText::GetEmpty(), 56, B.Style.Yellow, [this]
	{
		if (bEndless) { Game().StartEndless(SelectedRoad); }
		else { Game().StartLevel(Selected); }
	}, &Label);
	PlayText = Label;
	B.Add(Rows, B.Sized(PlayButton, 0.f, 180.f), 26.f);
	return Root;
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
	const FPlayerProgress& Progress = Settings().GetProgress();
	const int32 Where = bEndless ? FMath::Max(0, SelectedRoad) : All->EnvironmentOf(Selected);
	if (Progress.IsEnvironmentOpen(*All, Where)) { Game().Preload(Where); }
	LevelsTab->SetColor(bEndless ? Style().Slate : Style().Teal);
	EndlessTab->SetColor(bEndless ? Style().Teal : Style().Slate);
	LevelsPage->SetVisibility(ShownIf(!bEndless));
	EndlessPage->SetVisibility(ShownIf(bEndless));
	for (const FPlate& Plate : Plates)
	{
		const bool bOpen = Progress.IsLevelOpen(*All, Plate.Level);
		const FLevelRecord Record = Progress.GetLevel(Plate.Level);
		Plate.Button->SetColor(Plate.Level == Selected ? Style().Teal : bOpen ? Style().Slate : Style().Slate * FLinearColor(0.45f, 0.45f, 0.5f, 1.f));
		Plate.StarRow->SetVisibility(ShownIf(bOpen));
		Plate.Lock->SetVisibility(ShownIf(!bOpen));
		for (int32 Star = 0; Star < 3; ++Star) { Plate.Stars[Star]->SetColorAndOpacity(Star < Record.Stars() ? FLinearColor::White : Dim); }
	}
	for (const FHead& Head : Heads)
	{
		const FCampaignEnvironment& Environment = All->Environments[Head.Environment];
		const bool bThere = !Environment.Levels.IsEmpty();
		const bool bOpen = Progress.IsEnvironmentOpen(*All, Head.Environment);
		Head.Name->SetColorAndOpacity(FSlateColor(bOpen ? Style().Yellow : Style().Faded));
		Head.State->SetText(!bThere ? LOCTEXT("Later", "COMING LATER")
			: bOpen ? FText::Format(LOCTEXT("StarsHere", "{0} of {1} stars"), Progress.StarsIn(*All, Head.Environment), 3 * Environment.Levels.Num())
			: FText::Format(LOCTEXT("StarsToOpen", "{0} stars in {1}"), All->StarsToGoOn, All->Environments[Head.Environment - 1].Name));
	}
	if (bEndless)
	{
		const bool bJourney = SelectedRoad == ARoadCrashGameMode::JourneyPlace;
		const bool bRoadOpen = IsRoadOpen(SelectedRoad);
		for (const FRoad& Road : Roads)
		{
			const bool bOpen = IsRoadOpen(Road.Where);
			Road.Button->SetColor(Road.Where == SelectedRoad ? Style().Teal : bOpen ? Style().Slate : Style().Slate * FLinearColor(0.45f, 0.45f, 0.5f, 1.f));
			Road.Name->SetColorAndOpacity(FSlateColor(bOpen ? Style().Paper : Style().Faded));
			Road.Lock->SetVisibility(ShownIf(!bOpen));
		}
		EndlessTitle->SetText(bJourney ? LOCTEXT("Journey", "JOURNEY") : All->Environments.IsValidIndex(SelectedRoad) ? All->Environments[SelectedRoad].Name.ToUpper() : FText::GetEmpty());
		EndlessHint->SetText(bJourney ? (bRoadOpen ? LOCTEXT("JourneyText", "One endless road through every environment you have opened, with a tunnel between them.")
				: LOCTEXT("JourneyLocked", "Open a second environment in the levels first."))
			: bRoadOpen ? LOCTEXT("EndlessText", "Faster and faster until the machine breaks down. The weather changes with every run.")
			: LOCTEXT("RoadLocked", "Open this environment in the levels first."));
		const int32 Best = Settings().GetBestEndlessScore(bJourney);
		EndlessBest->SetText(Best > 0 ? FText::Format(LOCTEXT("EndlessBest", "Best score {0}"), Best) : LOCTEXT("NoBest", "No best score yet"));
		int32 Next = 1;
		while (Next <= All->EndlessCrowns && Progress.Rewards.Contains(FName(*FString::Printf(TEXT("Endless.%d"), Next)))) { ++Next; }
		EndlessNext->SetText(Next > All->EndlessCrowns ? LOCTEXT("AllCrowns", "Every crown of endless mode is yours.")
			: FText::Format(LOCTEXT("NextCrown", "Next crown at {0} m"), Next * All->EndlessRecordMetres));
		PlayText->SetText(bRoadOpen ? LOCTEXT("Play", "PLAY") : LOCTEXT("LockedShort", "LOCKED"));
		PlayText->SetColorAndOpacity(bRoadOpen ? Style().Ink : Style().Faded);
		PlayButton->SetAvailable(bRoadOpen);
		return;
	}
	const ULevelDefinition* Level = All->FindLevel(Selected);
	if (!Level) { return; }
	const bool bOpen = Progress.IsLevelOpen(*All, Selected);
	DetailTitle->SetText(Level->Name.ToUpper());
	const int32 Environment = All->EnvironmentOf(Selected);
	DetailHint->SetText(bOpen ? Level->Hint : Progress.IsEnvironmentOpen(*All, Environment) || Environment == 0 ? LOCTEXT("Locked", "Finish the level before this one to open it.")
		: FText::Format(LOCTEXT("LockedPlace", "Finish the last level of {0} and collect {1} stars there to open {2}."),
			All->Environments[Environment - 1].Name, All->StarsToGoOn, All->Environments[Environment].Name));
	const int32 Best = Progress.GetLevel(Selected).BestScore;
	DetailBest->SetText(FText::Format(LOCTEXT("Goals", "Stars for: finishing, {0} health, {1} of the stars{2}"), FText::AsPercent(All->HealthGoal), FText::AsPercent(All->StarGoal),
		Best > 0 ? FText::Format(LOCTEXT("BestScore", ".  Best {0}"), Best) : FText::GetEmpty()));
	DetailBest->SetWrapTextAt(880.f);
	FillMissions(DetailMissions, Level, false, 560.f);
	PlayText->SetText(bOpen ? LOCTEXT("Play", "PLAY") : LOCTEXT("LockedShort", "LOCKED"));
	PlayText->SetColorAndOpacity(bOpen ? Style().Ink : Style().Faded);
	PlayButton->SetAvailable(bOpen);
}

// Garage

UWidget* UGarageScreen::Build(const FScreenBuilder& B)
{
	USafeZone* Safe = B.Tree.ConstructWidget<USafeZone>();
	Safe->SetVisibility(ESlateVisibility::SelfHitTestInvisible);
	UOverlay* Layers = B.Layers();
	Safe->AddChild(Layers);
	B.Add(Layers, BuildHeader(B, LOCTEXT("Garage", "GARAGE"), true), HAlign_Fill, VAlign_Top, FMargin(UScreenStyle::Edge, 36.f, UScreenStyle::Edge, 0.f));

	UVerticalBox* Rows = B.Column();
	// Beside the machine: one step to the left or right
	UHorizontalBox* Steps = B.Row();
	B.Add(Steps, B.Sized(B.Button(TEXT("Left"), FText::GetEmpty(), 46, B.Style.Slate, [this] { Browse(-1); }), 136.f, 170.f));
	LockImage = B.Icon(TEXT("Lock"), 120.f);
	UOverlay* Middle = B.Layers();
	B.Add(Middle, LockImage, HAlign_Center, VAlign_Center);
	B.Add(Steps, Middle, 0.f, true, VAlign_Fill);
	B.Add(Steps, B.Sized(B.Button(TEXT("Right"), FText::GetEmpty(), 46, B.Style.Slate, [this] { Browse(1); }), 136.f, 170.f));
	B.Add(Rows, Steps, 0.f);

	UVerticalBox* Card = B.Column();
	NameText = B.Title(FText::GetEmpty(), 58, B.Style.Yellow);
	MottoText = B.Paragraph(FText::GetEmpty(), 34, B.Style.Paper, 860.f);
	B.Add(Card, NameText);
	B.Add(Card, MottoText, -4.f);
	auto AddStat = [this, &B, Card](FName Icon, const FText& Name, const FLinearColor& Color, float Above)
	{
		UHorizontalBox* Row = B.Row();
		B.Add(Row, B.Icon(Icon, 58.f));
		B.Add(Row, B.Sized(B.Text(Name, 34, B.Style.Paper), 200.f, 0.f), 14.f);
		Bars.Add(B.Bar(Color));
		B.Add(Row, B.Sized(Bars.Last(), 0.f, 34.f), 0.f, true);
		Values.Add(B.Title(FText::GetEmpty(), 27, B.Style.Paper));
		Values.Last()->SetJustification(ETextJustify::Right);
		B.Add(Row, B.Sized(Values.Last(), 168.f, 0.f), 12.f);
		B.Add(Card, Row, Above);
	};
	AddStat(TEXT("Health"), LOCTEXT("Health", "Health"), B.Style.Teal, 18.f);
	AddStat(TEXT("Agility"), LOCTEXT("Agility", "Agility"), B.Style.Orange, 6.f);
	AddStat(TEXT("Water"), LOCTEXT("Water", "Water"), B.Style.Blue, 6.f);

	UHorizontalBox* Paints = B.Row();
	for (int32 Number = 0; Number < 3; ++Number)
	{
		UOverlay* Paint = B.Layers();
		UBorder* Half = B.Plate(nullptr, FLinearColor::White, FMargin(0.f), 14.f);
		SkinPaints.Add(Half);
		B.Add(Paint, B.Sized(Half, 96.f, 84.f), HAlign_Center, VAlign_Center);
		SkinMarks.Add(B.Icon(TEXT("Lock"), 56.f));
		B.Add(Paint, SkinMarks.Last(), HAlign_Center, VAlign_Center);
		SkinButtons.Add(B.Button(Paint, B.Style.Slate, [this, Number] { PickSkin(Number); }));
		B.Add(Paints, B.Sized(SkinButtons.Last(), 160.f, 134.f), Number == 0 ? 0.f : 16.f);
	}
	SkinText = B.Paragraph(FText::GetEmpty(), 34, B.Style.Paper, 320.f);
	B.Add(Paints, SkinText, 24.f, true);
	B.Add(Card, Paints, 22.f);

	UHorizontalBox* Label = B.Row();
	ActIcon = B.Icon(TEXT("Crown"), 74.f);
	ActText = B.Title(FText::GetEmpty(), 44, B.Style.Ink);
	B.Add(Label, ActText);
	B.Add(Label, ActIcon, 14.f);
	ActButton = B.Button(Label, B.Style.Yellow, [this] { Act(); });
	B.Add(Card, B.Sized(ActButton, 0.f, 160.f), 24.f);
	UBorder* Plate = B.Plate(Card, B.Style.Asphalt, FMargin(44.f, 30.f, 44.f, 66.f), 0.f);
	UVerticalBox* Lower = B.Column();
	B.Add(Lower, B.StripeBand(30.f));
	B.Add(Lower, Plate);
	B.Add(Rows, Lower, 150.f);
	B.Add(Layers, Rows, HAlign_Fill, VAlign_Bottom);
	return Safe;
}

const UMachineDefinition* UGarageScreen::Machine() const
{
	return Game().GetMachines().IsValidIndex(Index) ? Game().GetMachines()[Index].Get() : nullptr;
}

void UGarageScreen::OnShown()
{
	Index = FMath::Max(0, Game().GetMachines().IndexOfByKey(Game().GetMachine()));
	Skin = Game().GetSkin();
	if (ADrillMachine* Shown = Screens->GetMachine()) { Shown->SetShowcase(true); }
}

void UGarageScreen::OnHidden()
{
	// Back to what the player drives, whatever was looked at last.
	if (ADrillMachine* Shown = Screens->GetMachine())
	{
		Shown->SetShowcase(false);
		Shown->ShowMachine(Game().GetMachine(), Game().GetSkin());
	}
}

void UGarageScreen::Browse(int32 Direction)
{
	const int32 Count = Game().GetMachines().Num();
	Index = Count > 0 ? (Index + Direction + Count) % Count : 0;
	Skin = Machine() ? Settings().GetProgress().ChosenSkin(*Machine()) : 0;
	Refresh();
}

void UGarageScreen::PickSkin(int32 Number)
{
	Skin = Number;
	Refresh();
}

void UGarageScreen::Act()
{
	const UMachineDefinition* Definition = Machine();
	if (!Definition) { return; }
	const bool bBought = Settings().Buy(*Definition, Skin);
	if (bBought && Style().UnlockSound && Settings().GetVolume() > 0.f)
	{
		UGameplayStatics::PlaySound2D(this, Style().UnlockSound, Settings().GetVolume());
	}
	if (Settings().Choose(*Definition, Skin))
	{
		const int32 WantedMachine = Index;
		const int32 WantedSkin = Skin;
		Game().ChooseMachine(WantedMachine, WantedSkin);   // goes back to the menu state, which closes this screen
		Screens->Open(EScreen::Garage, true);
	}
}

void UGarageScreen::Refresh()
{
	RefreshPurse();
	const UMachineDefinition* Definition = Machine();
	if (!Definition) { return; }
	const FPlayerProgress& Progress = Settings().GetProgress();
	if (ADrillMachine* Shown = Screens->GetMachine()) { Shown->ShowMachine(Definition, Skin); }

	NameText->SetText(Definition->Name.ToUpper());
	MottoText->SetText(Definition->Motto);
	const URunBalance& Base = Game().GetBaseBalance();
	const float Health = Base.MaxHealth * Definition->Stats.Health;
	const float LaneChange = Base.LaneChangeTime * Definition->Stats.LaneChangeTime;
	const float Water = Base.MaxWater * Definition->Stats.WaterTank / (Base.WaterPerSecond * Definition->Stats.WaterUse);
	// Against the best machine there can be, so that the bars of different machines can be compared.
	Bars[0]->SetPercent(Health / 160.f);
	Bars[1]->SetPercent(0.13f / LaneChange);
	Bars[2]->SetPercent(Water / 72.f);
	FNumberFormattingOptions TwoDigits;
	TwoDigits.SetMinimumFractionalDigits(2).SetMaximumFractionalDigits(2);
	Values[0]->SetText(FText::AsNumber(FMath::RoundToInt32(Health)));
	Values[1]->SetText(FText::Format(LOCTEXT("Seconds", "{0} s"), FText::AsNumber(LaneChange, &TwoDigits)));
	Values[2]->SetText(FText::Format(LOCTEXT("Seconds", "{0} s"), FMath::RoundToInt32(Water)));

	const bool bOwnsMachine = Progress.OwnsMachine(*Definition);
	LockImage->SetVisibility(bOwnsMachine ? ESlateVisibility::Hidden : ESlateVisibility::HitTestInvisible);
	for (int32 Number = 0; Number < SkinButtons.Num(); ++Number)
	{
		const bool bThere = Definition->Skins.IsValidIndex(Number);
		SkinButtons[Number]->GetParent()->SetVisibility(ShownIf(bThere));
		if (!bThere) { continue; }
		SkinButtons[Number]->SetColor(Number == Skin ? Style().Yellow : Style().Slate);
		SkinPaints[Number]->SetBrush(FSlateRoundedBoxBrush(Definition->Skins[Number].Swatch, FVector4(14.0, 14.0, 14.0, 14.0), Definition->Skins[Number].SecondSwatch, 14.f));
		SkinMarks[Number]->SetVisibility(Progress.OwnsSkin(*Definition, Number) ? ESlateVisibility::Collapsed : ESlateVisibility::HitTestInvisible);
	}
	const bool bOwned = Progress.OwnsSkin(*Definition, Skin);
	const bool bInUse = Game().GetMachine() == Definition && Game().GetSkin() == Skin;
	const int32 Price = Progress.PriceOf(*Definition, Skin);
	const int32 Missing = Price - Progress.GetCrowns();
	const FText SkinName = Definition->Skins.IsValidIndex(Skin) ? Definition->Skins[Skin].Name : FText::GetEmpty();
	SkinText->SetText(FText::Format(LOCTEXT("SkinLine", "{0}\n{1}"), SkinName, bInUse ? LOCTEXT("InUse", "In use") : bOwned ? LOCTEXT("Yours", "Yours") : LOCTEXT("LockedState", "Locked")));

	const bool bNeedsMachine = !bOwned && Skin > 0 && !bOwnsMachine;
	ActIcon->SetVisibility(ShownIf(!bOwned && !bNeedsMachine));
	ActText->SetText(bInUse ? LOCTEXT("Chosen", "SELECTED") : bOwned ? LOCTEXT("Choose", "SELECT") : bNeedsMachine ? LOCTEXT("MachineFirst", "UNLOCK MACHINE FIRST")
		: Missing > 0 ? FText::Format(LOCTEXT("Missing", "{0} MORE NEEDED"), Missing) : FText::Format(LOCTEXT("Unlock", "UNLOCK FOR {0}"), Price));
	const bool bUsable = !bInUse && (bOwned || Progress.CanBuy(*Definition, Skin));
	ActText->SetColorAndOpacity(FSlateColor(bUsable && !bOwned ? Style().Ink : Style().Paper));
	ActButton->SetColor(bOwned ? Style().Teal : Style().Yellow);
	ActButton->SetAvailable(bUsable);
}

// Settings

UWidget* USettingsScreen::Build(const FScreenBuilder& B)
{
	UVerticalBox* Content = B.Column();
	B.Add(Content, B.Title(LOCTEXT("Settings", "SETTINGS"), 60, B.Style.Paper));
	auto AddChoice = [&B, Content](const FText& Name, FName Icon, const TArray<FText>& Options, TArray<TObjectPtr<UGameButton>>& Out, TFunction<void(int32)> Pick)
	{
		UHorizontalBox* Head = B.Row();
		B.Add(Head, B.Icon(Icon, 52.f));
		B.Add(Head, B.Text(Name, 38, B.Style.Paper), 14.f);
		B.Add(Content, Head, 34.f);
		UHorizontalBox* Row = B.Row();
		for (int32 Number = 0; Number < Options.Num(); ++Number)
		{
			UGameButton* Button = B.Button(NAME_None, Options[Number], 27, B.Style.Slate, [Pick, Number] { Pick(Number); });
			B.Add(Row, B.Sized(Button, 0.f, 134.f), Number == 0 ? 0.f : 14.f, true);
			Out.Add(Button);
		}
		B.Add(Content, Row, 10.f);
	};
	AddChoice(LOCTEXT("Graphics", "Graphics"), TEXT("Picture"), {LOCTEXT("Low", "LOW"), LOCTEXT("Medium", "MEDIUM"), LOCTEXT("High", "HIGH")}, QualityButtons,
		[this](int32 Number) { Settings().SetQuality(Number); });
	AddChoice(LOCTEXT("Sound", "Sound"), TEXT("Sound"), {LOCTEXT("Off", "OFF"), LOCTEXT("Quiet", "1"), LOCTEXT("Middle", "2"), LOCTEXT("Full", "3")}, VolumeButtons,
		[this](int32 Number) { Settings().SetVolumeStep(Number); });
	AddChoice(LOCTEXT("Vibration", "Vibration"), TEXT("Vibration"), {LOCTEXT("Off", "OFF"), LOCTEXT("On", "ON")}, VibrationButtons,
		[this](int32 Number) { if (Settings().GetVibration() != (Number == 1)) { Settings().SetVibration(Number == 1); } });
	UHorizontalBox* Last = B.Row();
	B.Add(Last, B.Sized(B.Button(NAME_None, LOCTEXT("Credits", "CREDITS"), 32, B.Style.Slate, [this] { Screens->Open(EScreen::Credits); }), 0.f, UScreenStyle::ButtonHeight), 0.f, true);
	B.Add(Last, B.Sized(B.Button(NAME_None, LOCTEXT("Done", "DONE"), 42, B.Style.Yellow, [this] { Screens->GoBack(); }), 0.f, UScreenStyle::ButtonHeight), UScreenStyle::Gap, true);
	B.Add(Content, Last, 48.f);
	return BuildCard(B, Content);
}

void USettingsScreen::Refresh()
{
	auto Mark = [this](const TArray<TObjectPtr<UGameButton>>& Buttons, int32 Chosen)
	{
		for (int32 Number = 0; Number < Buttons.Num(); ++Number) { Buttons[Number]->SetColor(Number == Chosen ? Style().Teal : Style().Slate); }
	};
	Mark(QualityButtons, Settings().GetQuality());
	Mark(VolumeButtons, Settings().GetVolumeStep());
	Mark(VibrationButtons, Settings().GetVibration() ? 1 : 0);
}

UWidget* UCreditsScreen::Build(const FScreenBuilder& B)
{
	UVerticalBox* Content = B.Column();
	B.Add(Content, B.Title(LOCTEXT("CreditsTitle", "CREDITS"), 60, B.Style.Paper));
	const FText Lines[] = {
		LOCTEXT("Game", "ROAD CRASH. Models, sounds and icons were made for this game."),
		LOCTEXT("Bungee", "Lettering: Bungee. Copyright 2023 The Bungee Project Authors (github.com/djrrb/Bungee)"),
		LOCTEXT("Barlow", "Text: Barlow Condensed. Copyright 2017 The Barlow Project Authors (github.com/jpt/barlow)"),
		LOCTEXT("Licence", "Both fonts are licensed under the SIL Open Font License, Version 1.1. The full text is in the folder Licences of the game's files, and at openfontlicense.org."),
		LOCTEXT("Unreal", "ROAD CRASH uses Unreal Engine. Unreal is a trademark or registered trademark of Epic Games, Inc. in the United States of America and elsewhere. Unreal Engine, Copyright 1998 - 2026, Epic Games, Inc. All rights reserved.")};
	for (const FText& Line : Lines) { B.Add(Content, B.Paragraph(Line, 32, B.Style.Paper, 820.f), 22.f); }
	B.Add(Content, B.Sized(B.Button(NAME_None, LOCTEXT("BackText", "BACK"), 42, B.Style.Yellow, [this] { Screens->GoBack(); }), 0.f, UScreenStyle::ButtonHeight), 44.f);
	return BuildCard(B, Content);
}

// Pause

UWidget* UPauseScreen::Build(const FScreenBuilder& B)
{
	UVerticalBox* Content = B.Column();
	B.Add(Content, B.Title(LOCTEXT("Paused", "PAUSED"), 66, B.Style.Paper));
	LevelText = B.Text(FText::GetEmpty(), 36, B.Style.Faded);
	B.Add(Content, LevelText, -6.f);
	Missions = B.Column();
	B.Add(Content, Missions, 18.f);
	B.Add(Content, B.Sized(B.Button(TEXT("PlayDark"), LOCTEXT("Resume", "GO ON"), 52, B.Style.Yellow, [this] { Game().ResumeRun(); }), 0.f, 176.f), 34.f);
	UHorizontalBox* Row = B.Row();
	auto AddSmall = [&B, Row](FName Icon, const FText& Name, float Before, TFunction<void()> Action)
	{
		UVerticalBox* Inside = B.Column();
		B.Add(Inside, B.Icon(Icon, 70.f), 0.f, HAlign_Center);
		B.Add(Inside, B.Title(Name, 25, B.Style.Paper), 0.f, HAlign_Center);
		B.Add(Row, B.Sized(B.Button(Inside, B.Style.Slate, MoveTemp(Action)), 0.f, 170.f), Before, true);
	};
	AddSmall(TEXT("Again"), LOCTEXT("Restart", "RESTART"), 0.f, [this] { Game().RestartRun(); });
	AddSmall(TEXT("Gear"), LOCTEXT("Settings", "SETTINGS"), 16.f, [this] { Screens->Open(EScreen::Settings); });
	AddSmall(TEXT("Home"), LOCTEXT("Menu", "MENU"), 16.f, [this] { Game().ReturnToMenu(); });
	B.Add(Content, Row, 22.f);
	return BuildCard(B, Content);
}

void UPauseScreen::Refresh()
{
	const ULevelDefinition* Level = Game().GetLevel();
	LevelText->SetText(Level ? Level->Name : LOCTEXT("EndlessRun", "Endless"));
	FillMissions(Missions, Level, true, 520.f);
}

// Result

UWidget* UResultScreen::Build(const FScreenBuilder& B)
{
	UVerticalBox* Content = B.Column();
	TitleText = B.Title(FText::GetEmpty(), 56, B.Style.Yellow);
	B.Add(Content, TitleText, 0.f, HAlign_Center);
	LevelText = B.Text(FText::GetEmpty(), 36, B.Style.Faded);
	B.Add(Content, LevelText, -4.f, HAlign_Center);

	UHorizontalBox* Goals = B.Row();
	for (int32 Goal = 0; Goal < 3; ++Goal)
	{
		UVerticalBox* One = B.Column();
		GoalStars.Add(B.Icon(TEXT("Star"), Goal == 1 ? 168.f : 140.f));
		B.Add(One, GoalStars.Last(), Goal == 1 ? 0.f : 28.f, HAlign_Center);
		GoalTexts.Add(B.Text(FText::GetEmpty(), 29, B.Style.Paper));
		B.Add(One, GoalTexts.Last(), 0.f, HAlign_Center);
		B.Add(Goals, One, 0.f, true);
	}
	GoalRow = Goals;
	B.Add(Content, Goals, 10.f);

	ScoreText = B.Title(FText::GetEmpty(), 92, B.Style.Paper);
	B.Add(Content, ScoreText, 14.f, HAlign_Center);
	BestText = B.Text(FText::GetEmpty(), 38, B.Style.Yellow);
	B.Add(Content, BestText, -12.f, HAlign_Center);
	FactsText = B.Text(FText::GetEmpty(), 34, B.Style.Faded);
	B.Add(Content, FactsText, 2.f, HAlign_Center);
	Rewards = B.Column();
	B.Add(Content, Rewards, 18.f);

	NextRow = B.Sized(B.Button(TEXT("PlayDark"), LOCTEXT("Next", "NEXT LEVEL"), 48, B.Style.Yellow, [this]
	{
		const ULevelDefinition* Next = Game().GetLevel() ? Campaign()->LevelAfter(Game().GetLevel()->Id) : nullptr;
		if (Next) { Game().StartLevel(Next->Id); }
	}), 0.f, 176.f);
	B.Add(Content, NextRow, 28.f);
	UHorizontalBox* Row = B.Row();
	UTextBlock* Label = nullptr;
	AgainButton = B.Button(NAME_None, FText::GetEmpty(), 36, B.Style.Slate, [this] { Game().RestartRun(); }, &Label);
	AgainText = Label;
	B.Add(Row, B.Sized(AgainButton, 0.f, UScreenStyle::ButtonHeight), 0.f, true);
	B.Add(Row, B.Sized(B.Button(NAME_None, LOCTEXT("Menu", "MENU"), 36, B.Style.Slate, [this] { Game().ReturnToMenu(); }), 0.f, UScreenStyle::ButtonHeight), 18.f, true);
	B.Add(Content, Row, 20.f);
	return BuildCard(B, Content);
}

void UResultScreen::Refresh()
{
	const FRunSummary Run = Game().GetSummary();
	const FRunRewards& Earned = Game().GetRewards();
	const ULevelDefinition* Level = Game().GetLevel();
	const UCampaign* All = Campaign();
	TitleText->SetText(Run.bCompleted ? LOCTEXT("Completed", "ROAD CLEARED!") : LOCTEXT("Failed", "BROKEN DOWN"));
	TitleText->SetColorAndOpacity(FSlateColor(Run.bCompleted ? Style().Yellow : Style().Orange));
	LevelText->SetText(Level ? Level->Name : LOCTEXT("EndlessRun", "Endless"));

	GoalRow->SetVisibility(ShownIf(Run.bCompleted && All));
	if (All)
	{
		const uint8 Goals = All->GoalsOf(Run);
		const FText Names[] = {LOCTEXT("GoalFinish", "Finish"), FText::Format(LOCTEXT("GoalHealth", "{0} health"), FText::AsPercent(Run.HealthFraction)),
			FText::Format(LOCTEXT("GoalStars", "{0} of {1} stars"), Run.Stars, All->StarsNeeded(Run.StarsInLevel))};
		// The finish is the large one in the middle.
		const int32 Order[] = {1, 0, 2};
		for (int32 Place = 0; Place < 3; ++Place)
		{
			const bool bDone = (Goals >> Order[Place]) & 1;
			GoalStars[Place]->SetColorAndOpacity(bDone ? FLinearColor::White : Dim);
			GoalTexts[Place]->SetText(Names[Order[Place]]);
			GoalTexts[Place]->SetColorAndOpacity(FSlateColor(bDone ? Style().Paper : Style().Faded));
		}
	}
	ScoreText->SetText(FText::AsNumber(Run.Score));
	const int32 Best = Level ? Settings().GetProgress().GetLevel(Level->Id).BestScore : Settings().GetBestEndlessScore(Game().GetJourney().IsOn());
	BestText->SetText(Earned.bNewBest ? LOCTEXT("NewBest", "NEW BEST!") : FText::Format(LOCTEXT("Best", "BEST {0}"), Best));
	FactsText->SetText(FText::Format(LOCTEXT("ResultFacts", "{0} m    {1} stars    {2}"), Run.Metres, Run.Stars,
		Run.Hits == 0 ? LOCTEXT("NoHits", "no hits") : FText::Format(LOCTEXT("Hits", "{0} {0}|plural(one=hit,other=hits)"), Run.Hits)));

	Rewards->ClearChildren();
	const FScreenBuilder B{*WidgetTree, Style()};
	for (const FRewardLine& Line : Earned.Lines)
	{
		UHorizontalBox* Row = B.Row();
		B.Add(Row, B.Icon(TEXT("Check"), 46.f));
		B.Add(Row, B.Text(Line.Text, 34, Style().Paper), 14.f, true);
		B.Add(Row, B.Title(FText::Format(LOCTEXT("Plus", "+{0}"), Line.Crowns), 32, Style().Yellow));
		B.Add(Row, B.Icon(TEXT("Crown"), 54.f), 8.f);
		B.Add(Rewards, Row, 4.f);
	}
	const ULevelDefinition* Next = Level && All ? All->LevelAfter(Level->Id) : nullptr;
	const bool bNext = Run.bCompleted && Next && Settings().GetProgress().IsLevelOpen(*All, Next->Id);
	NextRow->SetVisibility(ShownIf(bNext));
	AgainText->SetText(Run.bCompleted ? LOCTEXT("Again", "AGAIN") : LOCTEXT("TryAgain", "TRY AGAIN"));
	AgainButton->SetColor(bNext ? Style().Slate : Style().Yellow);
	AgainText->SetColorAndOpacity(FSlateColor(bNext ? Style().Paper : Style().Ink));
}

// Leaving

UWidget* ULeaveScreen::Build(const FScreenBuilder& B)
{
	UVerticalBox* Content = B.Column();
	B.Add(Content, B.Title(LOCTEXT("Leave", "LEAVE THE GAME?"), 48, B.Style.Paper), 0.f, HAlign_Center);
	UHorizontalBox* Row = B.Row();
	B.Add(Row, B.Sized(B.Button(NAME_None, LOCTEXT("LeaveYes", "LEAVE"), 38, B.Style.Slate, [this]
	{
		UKismetSystemLibrary::QuitGame(this, GetOwningPlayer(), EQuitPreference::Quit, false);
	}), 0.f, 160.f), 0.f, true);
	B.Add(Row, B.Sized(B.Button(NAME_None, LOCTEXT("Stay", "STAY"), 38, B.Style.Yellow, [this] { Screens->GoBack(); }), 0.f, 160.f), UScreenStyle::Gap, true);
	B.Add(Content, Row, 40.f);
	return BuildCard(B, Content);
}

#undef LOCTEXT_NAMESPACE
