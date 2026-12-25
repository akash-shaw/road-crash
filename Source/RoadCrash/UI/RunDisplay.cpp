#include "UI/RunDisplay.h"

#include "Blueprint/WidgetTree.h"
#include "Components/Border.h"
#include "Components/HorizontalBox.h"
#include "Components/Image.h"
#include "Components/Overlay.h"
#include "Components/ProgressBar.h"
#include "Components/SafeZone.h"
#include "Components/SizeBox.h"
#include "Components/TextBlock.h"
#include "Components/VerticalBox.h"
#include "Game/RoadCrashGameMode.h"
#include "Game/RoadCrashSettings.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Progress/Campaign.h"
#include "Progress/Tips.h"
#include "Road/EnvironmentDefinition.h"
#include "Road/WeatherDefinition.h"
#include "Run/RunBalance.h"
#include "UI/RunScreens.h"
#include "UI/ScreenStyle.h"

#include UE_INLINE_GENERATED_CPP_BY_NAME(RunDisplay)

#define LOCTEXT_NAMESPACE "RunDisplay"

namespace
{
	constexpr ETrackItem PowerUps[] = {ETrackItem::WaterJet, ETrackItem::Bumper, ETrackItem::Magnet, ETrackItem::Toolbox};
	/** A power-up blinks for its last seconds. */
	constexpr double EndingTime = 2.0;
	constexpr float SignTime = 2.6f;
	constexpr float TipTime = 4.2f;
	constexpr float TipLongest = 9.f;   // how to steer stays until the player has done it
	const FName PowerUpIcons[] = {TEXT("Jet"), TEXT("Bumper"), TEXT("Magnet"), TEXT("Toolbox")};
}

