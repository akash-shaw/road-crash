#include "UI/GameScreens.h"

#include "Blueprint/WidgetTree.h"
#include "Brushes/SlateRoundedBoxBrush.h"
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
#include "Player/DrillMachine.h"
#include "Player/MachineDefinition.h"
#include "Run/RunBalance.h"
#include "UI/RunScreens.h"
#include "UI/ScreenStyle.h"

#define LOCTEXT_NAMESPACE "GameScreens"

UWidget* UGarageScreen::Build(const FScreenBuilder& B)
{
	USafeZone* Safe = B.Tree.ConstructWidget<USafeZone>();
	Safe->SetVisibility(ESlateVisibility::SelfHitTestInvisible);
	UOverlay* Layers = B.Layers();
	Safe->AddChild(Layers);
	B.Add(Layers, BuildHeader(B, LOCTEXT("Garage", "GARAGE"), true), HAlign_Fill, VAlign_Top, FMargin(UScreenStyle::Edge, 36.f, UScreenStyle::Edge, 0.f));

	UVerticalBox* Rows = B.Column();
	// Beside the machine: one step to the left or right. Above them the stamp of a new unlock, below them one dot for each machine.
	UHorizontalBox* Steps = B.Row();
	B.Add(Steps, B.Sized(B.Button(TEXT("Left"), FText::GetEmpty(), 46, B.Style.Slate, [this] { Browse(-1); }), 136.f, 170.f));
	UOverlay* Middle = B.Layers();
	UnlockedText = B.Title(LOCTEXT("Unlocked", "UNLOCKED!"), 74, B.Style.Yellow, 11);
	UnlockedText->SetRenderTransformAngle(-6.f);
	UnlockedText->SetVisibility(ESlateVisibility::Collapsed);
	B.Add(Middle, UnlockedText, HAlign_Center, VAlign_Center);
	B.Add(Steps, Middle, 0.f, true, VAlign_Fill);
	B.Add(Steps, B.Sized(B.Button(TEXT("Right"), FText::GetEmpty(), 46, B.Style.Slate, [this] { Browse(1); }), 136.f, 170.f));
	B.Add(Rows, Steps, 0.f);

	UHorizontalBox* Closed = B.Row();
	LockText = B.Title(FText::GetEmpty(), 32, B.Style.Paper);
	B.Add(Closed, B.Icon(TEXT("Lock"), 62.f));
	B.Add(Closed, LockText, 12.f);
	LockPlate = B.Plate(Closed, B.Style.Ink, FMargin(22.f, 8.f, 28.f, 8.f), 18.f);
	B.Add(Rows, B.Sized(LockPlate, 0.f, 84.f), 60.f, HAlign_Center);

	UHorizontalBox* Places = B.Row();
	for (int32 Place = 0; Place < Game().GetMachines().Num(); ++Place)
	{
		UImage* Dot = B.Tree.ConstructWidget<UImage>();
		Dot->SetBrush(FSlateRoundedBoxBrush(FLinearColor::White, FVector4(13.0, 13.0, 13.0, 13.0), B.Style.Ink, 4.f, FVector2f(26.f, 26.f)));
		Dot->SetVisibility(ESlateVisibility::HitTestInvisible);
		Dots.Add(Dot);
		B.Add(Places, B.Sized(Dot, 26.f, 26.f), Place == 0 ? 0.f : 14.f);
	}
	B.Add(Rows, Places, 16.f, HAlign_Center);

	UVerticalBox* Lower = B.Column();
	B.Add(Lower, B.StripeBand(30.f));
	B.Add(Lower, B.Plate(BuildCard(B), B.Style.Asphalt, FMargin(44.f, 24.f, 44.f, 62.f), 0.f));
	B.Add(Rows, Lower, 18.f);
	B.Add(Layers, Rows, HAlign_Fill, VAlign_Bottom);
	return Safe;
}

