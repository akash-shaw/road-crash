#include "UI/ScreenStyle.h"

#include "Blueprint/WidgetTree.h"
#include "Brushes/SlateRoundedBoxBrush.h"
#include "Components/Border.h"
#include "Components/BorderSlot.h"
#include "Components/ButtonSlot.h"
#include "Components/HorizontalBox.h"
#include "Components/HorizontalBoxSlot.h"
#include "Components/Image.h"
#include "Components/Overlay.h"
#include "Components/OverlaySlot.h"
#include "Components/ProgressBar.h"
#include "Components/SizeBox.h"
#include "Components/TextBlock.h"
#include "Components/VerticalBox.h"
#include "Components/VerticalBoxSlot.h"
#include "Engine/Font.h"
#include "Engine/GameInstance.h"
#include "Engine/Texture2D.h"
#include "Engine/World.h"
#include "Game/RoadCrashSettings.h"
#include "Kismet/GameplayStatics.h"

#include UE_INLINE_GENERATED_CPP_BY_NAME(ScreenStyle)

namespace
{
	/** Height of the visible lower edge of a button. */
	constexpr float Lip = 12.f;

	FLinearColor Darker(const FLinearColor& Color, float Factor)
	{
		return FLinearColor(Color.R * Factor, Color.G * Factor, Color.B * Factor, Color.A);
	}
}

// Button

void UGameButton::SetUp(const UScreenStyle& InStyle, UBorder* InFace, TFunction<void()> InAction)
{
	LookStyle = &InStyle;
	Face = InFace;
	Action = MoveTemp(InAction);
	SetClickMethod(EButtonClickMethod::DownAndUp);
	SetTouchMethod(EButtonTouchMethod::DownAndUp);
	OnClicked.AddDynamic(this, &UGameButton::OnButtonClicked);
	OnPressed.AddDynamic(this, &UGameButton::OnButtonPressed);
	OnReleased.AddDynamic(this, &UGameButton::OnButtonReleased);
}

void UGameButton::SetColor(const FLinearColor& Color)
{
	FaceColor = Color;
	const FLinearColor Shown = bUsable ? Color : LookStyle->Slate * FLinearColor(0.6f, 0.6f, 0.6f, 1.f);
	FButtonStyle Look;
	const FSlateBrush Edge = FScreenBuilder::Round(Darker(Shown, 0.42f), LookStyle->Corner, LookStyle->Ink, 5.f);
	Look.SetNormal(Edge);
	Look.SetHovered(Edge);
	Look.SetPressed(Edge);
	Look.SetDisabled(Edge);
	Look.SetNormalPadding(FMargin(0.f));
	Look.SetPressedPadding(FMargin(0.f));
	SetStyle(Look);
	Face->SetBrush(FScreenBuilder::Round(Shown, LookStyle->Corner - 4.f));
}

void UGameButton::SetAvailable(bool bAvailable)
{
	bUsable = bAvailable;
	SetColor(FaceColor);
	Sink(false);
}

void UGameButton::Sink(bool bDown)
{
	if (UButtonSlot* Inside = Cast<UButtonSlot>(Face->Slot))
	{
		const bool bLow = bDown || !bUsable;
		Inside->SetPadding(FMargin(5.f, bLow ? 5.f + 0.6f * Lip : 5.f, 5.f, bLow ? 5.f + 0.4f * Lip : 5.f + Lip));
	}
}

void UGameButton::OnButtonPressed() { Sink(true); }
void UGameButton::OnButtonReleased() { Sink(false); }

void UGameButton::OnButtonClicked()
{
	if (!bUsable || !Action)
	{
		return;
	}
	const UWorld* World = GetWorld();
	const UGameInstance* Game = World ? World->GetGameInstance() : nullptr;
	const URoadCrashSettings* Settings = Game ? Game->GetSubsystem<URoadCrashSettings>() : nullptr;
	USoundBase* Sound = OwnSound ? OwnSound.Get() : LookStyle->ClickSound.Get();
	if (Sound && Settings && Settings->GetVolume() > 0.f)
	{
		UGameplayStatics::PlaySound2D(this, Sound, 0.6f * Settings->GetVolume());
	}
	// A copy, because the action may rebuild the screen that owns this button.
	const TFunction<void()> Run = Action;
	Run();
}

// Builder

