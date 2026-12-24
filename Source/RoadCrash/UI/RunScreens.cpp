#include "UI/RunScreens.h"

#include "Blueprint/WidgetTree.h"
#include "Brushes/SlateRoundedBoxBrush.h"
#include "Components/Border.h"
#include "Components/BorderSlot.h"
#include "Components/Button.h"
#include "Components/ButtonSlot.h"
#include "Components/HorizontalBox.h"
#include "Components/HorizontalBoxSlot.h"
#include "Components/Image.h"
#include "Components/Overlay.h"
#include "Components/OverlaySlot.h"
#include "Components/ProgressBar.h"
#include "Components/SafeZone.h"
#include "Components/SizeBox.h"
#include "Components/Spacer.h"
#include "Components/TextBlock.h"
#include "Components/VerticalBox.h"
#include "Components/VerticalBoxSlot.h"
#include "Engine/Font.h"
#include "Engine/GameInstance.h"
#include "Engine/Texture2D.h"
#include "Engine/World.h"
#include "Game/RoadCrashGameMode.h"
#include "Game/RoadCrashSettings.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Run/RunBalance.h"

#include UE_INLINE_GENERATED_CPP_BY_NAME(RunScreens)

#define LOCTEXT_NAMESPACE "RunScreens"

namespace
{
	// Sizes are in units of a 1080 wide screen; Unreal scales them to the phone.
	constexpr float ButtonHeight = 150.f;
	constexpr float CardWidth = 860.f;

	UVerticalBoxSlot* AddRow(UVerticalBox* Box, UWidget* Child, float Above, EHorizontalAlignment Align = HAlign_Fill)
	{
		UVerticalBoxSlot* Row = Box->AddChildToVerticalBox(Child);
		Row->SetPadding(FMargin(0.f, Above, 0.f, 0.f));
		Row->SetHorizontalAlignment(Align);
		return Row;
	}

	UOverlaySlot* AddLayer(UOverlay* Overlay, UWidget* Child, EHorizontalAlignment Horizontal, EVerticalAlignment Vertical, const FMargin& Padding = FMargin(0.f))
	{
		UOverlaySlot* Layer = Overlay->AddChildToOverlay(Child);
		Layer->SetHorizontalAlignment(Horizontal);
		Layer->SetVerticalAlignment(Vertical);
		Layer->SetPadding(Padding);
		return Layer;
	}

	UHorizontalBoxSlot* AddColumn(UHorizontalBox* Box, UWidget* Child, float Before = 0.f, bool bFill = false)
	{
		UHorizontalBoxSlot* Column = Box->AddChildToHorizontalBox(Child);
		Column->SetPadding(FMargin(Before, 0.f, 0.f, 0.f));
		Column->SetVerticalAlignment(VAlign_Center);
		if (bFill)
		{
			Column->SetSize(FSlateChildSize(ESlateSizeRule::Fill));
		}
		return Column;
	}

	FButtonStyle ButtonStyle(const FLinearColor& Color, const FLinearColor& Edge)
	{
		const FVector4 Corners(36.0, 36.0, 36.0, 36.0);
		FButtonStyle Style;
		Style.SetNormal(FSlateRoundedBoxBrush(Color, Corners, Edge, 7.f));
		Style.SetHovered(FSlateRoundedBoxBrush(Color, Corners, Edge, 7.f));
		Style.SetPressed(FSlateRoundedBoxBrush(Color * FLinearColor(0.7f, 0.7f, 0.7f, 1.f), Corners, Edge, 7.f));
		Style.SetNormalPadding(FMargin(24.f, 4.f, 24.f, 12.f));
		Style.SetPressedPadding(FMargin(24.f, 10.f, 24.f, 6.f));
		return Style;
	}
}

UTextBlock* URunScreens::MakeText(const FText& Text, int32 Size, const FLinearColor& Color, int32 Outline)
{
	UTextBlock* Block = WidgetTree->ConstructWidget<UTextBlock>();
	FSlateFontInfo Style(Font, Size, TEXT("Bold"));
	Style.OutlineSettings.OutlineSize = Outline;
	Style.OutlineSettings.OutlineColor = Ink;
	Block->SetFont(Style);
	Block->SetColorAndOpacity(FSlateColor(Color));
	Block->SetText(Text);
	Block->SetJustification(ETextJustify::Center);
	Block->SetVisibility(ESlateVisibility::HitTestInvisible);
	return Block;
}