UWidget* UGarageScreen::BuildCard(const FScreenBuilder& B)
{
	UVerticalBox* Card = B.Column();
	NameText = B.Title(FText::GetEmpty(), 58, B.Style.Yellow);
	MottoText = B.Paragraph(FText::GetEmpty(), 34, B.Style.Paper, 980.f);
	B.Add(Card, NameText);
	B.Add(Card, MottoText, -6.f);
	auto AddStat = [this, &B, Card](FName Icon, const FText& Name, const FLinearColor& Color, float Above)
	{
		UHorizontalBox* Row = B.Row();
		B.Add(Row, B.Icon(Icon, 56.f));
		B.Add(Row, B.Sized(B.Text(Name, 34, B.Style.Paper), 190.f, 0.f), 14.f);
		Bars.Add(B.Bar(Color));
		B.Add(Row, B.Sized(Bars.Last(), 0.f, 34.f), 0.f, true);
		Values.Add(B.Title(FText::GetEmpty(), 27, B.Style.Paper));
		Values.Last()->SetJustification(ETextJustify::Right);
		B.Add(Row, B.Sized(Values.Last(), 168.f, 0.f), 12.f);
		B.Add(Card, Row, Above);
	};
	AddStat(TEXT("Health"), LOCTEXT("Health", "Health"), B.Style.Teal, 14.f);
	AddStat(TEXT("Agility"), LOCTEXT("Agility", "Agility"), B.Style.Orange, 4.f);
	AddStat(TEXT("Water"), LOCTEXT("Water", "Water"), B.Style.Blue, 4.f);

	UHorizontalBox* Paints = B.Row();
	for (int32 Number = 0; Number < 3; ++Number) { B.Add(Paints, BuildSkin(B, Number), Number == 0 ? 0.f : 18.f, true); }
	B.Add(Card, Paints, 20.f);

	UHorizontalBox* Label = B.Row();
	ActIcon = B.Icon(TEXT("Crown"), 74.f);
	ActText = B.Title(FText::GetEmpty(), 44, B.Style.Ink);
	B.Add(Label, ActText);
	B.Add(Label, ActIcon, 14.f);
	ActButton = B.Button(Label, B.Style.Yellow, [this] { Act(); });
	B.Add(Card, B.Sized(ActButton, 0.f, 156.f), 20.f);
	return Card;
}

UWidget* UGarageScreen::BuildSkin(const FScreenBuilder& B, int32 Number)
{
	FSkinPlate& Plate = Skins.AddDefaulted_GetRef();
	UHorizontalBox* Row = B.Row();
	// A tin of paint: the main colour with a band of the second one
	Plate.SecondPaint = B.Plate(nullptr, FLinearColor::White, FMargin(0.f), 0.f);
	Plate.Paint = B.Plate(B.Sized(Plate.SecondPaint, 0.f, 26.f), FLinearColor::White, FMargin(5.f, 0.f, 5.f, 14.f), 14.f);
	Plate.Paint->SetVerticalAlignment(VAlign_Bottom);
	B.Add(Row, B.Sized(Plate.Paint, 78.f, 92.f));
	UVerticalBox* Lines = B.Column();
	Plate.Name = B.Paragraph(FText::GetEmpty(), 31, B.Style.Paper, 178.f);
	B.Add(Lines, Plate.Name);
	UHorizontalBox* Under = B.Row();
	Plate.Crown = B.Icon(TEXT("Crown"), 38.f);
	Plate.State = B.Text(FText::GetEmpty(), 28, B.Style.Faded);
	B.Add(Under, Plate.Crown);
	B.Add(Under, Plate.State, 4.f);
	B.Add(Lines, Under, -4.f);
	B.Add(Row, Lines, 16.f, true);
	Plate.Button = B.Button(B.Sized(Row, 278.f, 0.f), B.Style.Slate, [this, Number] { PickSkin(Number); }, 14.f);
	return B.Sized(Plate.Button, 0.f, 142.f);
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
	Game().SetShowcase(true);
}

void UGarageScreen::OnHidden()
{
	// Back to what the player drives, whatever was looked at last.
	Game().SetShowcase(false);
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
	SinceUnlock = 100.f;
	Refresh();
	if (ADrillMachine* Shown = Screens->GetMachine()) { Shown->Land(); }
}

void UGarageScreen::PickSkin(int32 Number)
{
	Skin = Number;
	SinceUnlock = 100.f;
	Refresh();
}

void UGarageScreen::Act()
{
	const UMachineDefinition* Definition = Machine();
	if (!Definition) { return; }
	const bool bBought = Settings().Buy(*Definition, Skin);
	if (bBought) { Play(Style().UnlockSound); }
	if (Settings().Choose(*Definition, Skin))
	{
		const int32 WantedMachine = Index;
		const int32 WantedSkin = Skin;
		Game().ChooseMachine(WantedMachine, WantedSkin);   // goes back to the menu state, which closes this screen
		Screens->Open(EScreen::Garage, true);
		if (bBought)
		{
			SinceUnlock = 0.f;
			if (ADrillMachine* Shown = Screens->GetMachine()) { Shown->Celebrate(); }
		}
	}
}