TSharedRef<SWidget> URunDisplay::RebuildWidget()
{
	if (WidgetTree->RootWidget || !Screens.IsValid())
	{
		return Super::RebuildWidget();
	}
	const FScreenBuilder B{*WidgetTree, Screens->GetStyle()};
	const UScreenStyle& Style = B.Style;
	SetVisibility(ESlateVisibility::SelfHitTestInvisible);
	UOverlay* Root = B.Layers();
	WidgetTree->RootWidget = Root;

	DustImage = WidgetTree->ConstructWidget<UImage>();
	DustImage->SetVisibility(ESlateVisibility::Collapsed);
	if (Style.DustMaterial)
	{
		DustInstance = UMaterialInstanceDynamic::Create(Style.DustMaterial, this);
		DustImage->SetBrushFromMaterial(DustInstance);
	}
	B.Add(Root, DustImage);

	USafeZone* Safe = WidgetTree->ConstructWidget<USafeZone>();
	Safe->SetVisibility(ESlateVisibility::SelfHitTestInvisible);
	UOverlay* Layers = B.Layers();
	Safe->AddChild(Layers);
	B.Add(Root, Safe);
	Panel = Safe;

	// Left: health and water
	UVerticalBox* Left = B.Column();
	auto AddGauge = [&B, Left](FName Icon, const FLinearColor& Color, float Above, TObjectPtr<UImage>& OutIcon, TObjectPtr<UProgressBar>& OutBar)
	{
		UHorizontalBox* Row = B.Row();
		OutIcon = B.Icon(Icon, 74.f);
		OutBar = B.Bar(Color);
		B.Add(Row, OutIcon);
		B.Add(Row, B.Sized(OutBar, 300.f, 44.f), 10.f);
		B.Add(Left, Row, Above);
	};
	AddGauge(TEXT("Health"), Style.Teal, 0.f, HealthImage, HealthBar);
	AddGauge(TEXT("Water"), Style.Blue, 2.f, WaterImage, WaterBar);

	// Under them: what the machine carries
	UHorizontalBox* Carried = B.Row();
	for (int32 Index = 0; Index < NumChips; ++Index)
	{
		UVerticalBox* Chip = B.Column();
		UOverlay* Face = B.Layers();
		Chips[Index].Seconds = B.Title(FText::GetEmpty(), 26, Style.Paper, 6);
		B.Add(Face, B.Icon(PowerUpIcons[Index], 82.f), HAlign_Center, VAlign_Center);
		B.Add(Face, Chips[Index].Seconds, HAlign_Right, VAlign_Bottom, FMargin(0.f, 0.f, -4.f, -8.f));
		B.Add(Chip, Face, 0.f, HAlign_Center);
		Chips[Index].Bar = B.Bar(Style.Yellow);
		B.Add(Chip, B.Sized(Chips[Index].Bar, 84.f, 18.f), 2.f);
		B.Add(Carried, Chip, 6.f, false, VAlign_Top);
		Chip->SetVisibility(ESlateVisibility::Collapsed);
		Chips[Index].Widget = Chip;
	}
	B.Add(Left, Carried, 8.f, HAlign_Left);
	B.Add(Layers, Left, HAlign_Left, VAlign_Top, FMargin(36.f, 36.f, 0.f, 0.f));

	// Right: pause, with score and stars beside it
	UHorizontalBox* Right = B.Row();
	UVerticalBox* Numbers = B.Column();
	ScoreText = B.Title(FText::AsNumber(0), 46, Style.Paper, 6);
	B.Add(Numbers, ScoreText, 0.f, HAlign_Right);
	UHorizontalBox* StarRow = B.Row();
	StarImage = B.Icon(TEXT("Star"), 60.f);
	StarText = B.Title(FText::AsNumber(0), 32, Style.Yellow, 5);
	B.Add(StarRow, StarImage);
	B.Add(StarRow, StarText, 10.f);
	B.Add(Numbers, StarRow, 2.f, HAlign_Right);
	B.Add(Right, Numbers);
	UGameButton* PauseButton = B.Button(TEXT("Pause"), FText::GetEmpty(), 46, Style.Slate, [this] { Screens->GetGameMode()->PauseRun(); });
	B.Add(Right, B.Sized(PauseButton, 140.f, 140.f), 26.f);
	B.Add(Layers, Right, HAlign_Right, VAlign_Top, FMargin(0.f, 32.f, 32.f, 0.f));

	// Below them: the way to the finish with the missions, or the distance
	UVerticalBox* Middle = B.Column();
	UHorizontalBox* Way = B.Row();
	LevelBar = B.Bar(Style.Yellow);
	B.Add(Way, B.Sized(LevelBar, 430.f, 30.f));
	B.Add(Way, B.Icon(TEXT("Flag"), 48.f), 8.f);
	for (int32 Index = 0; Index < 2; ++Index)
	{
		MissionMarks.Add(B.Icon(TEXT("Crown"), 48.f));
		B.Add(Way, MissionMarks.Last(), Index == 0 ? 20.f : 6.f);
	}
	LevelRow = Way;
	B.Add(Middle, Way, 0.f, HAlign_Center);
	DistanceText = B.Title(FText::GetEmpty(), 34, Style.Paper, 4);
	B.Add(Middle, DistanceText, 4.f, HAlign_Center);
	B.Add(Layers, Middle, HAlign_Center, VAlign_Top, FMargin(0.f, 330.f, 0.f, 0.f));

	UVerticalBox* Lines = B.Column();
	SignSmall = B.Text(FText::GetEmpty(), 30, Style.Paper);
	SignLarge = B.Title(FText::GetEmpty(), 44, Style.Paper);
	B.Add(Lines, SignSmall, 0.f, HAlign_Center);
	B.Add(Lines, SignLarge, -6.f, HAlign_Center);
	Sign = B.Plate(B.Plate(Lines, Style.Teal, FMargin(40.f, 12.f, 40.f, 16.f), 18.f, 6.f, Style.Paper), Style.Ink, FMargin(7.f), 24.f);
	Sign->SetVisibility(ESlateVisibility::Collapsed);
	B.Add(Layers, Sign, HAlign_Center, VAlign_Top, FMargin(0.f, 580.f, 0.f, 0.f));

	UHorizontalBox* Tip = B.Row();
	TipIcon = B.Icon(TEXT("Star"), 76.f);
	TipText = B.Paragraph(FText::GetEmpty(), 38, Style.Paper, 720.f);
	B.Add(Tip, TipIcon);
	B.Add(Tip, TipText, 22.f);
	TipPlate = B.Plate(Tip, FLinearColor(Style.Ink.R, Style.Ink.G, Style.Ink.B, 0.88f), FMargin(30.f, 18.f, 34.f, 20.f), 20.f);
	TipPlate->SetVisibility(ESlateVisibility::Collapsed);
	B.Add(Layers, TipPlate, HAlign_Center, VAlign_Bottom, FMargin(0.f, 0.f, 0.f, 96.f));

	MessageText = B.Title(FText::GetEmpty(), 54, Style.Yellow, 9);
	MessageText->SetRenderOpacity(0.f);
	B.Add(Layers, MessageText, HAlign_Center, VAlign_Top, FMargin(0.f, 470.f, 0.f, 0.f));
	return Super::RebuildWidget();
}