UImage* URunScreens::MakeIcon(UTexture2D* Texture, float Size)
{
	UImage* Image = WidgetTree->ConstructWidget<UImage>();
	FSlateBrush Brush;
	Brush.SetResourceObject(Texture);
	Brush.SetImageSize(FVector2f(Size));
	Image->SetBrush(Brush);
	Image->SetVisibility(ESlateVisibility::HitTestInvisible);
	return Image;
}

UProgressBar* URunScreens::MakeBar(const FLinearColor& Color)
{
	UProgressBar* Bar = WidgetTree->ConstructWidget<UProgressBar>();
	const FVector4 Corners(18.0, 18.0, 18.0, 18.0);
	FProgressBarStyle Style;
	Style.SetBackgroundImage(FSlateRoundedBoxBrush(FLinearColor(Ink.R, Ink.G, Ink.B, 0.75f), Corners, Ink, 5.f));
	Style.SetFillImage(FSlateRoundedBoxBrush(FLinearColor::White, Corners, Ink, 5.f));
	Bar->SetWidgetStyle(Style);
	Bar->SetFillColorAndOpacity(Color);
	Bar->SetPercent(1.f);
	Bar->SetVisibility(ESlateVisibility::HitTestInvisible);
	return Bar;
}

UButton* URunScreens::MakeButton(const FText& Text, const FLinearColor& Color, int32 TextSize, UTextBlock** OutText)
{
	UButton* Button = WidgetTree->ConstructWidget<UButton>();
	Button->SetStyle(ButtonStyle(Color, Ink));
	Button->SetClickMethod(EButtonClickMethod::DownAndUp);
	Button->SetTouchMethod(EButtonTouchMethod::DownAndUp);
	UTextBlock* Label = MakeText(Text, TextSize, Paper, 4);
	UButtonSlot* Inside = Cast<UButtonSlot>(Button->AddChild(Label));
	Inside->SetHorizontalAlignment(HAlign_Center);
	Inside->SetVerticalAlignment(VAlign_Center);
	if (OutText)
	{
		*OutText = Label;
	}
	return Button;
}

UBorder* URunScreens::MakeCard(UVerticalBox*& OutContent)
{
	// The shade behind the card also catches touches, so that nothing below reacts.
	UBorder* Shade = WidgetTree->ConstructWidget<UBorder>();
	Shade->SetBrushColor(FLinearColor(Ink.R, Ink.G, Ink.B, 0.55f));
	Shade->SetHorizontalAlignment(HAlign_Center);
	Shade->SetVerticalAlignment(VAlign_Center);

	USizeBox* Size = WidgetTree->ConstructWidget<USizeBox>();
	Size->SetWidthOverride(CardWidth);
	Shade->AddChild(Size);

	UBorder* Card = WidgetTree->ConstructWidget<UBorder>();
	Card->SetBrush(FSlateRoundedBoxBrush(FLinearColor(0.045f, 0.065f, 0.11f), FVector4(56.0, 56.0, 56.0, 56.0), Yellow, 8.f));
	Card->SetPadding(FMargin(64.f, 56.f, 64.f, 64.f));
	Size->AddChild(Card);

	OutContent = WidgetTree->ConstructWidget<UVerticalBox>();
	Card->AddChild(OutContent);
	return Shade;
}