void UGarageScreen::NativeTick(const FGeometry& Geometry, float DeltaSeconds)
{
	Super::NativeTick(Geometry, DeltaSeconds);
	constexpr float Shown = 2.2f;
	const bool bWasShown = UnlockedText->GetVisibility() != ESlateVisibility::Collapsed;
	SinceUnlock += FMath::Min(DeltaSeconds, 0.05f);
	if (SinceUnlock < Shown)
	{
		UnlockedText->SetVisibility(ESlateVisibility::HitTestInvisible);
		UnlockedText->SetRenderScale(FVector2D(Landing(SinceUnlock, 2.4f)));
		UnlockedText->SetRenderOpacity(FMath::Min(1.f, (Shown - SinceUnlock) * 3.f));
	}
	else if (bWasShown)
	{
		UnlockedText->SetVisibility(ESlateVisibility::Collapsed);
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
	LockPlate->GetParent()->SetVisibility(bOwnsMachine ? ESlateVisibility::Hidden : ESlateVisibility::HitTestInvisible);
	LockText->SetText(FText::Format(LOCTEXT("CrownsToUnlock", "{0} CROWNS"), Definition->Price));
	for (int32 Place = 0; Place < Dots.Num(); ++Place)
	{
		const UMachineDefinition* Other = Game().GetMachines()[Place];
		Dots[Place]->SetColorAndOpacity(Place == Index ? Style().Yellow : Other && Progress.OwnsMachine(*Other) ? Style().Paper : Style().Slate);
	}
	for (int32 Number = 0; Number < Skins.Num(); ++Number)
	{
		const FSkinPlate& Plate = Skins[Number];
		const bool bThere = Definition->Skins.IsValidIndex(Number);
		Plate.Button->GetParent()->SetVisibility(FScreenBuilder::ShownIf(bThere));
		if (!bThere) { continue; }
		const FMachineSkin& Look = Definition->Skins[Number];
		const bool bOwned = Progress.OwnsSkin(*Definition, Number);
		const bool bWorn = Game().GetMachine() == Definition && Game().GetSkin() == Number;
		const bool bShown = Number == Skin;
		Plate.Button->SetColor(bShown ? Style().Teal : bOwned ? Style().Slate : Style().Locked);
		Plate.Paint->SetBrush(FSlateRoundedBoxBrush(Look.Swatch, FVector4(14.0, 14.0, 14.0, 14.0), Style().Ink, 5.f));
		Plate.SecondPaint->SetBrush(FSlateRoundedBoxBrush(Look.SecondSwatch, FVector4(0.0, 0.0, 0.0, 0.0)));
		Plate.Name->SetText(Look.Name);
		Plate.Crown->SetVisibility(FScreenBuilder::ShownIf(!bOwned));
		Plate.State->SetText(bWorn ? LOCTEXT("InUse", "In use") : bOwned ? LOCTEXT("Yours", "Yours") : FText::AsNumber(Number == 0 ? Definition->Price : Look.Price));
		Plate.State->SetColorAndOpacity(FSlateColor(bShown ? Style().Paper : Style().Faded));
	}

	const bool bOwned = Progress.OwnsSkin(*Definition, Skin);
	const bool bInUse = Game().GetMachine() == Definition && Game().GetSkin() == Skin;
	const int32 Price = Progress.PriceOf(*Definition, Skin);
	const int32 Missing = Price - Progress.GetCrowns();
	const bool bNeedsMachine = !bOwned && Skin > 0 && !bOwnsMachine;
	ActIcon->SetVisibility(FScreenBuilder::ShownIf(!bOwned && !bNeedsMachine));
	ActText->SetText(bInUse ? LOCTEXT("Chosen", "SELECTED") : bOwned ? LOCTEXT("Choose", "SELECT") : bNeedsMachine ? LOCTEXT("MachineFirst", "UNLOCK MACHINE FIRST")
		: Missing > 0 ? FText::Format(LOCTEXT("Missing", "{0} MORE NEEDED"), Missing) : FText::Format(LOCTEXT("Unlock", "UNLOCK FOR {0}"), Price));
	const bool bUsable = !bInUse && (bOwned || Progress.CanBuy(*Definition, Skin));
	ActText->SetColorAndOpacity(FSlateColor(bUsable && !bOwned ? Style().Ink : Style().Paper));
	ActButton->SetColor(bOwned ? Style().Teal : Style().Yellow);
	ActButton->SetAvailable(bUsable);
}

#undef LOCTEXT_NAMESPACE