UTextBlock* FScreenBuilder::Text(const FText& Content, int32 Size, const FLinearColor& Color, EFont Font, int32 Outline) const
{
	UTextBlock* Block = Tree.ConstructWidget<UTextBlock>();
	FSlateFontInfo Look(Font == EFont::Title ? Style.TitleFont : Style.TextFont, Size);
	Look.OutlineSettings.OutlineSize = Outline;
	Look.OutlineSettings.OutlineColor = Style.Ink;
	Block->SetFont(Look);
	Block->SetColorAndOpacity(FSlateColor(Color));
	Block->SetText(Content);
	Block->SetVisibility(ESlateVisibility::HitTestInvisible);
	return Block;
}

UTextBlock* FScreenBuilder::Paragraph(const FText& Content, int32 Size, const FLinearColor& Color, float Width) const
{
	UTextBlock* Block = Text(Content, Size, Color);
	Block->SetWrapTextAt(Width);
	return Block;
}

UImage* FScreenBuilder::Picture(UTexture2D* Texture, FVector2D Size) const
{
	UImage* Image = Tree.ConstructWidget<UImage>();
	FSlateBrush Brush;
	Brush.SetResourceObject(Texture);
	Brush.SetImageSize(FVector2f(Size));
	Image->SetBrush(Brush);
	Image->SetVisibility(ESlateVisibility::HitTestInvisible);
	return Image;
}

UImage* FScreenBuilder::Icon(FName Name, float Size, const FLinearColor& Tint) const
{
	UImage* Image = Picture(Style.Icons.FindRef(Name), FVector2D(Size));
	Image->SetColorAndOpacity(Tint);
	return Image;
}

FSlateBrush FScreenBuilder::Round(const FLinearColor& Color, float Corner, const FLinearColor& LineColor, float Line, FVector2D Size)
{
	FSlateBrush Brush = FSlateRoundedBoxBrush(Color, FVector4(Corner, Corner, Corner, Corner), LineColor, Line, FVector2f(Size));
	Brush.OutlineSettings.bUseBrushTransparency = true;
	return Brush;
}

UImage* FScreenBuilder::Photo(UTexture2D* Texture, FVector2D Size, float Corner) const
{
	UImage* Image = Tree.ConstructWidget<UImage>();
	FSlateBrush Brush = Round(FLinearColor::White, Corner, Style.Ink, 6.f, Size);
	Brush.SetResourceObject(Texture);
	Image->SetBrush(Brush);
	Image->SetVisibility(ESlateVisibility::HitTestInvisible);
	return Image;
}

UImage* FScreenBuilder::Tiled(UTexture2D* Texture, FVector2D Tile, bool bBoth) const
{
	UImage* Image = Picture(Texture, Tile);
	FSlateBrush Brush = Image->GetBrush();
	Brush.Tiling = bBoth ? ESlateBrushTileType::Both : ESlateBrushTileType::Horizontal;
	Image->SetBrush(Brush);
	return Image;
}

UWidget* FScreenBuilder::Backdrop() const
{
	UOverlay* Both = Layers();
	Add(Both, Plate(nullptr, Style.Asphalt, FMargin(0.f), 0.f));
	if (Style.Backdrop) { Add(Both, Tiled(Style.Backdrop, FVector2D(512.0), true)); }
	return Both;
}

UProgressBar* FScreenBuilder::Bar(const FLinearColor& Color) const
{
	UProgressBar* Result = Tree.ConstructWidget<UProgressBar>();
	FProgressBarStyle Look;
	Look.SetBackgroundImage(Round(FLinearColor(Style.Ink.R, Style.Ink.G, Style.Ink.B, 0.8f), 12.f, Style.Ink, 5.f));
	Look.SetFillImage(Round(FLinearColor::White, 12.f, Style.Ink, 5.f));
	Result->SetWidgetStyle(Look);
	Result->SetFillColorAndOpacity(Color);
	Result->SetPercent(1.f);
	Result->SetVisibility(ESlateVisibility::HitTestInvisible);
	return Result;
}

USizeBox* FScreenBuilder::Sized(UWidget* Child, float Width, float Height) const
{
	USizeBox* Box = Tree.ConstructWidget<USizeBox>();
	if (Width > 0.f) { Box->SetWidthOverride(Width); }
	if (Height > 0.f) { Box->SetHeightOverride(Height); }
	if (Child) { Box->AddChild(Child); }
	return Box;
}

UBorder* FScreenBuilder::Plate(UWidget* Child, const FLinearColor& Color, const FMargin& Padding, float Corner, float Line, const FLinearColor& LineColor) const
{
	UBorder* Border = Tree.ConstructWidget<UBorder>();
	Border->SetBrush(Round(Color, Corner, LineColor, Line));
	Border->SetPadding(Padding);
	if (Child) { Border->AddChild(Child); }
	return Border;
}