UWidget* URunScreens::BuildDisplay()
{
	USafeZone* Safe = WidgetTree->ConstructWidget<USafeZone>();
	Safe->SetVisibility(ESlateVisibility::SelfHitTestInvisible);
	UOverlay* Layers = WidgetTree->ConstructWidget<UOverlay>();
	Layers->SetVisibility(ESlateVisibility::SelfHitTestInvisible);
	Safe->AddChild(Layers);

	// Left: health and water
	UVerticalBox* Left = WidgetTree->ConstructWidget<UVerticalBox>();
	Left->SetVisibility(ESlateVisibility::HitTestInvisible);
	auto AddGauge = [this, Left](UTexture2D* Icon, const FLinearColor& Color, float Above, TObjectPtr<UImage>& OutIcon, TObjectPtr<UProgressBar>& OutBar)
	{
		UHorizontalBox* Row = WidgetTree->ConstructWidget<UHorizontalBox>();
		OutIcon = MakeIcon(Icon, 74.f);
		OutBar = MakeBar(Color);
		USizeBox* Size = WidgetTree->ConstructWidget<USizeBox>();
		Size->SetWidthOverride(300.f);
		Size->SetHeightOverride(44.f);
		Size->AddChild(OutBar);
		AddColumn(Row, OutIcon);
		AddColumn(Row, Size, 10.f);
		AddRow(Left, Row, Above);
	};
	AddGauge(HealthIcon, Teal, 0.f, HealthImage, HealthBar);
	AddGauge(WaterIcon, Blue, 2.f, WaterImage, WaterBar);
	AddLayer(Layers, Left, HAlign_Left, VAlign_Top, FMargin(36.f, 36.f, 0.f, 0.f));

	// Right: pause, with score and stars beside it
	UHorizontalBox* Right = WidgetTree->ConstructWidget<UHorizontalBox>();
	Right->SetVisibility(ESlateVisibility::SelfHitTestInvisible);
	UVerticalBox* Numbers = WidgetTree->ConstructWidget<UVerticalBox>();
	Numbers->SetVisibility(ESlateVisibility::HitTestInvisible);
	ScoreText = MakeText(FText::AsNumber(0), 58, Paper, 6);
	AddRow(Numbers, ScoreText, 0.f, HAlign_Right);
	UHorizontalBox* StarRow = WidgetTree->ConstructWidget<UHorizontalBox>();
	StarImage = MakeIcon(StarIcon, 62.f);
	StarText = MakeText(FText::AsNumber(0), 38, Yellow, 5);
	AddColumn(StarRow, StarImage);
	AddColumn(StarRow, StarText, 10.f);
	AddRow(Numbers, StarRow, 0.f, HAlign_Right);
	AddColumn(Right, Numbers);

	UButton* PauseButton = WidgetTree->ConstructWidget<UButton>();
	PauseButton->SetStyle(ButtonStyle(Yellow, Ink));
	UButtonSlot* PauseSlot = Cast<UButtonSlot>(PauseButton->AddChild(MakeIcon(PauseIcon, 88.f)));
	PauseSlot->SetHorizontalAlignment(HAlign_Center);
	PauseSlot->SetVerticalAlignment(VAlign_Center);
	PauseSlot->SetPadding(FMargin(0.f));
	PauseButton->OnClicked.AddDynamic(this, &URunScreens::Pause);
	USizeBox* PauseSize = WidgetTree->ConstructWidget<USizeBox>();
	PauseSize->SetWidthOverride(140.f);
	PauseSize->SetHeightOverride(140.f);
	PauseSize->AddChild(PauseButton);
	AddColumn(Right, PauseSize, 28.f);
	AddLayer(Layers, Right, HAlign_Right, VAlign_Top, FMargin(0.f, 32.f, 32.f, 0.f));

	// Below them: progress in a level, or distance in endless mode
	UVerticalBox* Middle = WidgetTree->ConstructWidget<UVerticalBox>();
	Middle->SetVisibility(ESlateVisibility::HitTestInvisible);
	LevelBar = MakeBar(Yellow);
	USizeBox* LevelSize = WidgetTree->ConstructWidget<USizeBox>();
	LevelSize->SetWidthOverride(620.f);
	LevelSize->SetHeightOverride(30.f);
	LevelSize->AddChild(LevelBar);
	AddRow(Middle, LevelSize, 0.f, HAlign_Center);
	DistanceText = MakeText(FText::GetEmpty(), 32, Paper, 5);
	AddRow(Middle, DistanceText, 4.f, HAlign_Center);
	AddLayer(Layers, Middle, HAlign_Center, VAlign_Top, FMargin(0.f, 212.f, 0.f, 0.f));

	MessageText = MakeText(FText::GetEmpty(), 64, Yellow, 8);
	MessageText->SetRenderOpacity(0.f);
	AddLayer(Layers, MessageText, HAlign_Center, VAlign_Top, FMargin(0.f, 360.f, 0.f, 0.f));
	return Safe;
}

