#pragma once

#include "Components/Button.h"
#include "Engine/DataAsset.h"
#include "Layout/Margin.h"
#include "ScreenStyle.generated.h"

class UBorder;
class UFont;
class UHorizontalBox;
class UImage;
class UMaterialInterface;
class UOverlay;
class UProgressBar;
class USizeBox;
class USoundBase;
class UTextBlock;
class UTexture2D;
class UVerticalBox;
class UWidget;
class UWidgetTree;

/**
 * The look shared by every screen: fonts, colours, icons and sizes. Sizes are in units of a 1080 wide screen, which
 * Unreal scales to the phone; about 130 units are the smallest comfortable touch target. See Docs/ART_DIRECTION.md.
 */
UCLASS(BlueprintType)
class ROADCRASH_API UScreenStyle : public UDataAsset
{
	GENERATED_BODY()

public:
	/** For names, titles and numbers that matter. */
	UPROPERTY(EditAnywhere, Category = "Type")
	TObjectPtr<UFont> TitleFont;

	/** For everything else. */
	UPROPERTY(EditAnywhere, Category = "Type")
	TObjectPtr<UFont> TextFont;

	UPROPERTY(EditAnywhere, Category = "Pictures")
	TMap<FName, TObjectPtr<UTexture2D>> Icons;

	UPROPERTY(EditAnywhere, Category = "Pictures")
	TObjectPtr<UTexture2D> Logo;

	/** A wide picture of each environment by its Id, and "Journey". */
	UPROPERTY(EditAnywhere, Category = "Pictures")
	TMap<FName, TObjectPtr<UTexture2D>> Postcards;

	/** Quiet asphalt that repeats, behind full screens. */
	UPROPERTY(EditAnywhere, Category = "Pictures")
	TObjectPtr<UTexture2D> Backdrop;

	/** A strip of road from the side of a map, with a dashed line. It repeats sideways. */
	UPROPERTY(EditAnywhere, Category = "Pictures")
	TObjectPtr<UTexture2D> RoadStrip;

	/** Diagonal warning stripes that repeat sideways. */
	UPROPERTY(EditAnywhere, Category = "Pictures")
	TObjectPtr<UTexture2D> Stripes;

	/** Dust on the glass, drawn over the road and under the display. Needs the scalars Dust and Light. */
	UPROPERTY(EditAnywhere, Category = "Pictures")
	TObjectPtr<UMaterialInterface> DustMaterial;

	UPROPERTY(EditAnywhere, Category = "Sound")
	TObjectPtr<USoundBase> ClickSound;

	UPROPERTY(EditAnywhere, Category = "Sound")
	TObjectPtr<USoundBase> BackSound;

	UPROPERTY(EditAnywhere, Category = "Sound")
	TObjectPtr<USoundBase> UnlockSound;

	/** A star of a result lands. */
	UPROPERTY(EditAnywhere, Category = "Sound")
	TObjectPtr<USoundBase> StampSound;

	/** A number counts up. */
	UPROPERTY(EditAnywhere, Category = "Sound")
	TObjectPtr<USoundBase> TickSound;

	UPROPERTY(EditAnywhere, Category = "Sound")
	TObjectPtr<USoundBase> CrownSound;

	UPROPERTY(EditAnywhere, Category = "Sound")
	TObjectPtr<USoundBase> NewBestSound;

	/** Outlines, and the darkest areas. */
	UPROPERTY(EditAnywhere, Category = "Colour")
	FLinearColor Ink = FLinearColor(FColor(24, 29, 42));

	/** Behind whole screens. */
	UPROPERTY(EditAnywhere, Category = "Colour")
	FLinearColor Asphalt = FLinearColor(FColor(38, 45, 63));

	/** Panels and quiet buttons. */
	UPROPERTY(EditAnywhere, Category = "Colour")
	FLinearColor Slate = FLinearColor(FColor(60, 70, 95));

	UPROPERTY(EditAnywhere, Category = "Colour")
	FLinearColor Paper = FLinearColor(FColor(255, 244, 220));

	/** Text of second importance. */
	UPROPERTY(EditAnywhere, Category = "Colour")
	FLinearColor Faded = FLinearColor(FColor(182, 190, 208));

	/** The one action that leads on. */
	UPROPERTY(EditAnywhere, Category = "Colour")
	FLinearColor Yellow = FLinearColor(FColor(255, 192, 46));

	UPROPERTY(EditAnywhere, Category = "Colour")
	FLinearColor Orange = FLinearColor(FColor(242, 113, 28));

	/** Chosen, owned, done. */
	UPROPERTY(EditAnywhere, Category = "Colour")
	FLinearColor Teal = FLinearColor(FColor(24, 170, 156));

	UPROPERTY(EditAnywhere, Category = "Colour")
	FLinearColor Blue = FLinearColor(FColor(46, 168, 255));

	UPROPERTY(EditAnywhere, Category = "Colour")
	FLinearColor Red = FLinearColor(FColor(232, 65, 60));

	/** Something that is not there yet: a star not earned, a mission not done. Icons are multiplied with it. */
	UPROPERTY(EditAnywhere, Category = "Colour")
	FLinearColor Dim = FLinearColor(0.09f, 0.11f, 0.17f, 0.9f);

