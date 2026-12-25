#include "UI/GameScreens.h"

#include "Blueprint/WidgetTree.h"
#include "Components/Border.h"
#include "Components/HorizontalBox.h"
#include "Components/Image.h"
#include "Components/Overlay.h"
#include "Components/ProgressBar.h"
#include "Components/SafeZone.h"
#include "Components/ScaleBox.h"
#include "Components/ScrollBox.h"
#include "Components/SizeBox.h"
#include "Components/Spacer.h"
#include "Components/TextBlock.h"
#include "Components/VerticalBox.h"
#include "Game/RoadCrashGameMode.h"
#include "Game/RoadCrashSettings.h"
#include "HAL/FileManager.h"
#include "Kismet/GameplayStatics.h"
#include "Kismet/KismetSystemLibrary.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Player/MachineDefinition.h"
#include "Progress/Campaign.h"
#include "Progress/Edition.h"
#include "UI/RunScreens.h"
#include "UI/ScreenStyle.h"

#include UE_INLINE_GENERATED_CPP_BY_NAME(GameScreens)

#define LOCTEXT_NAMESPACE "GameScreens"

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

void UGameScreen::Play(USoundBase* Sound, float Volume, float Pitch)
{
	if (Sound && Settings().GetVolume() > 0.f) { UGameplayStatics::PlaySound2D(this, Sound, Volume * Settings().GetVolume(), Pitch); }
}

float UGameScreen::Landing(float Seconds, float From)
{
	constexpr float Fall = 0.16f;
	if (Seconds < Fall) { return FMath::Lerp(From, 0.9f, FMath::Square(FMath::Max(0.f, Seconds) / Fall)); }
	return 1.f - 0.1f * FMath::Exp(-14.f * (Seconds - Fall)) * FMath::Cos(26.f * (Seconds - Fall));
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
	UGameButton* Back = B.Button(TEXT("Back"), FText::GetEmpty(), 42, B.Style.Slate, [this] { Screens->GoBack(); });
	Back->SetSound(B.Style.BackSound);
	B.Add(Row, B.Sized(Back, 140.f, 136.f));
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
	// A long card becomes smaller on a wide screen, such as a tablet, instead of losing its buttons.
	UScaleBox* Fit = B.Tree.ConstructWidget<UScaleBox>();
	Fit->SetStretch(EStretch::ScaleToFit);
	Fit->SetStretchDirection(EStretchDirection::DownOnly);
	Fit->SetVisibility(ESlateVisibility::SelfHitTestInvisible);
	Fit->AddChild(B.Sized(Frame, 940.f, 0.f));
	B.Add(Middle, Fit, HAlign_Fill, VAlign_Fill, FMargin(0.f, 16.f));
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
	LogoImage = B.Picture(B.Style.Logo, FVector2D(940.0, 470.0));
	B.Add(Top, LogoImage, 0.f, HAlign_Center);
	if (Edition::IsUnlocked())
	{
		B.Add(Top, B.Plate(B.Title(LOCTEXT("UnlockedEdition", "UNLOCKED EDITION"), 26, B.Style.Ink), B.Style.Yellow, FMargin(24.f, 6.f, 24.f, 8.f), 14.f), -26.f, HAlign_Center);
	}
	NoticeText = B.Paragraph(FText::GetEmpty(), 32, B.Style.Paper, 860.f);
	NoticeText->SetJustification(ETextJustify::Center);
	NoticePlate = B.Plate(NoticeText, B.Style.Ink, FMargin(32.f, 20.f, 32.f, 24.f));
	B.Add(Top, NoticePlate, 0.f, HAlign_Center);
	B.Add(Layers, Top, HAlign_Center, VAlign_Top, FMargin(0.f, 190.f, 0.f, 0.f));

	UVerticalBox* Bottom = B.Column();
	// The large plate leads on. It says which level is next.
	UHorizontalBox* Play = B.Row();
	PlayImage = B.Icon(TEXT("Play"), 130.f, B.Style.Ink);
	B.Add(Play, PlayImage);
	UVerticalBox* Lines = B.Column();
	B.Add(Lines, B.Title(LOCTEXT("Play", "PLAY"), 74, B.Style.Ink));
	LevelText = B.Text(FText::GetEmpty(), 38, B.Style.Ink);
	B.Add(Lines, LevelText, -12.f);
	CampaignBar = B.Bar(B.Style.Orange);
	B.Add(Lines, B.Sized(CampaignBar, 430.f, 24.f), 6.f, HAlign_Left);
	B.Add(Play, Lines, 26.f);
	B.Add(Bottom, B.Sized(B.Button(Play, B.Style.Yellow, [this]
	{
		if (const ULevelDefinition* Level = NextLevel()) { Game().StartLevel(Level->Id); }
	}), 0.f, 256.f));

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
	UTextBlock* Done = nullptr;
	UTextBlock* Best = nullptr;
	UTextBlock* Ready = nullptr;
	AddMode(TEXT("Flag"), LOCTEXT("Levels", "LEVELS"), &Done, 0.f, [this] { UPlayScreen::bEndlessFirst = false; Screens->Open(EScreen::Play); });
	AddMode(TEXT("Endless"), LOCTEXT("Endless", "ENDLESS"), &Best, UScreenStyle::Gap, [this] { UPlayScreen::bEndlessFirst = true; Screens->Open(EScreen::Play); });
	AddMode(TEXT("Garage"), LOCTEXT("Garage", "GARAGE"), &Ready, UScreenStyle::Gap, [this] { Screens->Open(EScreen::Garage); });
	LevelsText = Done;
	EndlessText = Best;
	GarageText = Ready;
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
		LevelText->SetText(FText::Format(LOCTEXT("LevelLine", "LEVEL {0}   {1}"), Campaign()->NumberOf(Level->Id), Level->Name.ToUpper()));
		Game().Preload(Campaign()->EnvironmentOf(Level->Id));
	}
	const FPlayerProgress& Progress = Settings().GetProgress();
	int32 Finished = 0;
	for (const TPair<FName, FLevelRecord>& Record : Progress.Levels) { Finished += Record.Value.IsFinished(); }
	const int32 All = Campaign() ? Campaign()->NumLevels() : 0;
	LevelsText->SetText(FText::Format(LOCTEXT("DoneOf", "{0} OF {1}"), Finished, All));
	CampaignBar->SetPercent(static_cast<float>(Finished) / FMath::Max(1, All));
	const bool bCanUnlock = Game().GetMachines().ContainsByPredicate([&Progress](const UMachineDefinition* Machine) { return Machine && Progress.CanBuy(*Machine, 0); });
	int32 Owned = 0;
	for (const UMachineDefinition* Machine : Game().GetMachines()) { Owned += Machine && Progress.OwnsMachine(*Machine); }
	GarageText->SetText(bCanUnlock ? LOCTEXT("CanUnlock", "NEW MACHINE!") : FText::Format(LOCTEXT("DoneOf", "{0} OF {1}"), Owned, Game().GetMachines().Num()));
	GarageText->SetColorAndOpacity(FSlateColor(bCanUnlock ? Style().Yellow : Style().Faded));
	const int32 Best = Settings().GetBestEndlessScore();
	EndlessText->SetText(Best > 0 ? FText::Format(LOCTEXT("Best", "BEST {0}"), Best) : LOCTEXT("HowFar", "HOW FAR?"));
	const ESaveState State = Settings().GetSaveState();
	NoticeText->SetText(State == ESaveState::FromCopy ? LOCTEXT("FromCopy", "Your saved game was damaged. A second copy was used, so the last run may be missing.")
		: State == ESaveState::Lost ? LOCTEXT("Lost", "Your saved game could not be read. A new one was started, and the damaged file was kept.") : FText::GetEmpty());
	NoticePlate->SetVisibility(FScreenBuilder::ShownIf(State == ESaveState::FromCopy || State == ESaveState::Lost));
}