void URunDisplay::OnRunStateChanged(ERunState State)
{
	Panel->SetVisibility(State == ERunState::Running || State == ERunState::Paused ? ESlateVisibility::SelfHitTestInvisible : ESlateVisibility::Collapsed);
	if (State == ERunState::Running && Screens->GetGameMode()->GetRun().GetDistance() <= 0.0)
	{
		BeginRun();
	}
	if (State != ERunState::Running && Screens->GetSettings()) { Screens->GetSettings()->KeepTips(); }
}

void URunDisplay::BeginRun()
{
	const bool bLevel = Screens->GetGameMode()->GetRun().GetMode() == ERunMode::Level;
	Tips.Reset();
	TipAge = 0.f;
	bHasSteered = false;
	TipPlate->SetVisibility(ESlateVisibility::Collapsed);
	QueueTip(FTip::Swipe);
	ShownHealth = ShownWater = 1.f;
	HealthBar->SetPercent(1.f);
	WaterBar->SetPercent(1.f);
	LevelBar->SetPercent(0.f);
	HealthBar->SetFillColorAndOpacity(Screens->GetStyle().Teal);
	bLowHealthShown = false;
	StarPulse = WaterPulse = HealthPulse = 0.f;
	LevelRow->SetVisibility(bLevel ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed);
	if (DustInstance)
	{
		const UWeatherDefinition* Weather = Screens->GetGameMode()->GetWeather();
		DustInstance->SetScalarParameterValue(TEXT("Light"), Weather ? Weather->DustBrightness : 1.f);
	}
	const ARoadCrashGameMode& Mode = *Screens->GetGameMode();
	const ULevelDefinition* Level = Mode.GetLevel();
	const URoadCrashSettings* Settings = Screens->GetSettings();
	BestToBeat = !Settings ? 0 : Level ? Settings->GetProgress().GetLevel(Level->Id).BestScore : Settings->GetBestEndlessScore(Mode.GetJourney().IsOn());
	CrownPulse[0] = CrownPulse[1] = 0.f;
	ShowNumbers(true);
	ShowPowerUps(true);
	ShowMissions(true);
	ShowMessage(LOCTEXT("Go", "DRILL!"), Screens->GetStyle().Yellow, 1.1f);
	ShownPlace = Mode.GetEnvironment();
	if (Level && Mode.GetCampaign())
	{
		ShowSign(FText::Format(LOCTEXT("LevelNumber", "LEVEL {0}"), Mode.GetCampaign()->NumberOf(Level->Id)), Level->Name.ToUpper());
	}
	else
	{
		ShownPlace = nullptr;
		ShowPlace();
	}
}

void URunDisplay::ShowPlace()
{
	const ARoadCrashGameMode& Mode = *Screens->GetGameMode();
	const UEnvironmentDefinition* Here = Mode.GetEnvironment();
	if (Here == ShownPlace || !Mode.GetCampaign()) { return; }
	ShownPlace = Here;
	for (const FCampaignEnvironment& Environment : Mode.GetCampaign()->Environments)
	{
		if (Here && Environment.Environment.Get() == Here)
		{
			ShowSign(Mode.GetJourney().IsOn() ? LOCTEXT("Welcome", "WELCOME TO") : LOCTEXT("EndlessSign", "ENDLESS"), Environment.Name.ToUpper());
		}
	}
}