UWidget* URunScreens::BuildMenu()
{
	USafeZone* Safe = WidgetTree->ConstructWidget<USafeZone>();
	Safe->SetVisibility(ESlateVisibility::SelfHitTestInvisible);
	UOverlay* Layers = WidgetTree->ConstructWidget<UOverlay>();
	Layers->SetVisibility(ESlateVisibility::SelfHitTestInvisible);
	Safe->AddChild(Layers);

	UVerticalBox* Title = WidgetTree->ConstructWidget<UVerticalBox>();
	Title->SetVisibility(ESlateVisibility::HitTestInvisible);
	UTextBlock* Road = MakeText(LOCTEXT("Road", "ROAD"), 150, Paper, 14);
	UTextBlock* Crash = MakeText(LOCTEXT("Crash", "CRASH"), 176, Yellow, 16);
	Road->SetRenderTransformAngle(-4.f);
	Crash->SetRenderTransformAngle(-4.f);
	AddRow(Title, Road, 0.f, HAlign_Center);
	AddRow(Title, Crash, -70.f, HAlign_Center);
	AddLayer(Layers, Title, HAlign_Center, VAlign_Top, FMargin(0.f, 130.f, 0.f, 0.f));

	UVerticalBox* Buttons = WidgetTree->ConstructWidget<UVerticalBox>();
	Buttons->SetVisibility(ESlateVisibility::SelfHitTestInvisible);
	auto AddMode = [this, Buttons](const FText& Name, const FLinearColor& Color, float Above, TObjectPtr<UTextBlock>& OutBest)
	{
		UButton* Button = WidgetTree->ConstructWidget<UButton>();
		Button->SetStyle(ButtonStyle(Color, Ink));
		UVerticalBox* Lines = WidgetTree->ConstructWidget<UVerticalBox>();
		Lines->SetVisibility(ESlateVisibility::HitTestInvisible);
		AddRow(Lines, MakeText(Name, 60, Paper, 6), 0.f, HAlign_Center);
		OutBest = MakeText(FText::GetEmpty(), 30, Paper, 3);
		AddRow(Lines, OutBest, -6.f, HAlign_Center);
		UButtonSlot* Inside = Cast<UButtonSlot>(Button->AddChild(Lines));
		Inside->SetHorizontalAlignment(HAlign_Center);
		Inside->SetVerticalAlignment(VAlign_Center);
		USizeBox* Size = WidgetTree->ConstructWidget<USizeBox>();
		Size->SetWidthOverride(780.f);
		Size->SetHeightOverride(196.f);
		Size->AddChild(Button);
		AddRow(Buttons, Size, Above, HAlign_Center);
		return Button;
	};
	AddMode(LOCTEXT("Level", "COUNTRY ROAD"), Orange, 0.f, LevelBestText)->OnClicked.AddDynamic(this, &URunScreens::PlayLevel);
	AddMode(LOCTEXT("Endless", "ENDLESS"), Teal, 30.f, EndlessBestText)->OnClicked.AddDynamic(this, &URunScreens::PlayEndless);

	UButton* SettingsButton = MakeButton(LOCTEXT("Settings", "SETTINGS"), FLinearColor(0.10f, 0.14f, 0.22f), 38);
	SettingsButton->OnClicked.AddDynamic(this, &URunScreens::OpenSettings);
	USizeBox* Size = WidgetTree->ConstructWidget<USizeBox>();
	Size->SetWidthOverride(440.f);
	Size->SetHeightOverride(132.f);
	Size->AddChild(SettingsButton);
	AddRow(Buttons, Size, 34.f, HAlign_Center);
	AddLayer(Layers, Buttons, HAlign_Center, VAlign_Bottom, FMargin(0.f, 0.f, 0.f, 130.f));
	return Safe;
}

UWidget* URunScreens::BuildPause()
{
	UVerticalBox* Content = nullptr;
	UBorder* Panel = MakeCard(Content);
	AddRow(Content, MakeText(LOCTEXT("Paused", "PAUSED"), 84, Yellow, 6), 0.f);
	auto Add = [this, Content](const FText& Text, const FLinearColor& Color, float Above)
	{
		UButton* Button = MakeButton(Text, Color, 48);
		USizeBox* Size = WidgetTree->ConstructWidget<USizeBox>();
		Size->SetHeightOverride(ButtonHeight);
		Size->AddChild(Button);
		AddRow(Content, Size, Above);
		return Button;
	};
	const FLinearColor Quiet(0.10f, 0.14f, 0.22f);
	Add(LOCTEXT("Resume", "RESUME"), Teal, 44.f)->OnClicked.AddDynamic(this, &URunScreens::Resume);
	Add(LOCTEXT("Restart", "RESTART"), Orange, 26.f)->OnClicked.AddDynamic(this, &URunScreens::Restart);
	Add(LOCTEXT("Settings", "SETTINGS"), Quiet, 26.f)->OnClicked.AddDynamic(this, &URunScreens::OpenSettings);
	Add(LOCTEXT("Menu", "MENU"), Quiet, 26.f)->OnClicked.AddDynamic(this, &URunScreens::Menu);
	return Panel;
}