void UMenuScreen::OnShown()
{
	Clock = 0.f;
}

void UMenuScreen::NativeTick(const FGeometry& Geometry, float DeltaSeconds)
{
	Super::NativeTick(Geometry, DeltaSeconds);
	Clock += FMath::Min(DeltaSeconds, 0.05f);
	LogoImage->SetRenderScale(FVector2D(Clock < 1.f ? Landing(Clock, 1.5f) : 1.f + 0.008f * FMath::Sin(1.7f * (Clock - 1.f))));
	PlayImage->SetRenderScale(FVector2D(1.f + 0.07f * FMath::Square(FMath::Sin(2.4f * Clock))));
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
		B.Add(Content, Head, 26.f);
		UHorizontalBox* Row = B.Row();
		for (int32 Number = 0; Number < Options.Num(); ++Number)
		{
			UGameButton* Button = B.Button(NAME_None, Options[Number], 27, B.Style.Slate, [Pick, Number] { Pick(Number); });
			B.Add(Row, B.Sized(Button, 0.f, 130.f), Number == 0 ? 0.f : 14.f, true);
			Out.Add(Button);
		}
		B.Add(Content, Row, 10.f);
	};
	AddChoice(LOCTEXT("Graphics", "Graphics"), TEXT("Picture"), {LOCTEXT("Low", "LOW"), LOCTEXT("Medium", "MEDIUM"), LOCTEXT("High", "HIGH")}, QualityButtons,
		[this](int32 Number) { Settings().SetQuality(Number); });
	AddChoice(LOCTEXT("Sound", "Sound"), TEXT("Sound"), {LOCTEXT("Off", "OFF"), LOCTEXT("Quiet", "1"), LOCTEXT("Middle", "2"), LOCTEXT("Full", "3")}, VolumeButtons,
		[this](int32 Number) { Settings().SetVolumeStep(Number); });
	AddChoice(LOCTEXT("Music", "Music"), TEXT("Music"), {LOCTEXT("Off", "OFF"), LOCTEXT("Quiet", "1"), LOCTEXT("Middle", "2"), LOCTEXT("Full", "3")}, MusicButtons,
		[this](int32 Number) { Settings().SetMusicStep(Number); });
	AddChoice(LOCTEXT("Vibration", "Vibration"), TEXT("Vibration"), {LOCTEXT("Off", "OFF"), LOCTEXT("On", "ON")}, VibrationButtons,
		[this](int32 Number) { if (Settings().GetVibration() != (Number == 1)) { Settings().SetVibration(Number == 1); } });
	AddChoice(LOCTEXT("Tips", "Tips for new players"), TEXT("Flag"), {LOCTEXT("Off", "OFF"), LOCTEXT("On", "ON")}, TipButtons,
		[this](int32 Number) { Settings().SetTips(Number == 1); });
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
	Mark(MusicButtons, Settings().GetMusicStep());
	Mark(VibrationButtons, Settings().GetVibration() ? 1 : 0);
	Mark(TipButtons, Settings().GetTips() ? 1 : 0);
}