void URunDisplay::ShowSign(const FText& Small, const FText& Large)
{
	SignSmall->SetText(Small);
	SignLarge->SetText(Large);
	SignAge = 0.f;
	Sign->SetRenderOpacity(0.f);
	Sign->SetVisibility(ESlateVisibility::HitTestInvisible);
}

void URunDisplay::OnRunEvent(const FRunEvent& Event)
{
	const UScreenStyle& Style = Screens->GetStyle();
	const FLinearColor LightBlue(0.25f, 0.72f, 1.f);
	const FLinearColor Alarm(1.f, 0.22f, 0.12f);
	bHasSteered |= Event.Type == ERunEvent::LaneChanged;
	if (Event.Type != ERunEvent::StarCollected || Screens->GetGameMode()->GetLevel()) { QueueTip(FTip::For(Event)); }
	switch (Event.Type)
	{
	case ERunEvent::StarCollected:
		StarPulse = 1.f;
		break;
	case ERunEvent::WaterCollected:
		WaterPulse = 1.f;
		ShowMessage(LOCTEXT("Refill", "+ WATER"), LightBlue, 0.8f);
		break;
	case ERunEvent::ObstacleHit:
		HealthPulse = 1.f;
		ShowMissions(false);
		break;
	case ERunEvent::PowerUpCollected:
		PopChip(Event.Item);
		ShowMessage(Event.Item == ETrackItem::WaterJet ? LOCTEXT("Jet", "WATER JET!") : Event.Item == ETrackItem::Bumper ? LOCTEXT("Bumper", "BUMPER!") : LOCTEXT("Magnet", "STAR MAGNET!"), Style.Yellow, 1.1f);
		break;
	case ERunEvent::ToolboxCollected:
		ShowMessage(LOCTEXT("Toolbox", "TOOLBOX READY!"), Style.Yellow, 1.4f);
		PopChip(ETrackItem::Toolbox);
		break;
	case ERunEvent::PowerUpEnded:
		// The two that protect are missed at once. The others show their end by themselves.
		if (Event.Item == ETrackItem::Bumper) { ShowMessage(LOCTEXT("BumperGone", "BUMPER GONE"), Style.Paper, 0.9f); }
		if (Event.Item == ETrackItem::Toolbox) { ShowMessage(LOCTEXT("ToolboxGone", "TOOLBOX GONE"), Style.Paper, 0.9f); }
		break;
	case ERunEvent::BumperUsed:
		ShowMessage(LOCTEXT("Saved", "SAVED!"), Style.Yellow, 0.9f);
		break;
	case ERunEvent::Repaired:
		HealthPulse = 1.f;
		ShowMessage(LOCTEXT("Repaired", "REPAIRED!"), Style.Yellow, 1.6f);
		break;
	case ERunEvent::LowHealth:
		ShowMessage(LOCTEXT("LowHealth", "BADLY DAMAGED!"), Alarm, 1.6f);
		break;
	case ERunEvent::LowWater:
		ShowMessage(LOCTEXT("LowWater", "LOW WATER!"), LightBlue, 1.6f);
		break;
	case ERunEvent::WaterEmpty:
		ShowMessage(LOCTEXT("NoWater", "OUT OF WATER!"), Alarm, 1.8f);
		break;
	default:
		break;
	}
}

void URunDisplay::ShowMessage(const FText& Text, const FLinearColor& Color, float Seconds)
{
	MessageText->SetText(Text);
	MessageText->SetColorAndOpacity(FSlateColor(Color));
	MessageLeft = Seconds;
	MessageAge = 0.f;
}