UWidget* URunScreens::BuildResult()
{
	UVerticalBox* Content = nullptr;
	UBorder* Panel = MakeCard(Content);
	ResultTitle = MakeText(FText::GetEmpty(), 80, Yellow, 6);
	AddRow(Content, ResultTitle, 0.f);
	ResultScore = MakeText(FText::GetEmpty(), 150, Paper, 8);
	AddRow(Content, ResultScore, 16.f);
	ResultBest = MakeText(FText::GetEmpty(), 40, Yellow, 4);
	AddRow(Content, ResultBest, -10.f);

	UHorizontalBox* Row = WidgetTree->ConstructWidget<UHorizontalBox>();
	ResultStars = MakeText(FText::GetEmpty(), 50, Paper, 4);
	ResultDistance = MakeText(FText::GetEmpty(), 50, Paper, 4);
	AddColumn(Row, MakeIcon(StarIcon, 84.f));
	AddColumn(Row, ResultStars, 14.f);
	AddColumn(Row, ResultDistance, 80.f);
	AddRow(Content, Row, 34.f, HAlign_Center);

	auto Add = [this, Content](const FText& Text, const FLinearColor& Color, float Above)
	{
		UButton* Button = MakeButton(Text, Color, 52);
		USizeBox* Size = WidgetTree->ConstructWidget<USizeBox>();
		Size->SetHeightOverride(ButtonHeight);
		Size->AddChild(Button);
		AddRow(Content, Size, Above);
		return Button;
	};
	Add(LOCTEXT("Again", "PLAY AGAIN"), Orange, 48.f)->OnClicked.AddDynamic(this, &URunScreens::Restart);
	Add(LOCTEXT("Menu", "MENU"), FLinearColor(0.10f, 0.14f, 0.22f), 26.f)->OnClicked.AddDynamic(this, &URunScreens::Menu);
	return Panel;
}

UWidget* URunScreens::BuildSettings()
{
	UVerticalBox* Content = nullptr;
	UBorder* Panel = MakeCard(Content);
	AddRow(Content, MakeText(LOCTEXT("SettingsTitle", "SETTINGS"), 76, Yellow, 6), 0.f);

	AddRow(Content, MakeText(LOCTEXT("Graphics", "GRAPHICS"), 36, Paper), 36.f);
	UHorizontalBox* Row = WidgetTree->ConstructWidget<UHorizontalBox>();
	const FText Names[] = {LOCTEXT("Low", "LOW"), LOCTEXT("Medium", "MEDIUM"), LOCTEXT("High", "HIGH")};
	QualityButtons.Reset();
	for (const FText& Name : Names)
	{
		UButton* Button = MakeButton(Name, Teal, 34);
		USizeBox* Size = WidgetTree->ConstructWidget<USizeBox>();
		Size->SetHeightOverride(ButtonHeight);
		Size->AddChild(Button);
		AddColumn(Row, Size, QualityButtons.IsEmpty() ? 0.f : 16.f, true);
		QualityButtons.Add(Button);
	}
	QualityButtons[0]->OnClicked.AddDynamic(this, &URunScreens::QualityLow);
	QualityButtons[1]->OnClicked.AddDynamic(this, &URunScreens::QualityMedium);
	QualityButtons[2]->OnClicked.AddDynamic(this, &URunScreens::QualityHigh);
	AddRow(Content, Row, 12.f);

	auto Add = [this, Content](const FText& Text, const FLinearColor& Color, float Above, UTextBlock** OutText)
	{
		UButton* Button = MakeButton(Text, Color, 44, OutText);
		USizeBox* Size = WidgetTree->ConstructWidget<USizeBox>();
		Size->SetHeightOverride(ButtonHeight);
		Size->AddChild(Button);
		AddRow(Content, Size, Above);
		return Button;
	};
	const FLinearColor Quiet(0.10f, 0.14f, 0.22f);
	UTextBlock* Volume = nullptr;
	UTextBlock* Vibration = nullptr;
	Add(FText::GetEmpty(), Quiet, 44.f, &Volume)->OnClicked.AddDynamic(this, &URunScreens::NextVolume);
	Add(FText::GetEmpty(), Quiet, 26.f, &Vibration)->OnClicked.AddDynamic(this, &URunScreens::ToggleVibration);
	Add(LOCTEXT("Done", "DONE"), Orange, 44.f, nullptr)->OnClicked.AddDynamic(this, &URunScreens::CloseSettings);
	VolumeText = Volume;
	VibrationText = Vibration;
	return Panel;
}