UGameButton* FScreenBuilder::Button(UWidget* Content, const FLinearColor& Color, TFunction<void()> Action, float Frame) const
{
	UGameButton* Result = Tree.ConstructWidget<UGameButton>();
	UBorder* Face = Tree.ConstructWidget<UBorder>();
	Face->SetPadding(Frame >= 0.f ? FMargin(Frame) : FMargin(20.f, 4.f));
	Face->SetHorizontalAlignment(Frame >= 0.f ? HAlign_Fill : HAlign_Center);
	Face->SetVerticalAlignment(Frame >= 0.f ? VAlign_Fill : VAlign_Center);
	Face->SetVisibility(ESlateVisibility::HitTestInvisible);
	Face->AddChild(Content);
	UButtonSlot* Inside = Cast<UButtonSlot>(Result->AddChild(Face));
	Inside->SetHorizontalAlignment(HAlign_Fill);
	Inside->SetVerticalAlignment(VAlign_Fill);
	Result->SetUp(Style, Face, MoveTemp(Action));
	Result->SetColor(Color);
	Result->SetAvailable(true);
	return Result;
}

UGameButton* FScreenBuilder::Button(FName IconName, const FText& Label, int32 Size, const FLinearColor& Color, TFunction<void()> Action, UTextBlock** OutText) const
{
	UHorizontalBox* Content = Row();
	if (!IconName.IsNone())
	{
		Add(Content, Icon(IconName, Size * 1.7f));
	}
	UTextBlock* Block = nullptr;
	if (!Label.IsEmpty() || OutText)
	{
		// Dark text on light plates and light text on dark ones, so that both are easy to read outdoors.
		const bool bLight = Color.GetLuminance() > 0.42f;
		Block = Title(Label, Size, bLight ? Style.Ink : Style.Paper);
		Add(Content, Block, IconName.IsNone() ? 0.f : 16.f);
	}
	if (OutText)
	{
		*OutText = Block;
	}
	return Button(Content, Color, MoveTemp(Action));
}

UWidget* FScreenBuilder::StripeBand(float Height) const
{
	return Sized(Tiled(Style.Stripes, FVector2D(Height * 2.f, Height), false), 0.f, Height);
}

UVerticalBox* FScreenBuilder::Column() const
{
	UVerticalBox* Box = Tree.ConstructWidget<UVerticalBox>();
	Box->SetVisibility(ESlateVisibility::SelfHitTestInvisible);
	return Box;
}

UHorizontalBox* FScreenBuilder::Row() const
{
	UHorizontalBox* Box = Tree.ConstructWidget<UHorizontalBox>();
	Box->SetVisibility(ESlateVisibility::SelfHitTestInvisible);
	return Box;
}

UOverlay* FScreenBuilder::Layers() const
{
	UOverlay* Box = Tree.ConstructWidget<UOverlay>();
	Box->SetVisibility(ESlateVisibility::SelfHitTestInvisible);
	return Box;
}

void FScreenBuilder::Add(UVerticalBox* Box, UWidget* Child, float Above, EHorizontalAlignment Align, bool bFill)
{
	UVerticalBoxSlot* Place = Box->AddChildToVerticalBox(Child);
	Place->SetPadding(FMargin(0.f, Above, 0.f, 0.f));
	Place->SetHorizontalAlignment(Align);
	if (bFill) { Place->SetSize(FSlateChildSize(ESlateSizeRule::Fill)); }
}

void FScreenBuilder::Add(UHorizontalBox* Box, UWidget* Child, float Before, bool bFill, EVerticalAlignment Align)
{
	UHorizontalBoxSlot* Place = Box->AddChildToHorizontalBox(Child);
	Place->SetPadding(FMargin(Before, 0.f, 0.f, 0.f));
	Place->SetVerticalAlignment(Align);
	if (bFill) { Place->SetSize(FSlateChildSize(ESlateSizeRule::Fill)); }
}

void FScreenBuilder::Add(UOverlay* Box, UWidget* Child, EHorizontalAlignment Horizontal, EVerticalAlignment Vertical, const FMargin& Padding)
{
	UOverlaySlot* Place = Box->AddChildToOverlay(Child);
	Place->SetHorizontalAlignment(Horizontal);
	Place->SetVerticalAlignment(Vertical);
	Place->SetPadding(Padding);
}