void URunDisplay::QueueTip(FName Id)
{
	const URoadCrashSettings* Settings = Screens->GetSettings();
	if (Id.IsNone() || !Settings || !Settings->WantsTip(Id) || Tips.Contains(Id)) { return; }
	if (Id == FTip::Hit && !Tips.IsEmpty())
	{
		// Damage cannot wait until a player who never steers has read how to steer.
		if (TipAge > 0.f) { TipAge = FMath::Max(TipAge, 100.f); }
		Tips.Insert(Id, TipAge > 0.f ? 1 : 0);
		return;
	}
	Tips.Add(Id);
}

void URunDisplay::ShowTip(float DeltaSeconds)
{
	const URoadCrashSettings* Wanted = Screens->GetSettings();
	if (!Tips.IsEmpty() && Wanted && !Wanted->GetTips())
	{
		// Switched off in the middle of a run
		Tips.Reset();
		TipAge = 0.f;
		TipPlate->SetVisibility(ESlateVisibility::Collapsed);
	}
	const FTip* Tip = Tips.IsEmpty() ? nullptr : FTip::Find(Tips[0]);
	if (!Tip) { return; }
	if (TipAge <= 0.f)
	{
		if (SignAge < SignTime) { return; }   // the name of the level first
		TipText->SetText(Tip->Text);
		const TObjectPtr<UTexture2D>* Picture = Screens->GetStyle().Icons.Find(Tip->Icon);
		TipIcon->SetBrushFromTexture(Picture ? Picture->Get() : nullptr);
		TipIcon->SetDesiredSizeOverride(FVector2D(76.0));
		TipPlate->SetVisibility(ESlateVisibility::HitTestInvisible);
		if (URoadCrashSettings* Settings = Screens->GetSettings()) { Settings->TipShown(Tip->Id); }
	}
	TipAge += DeltaSeconds;
	const bool bWaits = Tip->Id == FTip::Swipe && !bHasSteered;
	const float End = bWaits ? TipLongest : TipTime;
	// Leaves softly, also when the player has steered long after it could have gone.
	if (TipAge > End && TipAge < 100.f) { TipAge = 100.f; }
	const float Out = TipAge < 100.f ? 1.f : FMath::Clamp(1.f - (TipAge - 100.f) / 0.25f, 0.f, 1.f);
	const float In = FMath::Clamp(TipAge / 0.2f, 0.f, 1.f);
	TipPlate->SetRenderOpacity(FMath::Min(In, Out));
	TipPlate->SetRenderTranslation(FVector2D(0.0, 40.0 * FMath::Square(1.f - In)));
	if (Out <= 0.f)
	{
		TipPlate->SetVisibility(ESlateVisibility::Collapsed);
		Tips.RemoveAt(0);
		TipAge = 0.f;
	}
}

void URunDisplay::ShowNumbers(bool bForce)
{
	const FRunSimulation& Run = Screens->GetGameMode()->GetRun();
	if (bForce || Run.GetScore() != ShownScore)
	{
		ShownScore = Run.GetScore();
		ScoreText->SetText(FText::AsNumber(ShownScore));
		if (!bForce && BestToBeat > 0 && ShownScore > BestToBeat)
		{
			BestToBeat = 0;
			ShowMessage(LOCTEXT("NewBest", "NEW BEST!"), Screens->GetStyle().Yellow, 1.5f);
			const URoadCrashSettings* Settings = Screens->GetSettings();
			if (Settings && Settings->GetVolume() > 0.f && Screens->GetStyle().NewBestSound)
			{
				UGameplayStatics::PlaySound2D(this, Screens->GetStyle().NewBestSound, 0.6f * Settings->GetVolume());
			}
		}
	}
	if (bForce || Run.GetStars() != ShownStars)
	{
		ShownStars = Run.GetStars();
		const UCampaign* Campaign = Screens->GetGameMode()->GetCampaign();
		const int32 Needed = Campaign && Screens->GetGameMode()->GetLevel() ? Campaign->StarsNeeded(Run.GetSummary().StarsInLevel) : 0;
		// Until the goal is reached the player sees how many it takes.
		if (!bForce && Needed > 0 && ShownStars == Needed) { ShowMessage(LOCTEXT("StarGoal", "STAR GOAL!"), Screens->GetStyle().Yellow, 1.4f); }
		StarText->SetText(ShownStars < Needed ? FText::Format(LOCTEXT("StarsOf", "{0}/{1}"), ShownStars, Needed) : FText::AsNumber(ShownStars));
	}
	const bool bLevel = Run.GetMode() == ERunMode::Level;
	const int32 Metres = bLevel ? FMath::Max(0, FMath::CeilToInt32(Screens->GetGameMode()->GetBalance().LevelLengthMetres) - Run.GetMetres()) : Run.GetMetres();
	if (bForce || Metres / 5 != ShownMetres / 5)
	{
		ShownMetres = Metres;
		DistanceText->SetText(FText::Format(bLevel ? LOCTEXT("ToGo", "{0} M TO GO") : LOCTEXT("Distance", "{0} M"), Metres / 5 * 5));
	}
}