TSharedRef<SWidget> URunScreens::RebuildWidget()
{
	if (WidgetTree && !WidgetTree->RootWidget)
	{
		UOverlay* Root = WidgetTree->ConstructWidget<UOverlay>();
		Root->SetVisibility(ESlateVisibility::SelfHitTestInvisible);
		WidgetTree->RootWidget = Root;

		DustImage = WidgetTree->ConstructWidget<UImage>();
		DustImage->SetVisibility(ESlateVisibility::Collapsed);
		AddLayer(Root, DustImage, HAlign_Fill, VAlign_Fill);
		DisplayPanel = BuildDisplay();
		MenuPanel = BuildMenu();
		PausePanel = BuildPause();
		ResultPanel = BuildResult();
		SettingsPanel = BuildSettings();
		for (UWidget* Panel : {DisplayPanel.Get(), MenuPanel.Get(), PausePanel.Get(), ResultPanel.Get(), SettingsPanel.Get()})
		{
			AddLayer(Root, Panel, HAlign_Fill, VAlign_Fill);
		}
	}
	return Super::RebuildWidget();
}

void URunScreens::NativeConstruct()
{
	Super::NativeConstruct();
	GameMode = GetWorld()->GetAuthGameMode<ARoadCrashGameMode>();
	Settings = GetGameInstance() ? GetGameInstance()->GetSubsystem<URoadCrashSettings>() : nullptr;
	if (DustMaterial)
	{
		DustInstance = UMaterialInstanceDynamic::Create(DustMaterial, this);
		DustImage->SetBrushFromMaterial(DustInstance);
	}
	if (GameMode.IsValid() && Settings.IsValid())
	{
		GameMode->OnRunEvent.AddUObject(this, &URunScreens::OnRunEvent);
		GameMode->OnRunStateChanged.AddUObject(this, &URunScreens::OnRunStateChanged);
		Settings->OnChanged.AddUObject(this, &URunScreens::UpdateSettings);
		UpdateSettings();
		OnRunStateChanged(GameMode->GetRun().GetState());
	}
}

void URunScreens::NativeDestruct()
{
	if (GameMode.IsValid())
	{
		GameMode->OnRunEvent.RemoveAll(this);
		GameMode->OnRunStateChanged.RemoveAll(this);
	}
	if (Settings.IsValid())
	{
		Settings->OnChanged.RemoveAll(this);
	}
	Super::NativeDestruct();
}

bool URunScreens::GoBack()
{
	if (!SettingsPanel || !SettingsPanel->IsVisible())
	{
		return false;
	}
	CloseSettings();
	return true;
}

void URunScreens::ShowPanel(UWidget* Shown)
{
	for (UWidget* Panel : {MenuPanel.Get(), PausePanel.Get(), ResultPanel.Get(), SettingsPanel.Get()})
	{
		// The menu lets touches through between its buttons; cards catch them.
		Panel->SetVisibility(Panel != Shown ? ESlateVisibility::Collapsed
			: Panel == MenuPanel ? ESlateVisibility::SelfHitTestInvisible : ESlateVisibility::Visible);
	}
}

void URunScreens::OnRunStateChanged(ERunState State)
{
	const FRunSimulation& Run = GameMode->GetRun();
	const bool bLevel = Run.GetMode() == ERunMode::Level;
	DisplayPanel->SetVisibility(State == ERunState::Running || State == ERunState::Paused ? ESlateVisibility::SelfHitTestInvisible : ESlateVisibility::Collapsed);
	PanelBehindSettings = nullptr;

	switch (State)
	{
	case ERunState::Menu:
		LevelBestText->SetText(Settings->GetBestScore(ERunMode::Level) > 0
			? FText::Format(LOCTEXT("Best", "BEST {0}"), Settings->GetBestScore(ERunMode::Level))
			: FText::Format(LOCTEXT("Metres", "{0} M TO THE FINISH"), FMath::RoundToInt32(GameMode->GetBalance().LevelLengthMetres)));
		EndlessBestText->SetText(Settings->GetBestScore(ERunMode::Endless) > 0
			? FText::Format(LOCTEXT("Best", "BEST {0}"), Settings->GetBestScore(ERunMode::Endless))
			: LOCTEXT("HowFar", "HOW FAR CAN YOU DRILL?"));
		ShowPanel(MenuPanel);
		break;
	case ERunState::Running:
		ShowPanel(nullptr);
		if (Run.GetDistance() <= 0.0)
		{
			ShownHealth = ShownWater = 1.f;
			HealthBar->SetPercent(1.f);
			WaterBar->SetPercent(1.f);
			LevelBar->SetPercent(0.f);
			StarPulse = WaterPulse = HealthPulse = 0.f;
			LevelBar->SetVisibility(bLevel ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed);
			UpdateNumbers(true);
			ShowMessage(LOCTEXT("Go", "DRILL!"), Yellow, 1.1f);
		}
		break;
	case ERunState::Paused:
		ShowPanel(PausePanel);
		break;
	default:
		ResultTitle->SetText(State == ERunState::Completed ? LOCTEXT("Completed", "ROAD CLEARED!") : LOCTEXT("Failed", "BROKEN DOWN"));
		ResultTitle->SetColorAndOpacity(FSlateColor(State == ERunState::Completed ? Yellow : FLinearColor(1.f, 0.22f, 0.12f)));
		ResultScore->SetText(FText::AsNumber(Run.GetScore()));
		ResultBest->SetText(GameMode->WasNewBest() ? LOCTEXT("NewBest", "NEW BEST!")
			: FText::Format(LOCTEXT("Best", "BEST {0}"), Settings->GetBestScore(Run.GetMode())));
		ResultStars->SetText(FText::AsNumber(Run.GetStars()));
		ResultDistance->SetText(FText::Format(LOCTEXT("Distance", "{0} M"), Run.GetMetres()));
		ShowPanel(ResultPanel);
		break;
	}
}