	/** The plate of something locked. */
	UPROPERTY(EditAnywhere, Category = "Colour")
	FLinearColor Locked = FLinearColor(FColor(41, 48, 66));

	static constexpr float Edge = 44.f;          // from the side of the screen
	static constexpr float Gap = 24.f;           // between things that belong together
	static constexpr float ButtonHeight = 148.f;
	static constexpr float Corner = 22.f;
};

/** A button that looks like a thick painted plate and sinks when it is pressed. */
UCLASS()
class ROADCRASH_API UGameButton : public UButton
{
	GENERATED_BODY()

public:
	void SetUp(const UScreenStyle& InStyle, UBorder* InFace, TFunction<void()> InAction);
	void SetColor(const FLinearColor& Color);
	/** Off: grey, flat and without an effect. */
	void SetAvailable(bool bAvailable);
	/** Another sound than the usual click. */
	void SetSound(USoundBase* Sound) { OwnSound = Sound; }

private:
	UFUNCTION() void OnButtonClicked();
	UFUNCTION() void OnButtonPressed();
	UFUNCTION() void OnButtonReleased();
	void Sink(bool bDown);

	UPROPERTY(Transient)
	TObjectPtr<const UScreenStyle> LookStyle;

	UPROPERTY(Transient)
	TObjectPtr<UBorder> Face;

	UPROPERTY(Transient)
	TObjectPtr<USoundBase> OwnSound;

	TFunction<void()> Action;
	FLinearColor FaceColor = FLinearColor::Black;
	bool bUsable = true;
};

/** Short functions to build a layout in code with the shared style. */
struct ROADCRASH_API FScreenBuilder
{
	UWidgetTree& Tree;
	const UScreenStyle& Style;

	enum class EFont : uint8 { Text, Title };

	/** A box with round corners and an outline that fades together with it. Slate's own outline ignores the opacity of its widget. */
	static FSlateBrush Round(const FLinearColor& Color, float Corner, const FLinearColor& LineColor = FLinearColor::Transparent, float Line = 0.f, FVector2D Size = FVector2D::ZeroVector);

	UTextBlock* Text(const FText& Content, int32 Size, const FLinearColor& Color, EFont Font = EFont::Text, int32 Outline = 0) const;
	UTextBlock* Title(const FText& Content, int32 Size, const FLinearColor& Color, int32 Outline = 0) const { return Text(Content, Size, Color, EFont::Title, Outline); }
	/** Wraps at this width. */
	UTextBlock* Paragraph(const FText& Content, int32 Size, const FLinearColor& Color, float Width) const;
	UImage* Icon(FName Name, float Size, const FLinearColor& Tint = FLinearColor::White) const;
	UImage* Picture(UTexture2D* Texture, FVector2D Size) const;
	/** A photograph with rounded corners and an ink line round it. */
	UImage* Photo(UTexture2D* Texture, FVector2D Size, float Corner = UScreenStyle::Corner) const;
	/** Repeats sideways, and downwards if bBoth. Tile is the size of one repeat. */
	UImage* Tiled(UTexture2D* Texture, FVector2D Tile, bool bBoth) const;
	/** Opaque ground of a full screen, which also catches touches. */
	UWidget* Backdrop() const;
	UProgressBar* Bar(const FLinearColor& Color) const;
	USizeBox* Sized(UWidget* Child, float Width, float Height) const;   // 0 leaves a side free
	UBorder* Plate(UWidget* Child, const FLinearColor& Color, const FMargin& Padding, float Corner = UScreenStyle::Corner, float Line = 0.f, const FLinearColor& LineColor = FLinearColor::Black) const;
	/** Any content on a button. With a frame of 0 or more it fills the plate up to that edge, which suits pictures. */
	UGameButton* Button(UWidget* Content, const FLinearColor& Color, TFunction<void()> Action, float Frame = -1.f) const;
	/** Icon and text in the middle. Either may be missing. */
	UGameButton* Button(FName IconName, const FText& Label, int32 Size, const FLinearColor& Color, TFunction<void()> Action, UTextBlock** OutText = nullptr) const;
	/** A band of warning stripes across the screen. */
	UWidget* StripeBand(float Height) const;

	UVerticalBox* Column() const;
	UHorizontalBox* Row() const;
	UOverlay* Layers() const;

	static ESlateVisibility ShownIf(bool bShown) { return bShown ? ESlateVisibility::SelfHitTestInvisible : ESlateVisibility::Collapsed; }
	static void Add(UVerticalBox* Box, UWidget* Child, float Above = 0.f, EHorizontalAlignment Align = HAlign_Fill, bool bFill = false);
	static void Add(UHorizontalBox* Box, UWidget* Child, float Before = 0.f, bool bFill = false, EVerticalAlignment Align = VAlign_Center);
	static void Add(UOverlay* Box, UWidget* Child, EHorizontalAlignment Horizontal = HAlign_Fill, EVerticalAlignment Vertical = VAlign_Fill, const FMargin& Padding = FMargin(0.f));
};