void URunDisplay::ShowPowerUps(bool bForce)
{
	const FRunSimulation& Run = Screens->GetGameMode()->GetRun();
	const URunBalance& Balance = Screens->GetGameMode()->GetBalance();
	for (int32 Index = 0; Index < NumChips; ++Index)
	{
		FChip& Chip = Chips[Index];
		const double Time = Run.GetPowerUp(PowerUps[Index]);
		const float Left = static_cast<float>(Time) / Balance.PowerUpTime(PowerUps[Index]);
		if (bForce || Chip.bShown != (Left > 0.f))
		{
			Chip.bShown = Left > 0.f;
			Chip.Widget->SetVisibility(Chip.bShown ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed);
		}
		if (Chip.bShown && FMath::Abs(Chip.Bar->GetPercent() - Left) > 0.015f)
		{
			Chip.Bar->SetPercent(Left);
		}
		if (const int32 Seconds = FMath::CeilToInt32(Time); Chip.bShown && Seconds != Chip.ShownSeconds)
		{
			Chip.ShownSeconds = Seconds;
			Chip.Seconds->SetText(FText::AsNumber(Seconds));
		}
	}
}

void URunDisplay::PopChip(ETrackItem Item)
{
	for (int32 Index = 0; Index < NumChips; ++Index)
	{
		if (PowerUps[Index] == Item) { Chips[Index].Pulse = 1.f; }
	}
}

void URunDisplay::ShowMissions(bool bForce)
{
	const ULevelDefinition* Level = Screens->GetGameMode()->GetLevel();
	const FRunSummary Summary = Screens->GetGameMode()->GetSummary();
	for (int32 Index = 0; Index < MissionMarks.Num(); ++Index)
	{
		// A bright crown can still be earned, a dark one has been missed.
		const int32 State = Level && Level->Missions.IsValidIndex(Index) ? static_cast<int32>(Level->Missions[Index].Judge(Summary)) : -1;
		if (bForce || State != ShownMissions[Index])
		{
			if (!bForce && State >= 0)
			{
				CrownPulse[Index] = 1.f;
				if (State == static_cast<int32>(EMissionState::Done)) { ShowMessage(LOCTEXT("MissionDone", "MISSION DONE!"), Screens->GetStyle().Yellow, 1.4f); }
			}
			ShownMissions[Index] = State;
			MissionMarks[Index]->SetVisibility(State < 0 ? ESlateVisibility::Collapsed : ESlateVisibility::HitTestInvisible);
			MissionMarks[Index]->SetColorAndOpacity(State == static_cast<int32>(EMissionState::Missed) ? FLinearColor(0.12f, 0.13f, 0.17f, 0.8f) : FLinearColor::White);
		}
	}
}