void URunScreens::OnRunEvent(const FRunEvent& Event)
{
	switch (Event.Type)
	{
	case ERunEvent::StarCollected:
		StarPulse = 1.f;
		break;
	case ERunEvent::WaterCollected:
		WaterPulse = 1.f;
		ShowMessage(LOCTEXT("Refill", "+ WATER"), FLinearColor(0.25f, 0.72f, 1.f), 0.8f);
		break;
	case ERunEvent::ObstacleHit:
		HealthPulse = 1.f;
		break;
	case ERunEvent::LowHealth:
		ShowMessage(LOCTEXT("LowHealth", "BADLY DAMAGED!"), FLinearColor(1.f, 0.22f, 0.12f), 1.6f);
		break;
	case ERunEvent::LowWater:
		ShowMessage(LOCTEXT("LowWater", "LOW WATER!"), FLinearColor(0.25f, 0.72f, 1.f), 1.6f);
		break;
	case ERunEvent::WaterEmpty:
		ShowMessage(LOCTEXT("NoWater", "OUT OF WATER!"), FLinearColor(1.f, 0.22f, 0.12f), 1.8f);
		break;
	default:
		break;
	}
}

void URunScreens::ShowMessage(const FText& Text, const FLinearColor& Color, float Seconds)
{
	MessageText->SetText(Text);
	MessageText->SetColorAndOpacity(FSlateColor(Color));
	MessageLeft = Seconds;
}

void URunScreens::UpdateNumbers(bool bForce)
{
	// Text is laid out again only when the number on screen changes.
	const FRunSimulation& Run = GameMode->GetRun();
	if (bForce || Run.GetScore() != ShownScore)
	{
		ShownScore = Run.GetScore();
		ScoreText->SetText(FText::AsNumber(ShownScore));
	}
	if (bForce || Run.GetStars() != ShownStars)
	{
		ShownStars = Run.GetStars();
		StarText->SetText(FText::AsNumber(ShownStars));
	}
	const bool bLevel = Run.GetMode() == ERunMode::Level;
	const int32 Metres = bLevel ? FMath::Max(0, FMath::CeilToInt32(GameMode->GetBalance().LevelLengthMetres) - Run.GetMetres()) : Run.GetMetres();
	if (bForce || Metres / 5 != ShownMetres / 5)
	{
		ShownMetres = Metres;
		DistanceText->SetText(FText::Format(bLevel ? LOCTEXT("ToGo", "{0} M TO GO") : LOCTEXT("Distance", "{0} M"), Metres / 5 * 5));
	}
}