UWidget* UCreditsScreen::Build(const FScreenBuilder& B)
{
	UOverlay* Root = B.Layers();
	B.Add(Root, B.Backdrop());
	USafeZone* Safe = B.Tree.ConstructWidget<USafeZone>();
	Safe->SetVisibility(ESlateVisibility::SelfHitTestInvisible);
	B.Add(Root, Safe);
	UVerticalBox* Rows = B.Column();
	Safe->AddChild(B.Plate(Rows, FLinearColor::Transparent, FMargin(UScreenStyle::Edge, 36.f, UScreenStyle::Edge, 0.f), 0.f));
	B.Add(Rows, BuildHeader(B, LOCTEXT("CreditsTitle", "CREDITS"), false));
	UScrollBox* List = B.Tree.ConstructWidget<UScrollBox>();
	List->SetScrollBarVisibility(ESlateVisibility::Collapsed);
	B.Add(Rows, List, 26.f, HAlign_Fill, true);

	constexpr float Wide = 880.f;
	auto AddPart = [&B, List](const FText& Head, const FText& Body, int32 Size)
	{
		UVerticalBox* Part = B.Column();
		B.Add(Part, B.Title(Head, 34, B.Style.Yellow));
		B.Add(Part, B.Paragraph(Body, Size, B.Style.Paper, Wide), 6.f);
		UVerticalBox* Space = B.Column();
		B.Add(Space, B.Plate(Part, B.Style.Ink, FMargin(32.f, 24.f, 32.f, 28.f)), List->GetChildrenCount() == 0 ? 0.f : 22.f);
		List->AddChild(Space);
	};
	UVerticalBox* Top = B.Column();
	B.Add(Top, B.Picture(B.Style.Logo, FVector2D(700.0, 350.0)), 0.f, HAlign_Center);
	List->AddChild(Top);
	AddPart(LOCTEXT("GameHead", "THE GAME"), LOCTEXT("Game", "Machines, roads, landscapes, pictures, sounds and music were made for ROAD CRASH."), 32);
	AddPart(LOCTEXT("FontHead", "LETTERING"), LOCTEXT("Fonts", "Bungee. Copyright 2023 The Bungee Project Authors (github.com/djrrb/Bungee)\n\nBarlow Condensed. Copyright 2017 The Barlow Project Authors (github.com/jpt/barlow)\n\nBoth are used under the SIL Open Font License, Version 1.1, which is printed below."), 32);
	AddPart(LOCTEXT("EngineHead", "ENGINE"), LOCTEXT("Unreal", "ROAD CRASH uses Unreal Engine. Unreal is a trademark or registered trademark of Epic Games, Inc. in the United States of America and elsewhere. Unreal Engine, Copyright 1998 - 2026, Epic Games, Inc. All rights reserved."), 32);
	// The same files that lie in the folder Licences of the game.
	TArray<FString> Files;
	const FString Folder = FPaths::ProjectContentDir() / TEXT("Licences");
	IFileManager::Get().FindFiles(Files, *(Folder / TEXT("*.txt")), true, false);
	Files.Sort();
	for (const FString& File : Files)
	{
		FString Licence;
		if (FFileHelper::LoadFileToString(Licence, *(Folder / File))) { AddPart(FText::Format(LOCTEXT("LicenceHead", "LICENCE OF {0}"), FText::FromString(FPaths::GetBaseFilename(File).Replace(TEXT("OFL-"), TEXT("")).ToUpper())), FText::FromString(Licence), 23); }
	}
	List->AddChild(B.Sized(nullptr, 0.f, 80.f));
	return Root;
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
	LevelText->SetText(Level ? FText::Format(LOCTEXT("NumberAndName", "Level {0}   {1}"), Campaign()->NumberOf(Level->Id), Level->Name)
		: Game().GetJourney().IsOn() ? LOCTEXT("JourneyRun", "Journey") : LOCTEXT("EndlessRun", "Endless"));
	FillMissions(Missions, Level, true, 520.f);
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