void URunDisplay::NativeTick(const FGeometry& Geometry, float DeltaSeconds)
{
	Super::NativeTick(Geometry, DeltaSeconds);
	const ARoadCrashGameMode* GameMode = Screens.IsValid() ? Screens->GetGameMode() : nullptr;
	if (!GameMode)
	{
		return;
	}
	const FRunSimulation& Run = GameMode->GetRun();
	const float Dust = Run.GetDust();
	if (DustInstance && !FMath::IsNearlyEqual(Dust, ShownDust, 0.004f))
	{
		ShownDust = Dust;
		DustInstance->SetScalarParameterValue(TEXT("Dust"), Dust);
		const UEnvironmentDefinition* Environment = Screens->GetGameMode()->GetEnvironment();
		const UWeatherDefinition* Weather = Screens->GetGameMode()->GetWeather();   // both can change on a journey
		if (Environment) { DustInstance->SetVectorParameterValue(TEXT("DustColor"), Environment->DustColor); }
		if (Weather) { DustInstance->SetScalarParameterValue(TEXT("Light"), Weather->DustBrightness); }
		DustImage->SetVisibility(Dust > 0.01f ? ESlateVisibility::HitTestInvisible : ESlateVisibility::Collapsed);
	}
	if (Run.GetState() != ERunState::Running)
	{
		return;
	}
	Clock += DeltaSeconds;
	ShowNumbers(false);
	ShowPowerUps(false);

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
	if (Run.GetMode() == ERunMode::Level && FMath::Abs(LevelBar->GetPercent() - Run.GetLevelProgress()) > 0.004f)
	{
		LevelBar->SetPercent(Run.GetLevelProgress());
		ShowMissions(false);
	}
	const URunBalance& Balance = GameMode->GetBalance();
	const bool bLowHealth = Run.GetHealthFraction() <= Balance.LowHealthFraction;
	const bool bLowWater = Run.GetWaterFraction() <= Balance.LowWaterFraction;
	if (bLowHealth != bLowHealthShown)
	{
		bLowHealthShown = bLowHealth;
		HealthBar->SetFillColorAndOpacity(bLowHealth ? Screens->GetStyle().Red : Screens->GetStyle().Teal);
	}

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
	for (int32 Index = 0; Index < MissionMarks.Num(); ++Index)
	{
		if (CrownPulse[Index] > 0.f) { Pulse(CrownPulse[Index], false, MissionMarks[Index]); }
	}
	for (int32 Index = 0; Index < NumChips; ++Index)
	{
		if (Chips[Index].Pulse > 0.f) { Pulse(Chips[Index].Pulse, false, Chips[Index].Widget); }
		// About to end: it blinks, as the machine's own sign of it does.
		const bool bEnding = Chips[Index].bShown && Run.GetPowerUp(PowerUps[Index]) < EndingTime;
		const float Opacity = bEnding && FMath::Fmod(Clock, 0.24f) < 0.1f ? 0.35f : 1.f;
		if (Chips[Index].Widget->GetRenderOpacity() != Opacity) { Chips[Index].Widget->SetRenderOpacity(Opacity); }
	}

	if (MessageLeft > 0.f)
	{
		MessageLeft = FMath::Max(0.f, MessageLeft - DeltaSeconds);
		MessageAge += DeltaSeconds;
		// It lands with a little weight and fades.
		const float Fall = FMath::Clamp(MessageAge / 0.13f, 0.f, 1.f);
		MessageText->SetRenderScale(FVector2D(1.f + 0.55f * FMath::Square(1.f - Fall)));
		MessageText->SetRenderOpacity(FMath::Min(Fall, MessageLeft * 4.f));
	}
	ShowPlace();
	ShowTip(DeltaSeconds);
	if (SignAge < SignTime)
	{
		SignAge += DeltaSeconds;
		const float In = FMath::Clamp(SignAge / 0.22f, 0.f, 1.f);
		const float Out = FMath::Clamp((SignTime - SignAge) / 0.25f, 0.f, 1.f);
		Sign->SetRenderTranslation(FVector2D(0.0, -90.0 * FMath::Square(1.f - In) - 60.0 * FMath::Square(1.f - Out)));
		Sign->SetRenderOpacity(FMath::Min(In, Out));
		if (SignAge >= SignTime) { Sign->SetVisibility(ESlateVisibility::Collapsed); }
	}
}

#undef LOCTEXT_NAMESPACE