void URunScreens::NativeTick(const FGeometry& Geometry, float DeltaSeconds)
{
	Super::NativeTick(Geometry, DeltaSeconds);
	if (!GameMode.IsValid())
	{
		return;
	}
	const FRunSimulation& Run = GameMode->GetRun();
	const float Dust = Run.GetDust();
	if (DustInstance && !FMath::IsNearlyEqual(Dust, ShownDust, 0.004f))
	{
		ShownDust = Dust;
		DustInstance->SetScalarParameterValue(TEXT("Dust"), Dust);
		DustImage->SetVisibility(Dust > 0.01f ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed);
	}
	if (Run.GetState() != ERunState::Running)
	{
		return;
	}
	Clock += DeltaSeconds;
	UpdateNumbers(false);

	auto Follow = [DeltaSeconds](float& Shown, float Target, UProgressBar* Bar)
	{
		if (!FMath::IsNearlyEqual(Shown, Target, 0.001f))
		{
			Shown = FMath::FInterpTo(Shown, Target, DeltaSeconds, 12.f);
			Bar->SetPercent(Shown);
		}
	};
	Follow(ShownHealth, Run.GetHealthFraction(), HealthBar);
	Follow(ShownWater, Run.GetWaterFraction(), WaterBar);
	if (Run.GetMode() == ERunMode::Level && FMath::Abs(LevelBar->GetPercent() - Run.GetLevelProgress()) > 0.002f)
	{
		LevelBar->SetPercent(Run.GetLevelProgress());
	}
	const URunBalance& Balance = GameMode->GetBalance();
	const bool bLowHealth = Run.GetHealthFraction() <= Balance.LowHealthFraction;
	const bool bLowWater = Run.GetWaterFraction() <= Balance.LowWaterFraction;
	HealthBar->SetFillColorAndOpacity(bLowHealth ? Red : Teal);

	auto Pulse = [DeltaSeconds, this](float& Amount, bool bWarning, UWidget* Widget)
	{
		Amount = FMath::Max(0.f, Amount - DeltaSeconds * 4.f);
		const float Scale = 1.f + 0.4f * Amount + (bWarning ? 0.12f + 0.12f * FMath::Sin(Clock * 9.f) : 0.f);
		if (Widget->GetRenderTransform().Scale.X != Scale)
		{
			Widget->SetRenderScale(FVector2D(Scale));
		}
	};
	Pulse(StarPulse, false, StarImage);
	Pulse(HealthPulse, bLowHealth, HealthImage);
	Pulse(WaterPulse, bLowWater, WaterImage);

	if (MessageLeft > 0.f)
	{
		MessageLeft = FMath::Max(0.f, MessageLeft - DeltaSeconds);
		MessageText->SetRenderOpacity(FMath::Min(1.f, MessageLeft * 4.f));
	}
}

void URunScreens::UpdateSettings()
{
	for (int32 Index = 0; Index < QualityButtons.Num(); ++Index)
	{
		QualityButtons[Index]->SetStyle(ButtonStyle(Index == Settings->GetQuality() ? Teal : FLinearColor(0.10f, 0.14f, 0.22f), Ink));
	}
	const FText Steps[] = {LOCTEXT("SoundOff", "SOUND: OFF"), LOCTEXT("SoundLow", "SOUND: LOW"), LOCTEXT("SoundMedium", "SOUND: MEDIUM"), LOCTEXT("SoundFull", "SOUND: FULL")};
	VolumeText->SetText(Steps[Settings->GetVolumeStep()]);
	VibrationText->SetText(Settings->GetVibration() ? LOCTEXT("VibrationOn", "VIBRATION: ON") : LOCTEXT("VibrationOff", "VIBRATION: OFF"));
}

void URunScreens::PlayLevel() { GameMode->StartRun(ERunMode::Level); }
void URunScreens::PlayEndless() { GameMode->StartRun(ERunMode::Endless); }
void URunScreens::Pause() { GameMode->PauseRun(); }
void URunScreens::Resume() { GameMode->ResumeRun(); }
void URunScreens::Restart() { GameMode->RestartRun(); }
void URunScreens::Menu() { GameMode->ReturnToMenu(); }

void URunScreens::OpenSettings()
{
	PanelBehindSettings = GameMode->GetRun().GetState() == ERunState::Paused ? PausePanel : MenuPanel;
	ShowPanel(SettingsPanel);
}

void URunScreens::CloseSettings() { ShowPanel(PanelBehindSettings ? PanelBehindSettings : MenuPanel); }

void URunScreens::QualityLow() { Settings->SetQuality(0); }
void URunScreens::QualityMedium() { Settings->SetQuality(1); }
void URunScreens::QualityHigh() { Settings->SetQuality(2); }

void URunScreens::NextVolume()
{
	Settings->SetVolumeStep((Settings->GetVolumeStep() + 1) % (URoadCrashSettings::MaxVolumeStep + 1));
}

void URunScreens::ToggleVibration() { Settings->SetVibration(!Settings->GetVibration()); }

#undef LOCTEXT_NAMESPACE
