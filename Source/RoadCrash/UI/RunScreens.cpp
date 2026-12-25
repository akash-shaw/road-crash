#include "UI/RunScreens.h"

#include "Blueprint/WidgetTree.h"
#include "Components/Image.h"
#include "Components/Overlay.h"
#include "Engine/GameInstance.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "Game/RoadCrashGameMode.h"
#include "Game/RoadCrashSettings.h"
#include "Kismet/GameplayStatics.h"
#include "Player/DrillMachine.h"
#include "Player/RoadCrashPlayerController.h"
#include "UI/GameScreens.h"
#include "UI/RunDisplay.h"
#include "UI/ScreenStyle.h"

#include UE_INLINE_GENERATED_CPP_BY_NAME(RunScreens)

namespace
{
	constexpr float CurtainTime = 0.32f;
	constexpr float ArrivalTime = 0.16f;

	TSubclassOf<UGameScreen> ClassOf(EScreen Screen)
	{
		switch (Screen)
		{
		case EScreen::Menu: return UMenuScreen::StaticClass();
		case EScreen::Play: return UPlayScreen::StaticClass();
		case EScreen::Garage: return UGarageScreen::StaticClass();
		case EScreen::Settings: return USettingsScreen::StaticClass();
		case EScreen::Credits: return UCreditsScreen::StaticClass();
		case EScreen::Pause: return UPauseScreen::StaticClass();
		case EScreen::Result: return UResultScreen::StaticClass();
		default: return ULeaveScreen::StaticClass();
		}
	}
}

#if !UE_BUILD_SHIPPING
static FAutoConsoleCommandWithWorldAndArgs OpenCommand(TEXT("RoadCrash.Open"), TEXT("Opens a screen: RoadCrash.Open Play|Endless|Garage|Settings|Credits|Leave"),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		const ARoadCrashPlayerController* Player = Cast<ARoadCrashPlayerController>(UGameplayStatics::GetPlayerController(World, 0));
		if (!Player || !Player->GetScreens() || Args.IsEmpty()) { return; }
		UPlayScreen::bEndlessFirst = Args[0] == TEXT("Endless");
		const TPair<const TCHAR*, EScreen> Names[] = {{TEXT("Play"), EScreen::Play}, {TEXT("Endless"), EScreen::Play}, {TEXT("Garage"), EScreen::Garage},
			{TEXT("Settings"), EScreen::Settings}, {TEXT("Credits"), EScreen::Credits}, {TEXT("Leave"), EScreen::Leave}};
		for (const TPair<const TCHAR*, EScreen>& Name : Names)
		{
			if (Args[0] == Name.Key) { Player->GetScreens()->Open(Name.Value); }
		}
	}));
#endif

const UScreenStyle& URunScreens::GetStyle() const
{
	return Style ? *Style : *GetDefault<UScreenStyle>();
}

ADrillMachine* URunScreens::GetMachine() const
{
	return Cast<ADrillMachine>(UGameplayStatics::GetPlayerPawn(this, 0));
}

TSharedRef<SWidget> URunScreens::RebuildWidget()
{
	if (WidgetTree && !WidgetTree->RootWidget)
	{
		Root = WidgetTree->ConstructWidget<UOverlay>();
		Root->SetVisibility(ESlateVisibility::SelfHitTestInvisible);
		WidgetTree->RootWidget = Root;
		if (!IsDesignTime() && GetOwningPlayer())
		{
			Display = CreateWidget<URunDisplay>(this);
			Display->Screens = this;
			FScreenBuilder::Add(Root, Display);
			Screens.SetNum(static_cast<int32>(EScreen::Count));
		}
		Curtain = WidgetTree->ConstructWidget<UImage>();
		Curtain->SetColorAndOpacity(GetStyle().Ink);
		Curtain->SetVisibility(ESlateVisibility::Collapsed);
		FScreenBuilder::Add(Root, Curtain);
	}
	return Super::RebuildWidget();
}

UGameScreen* URunScreens::Find(EScreen Screen)
{
	TObjectPtr<UGameScreen>& Found = Screens[static_cast<int32>(Screen)];
	if (!Found)
	{
		Found = CreateWidget<UGameScreen>(this, ClassOf(Screen));
		Found->Screens = this;
		FScreenBuilder::Add(Root, Found);
		// The curtain stays in front of everything.
		Root->RemoveChild(Curtain);
		FScreenBuilder::Add(Root, Curtain);
	}
	return Found;
}

void URunScreens::NativeConstruct()
{
	Super::NativeConstruct();
	GameMode = GetWorld()->GetAuthGameMode<ARoadCrashGameMode>();
	Settings = GetGameInstance() ? GetGameInstance()->GetSubsystem<URoadCrashSettings>() : nullptr;
	if (GameMode.IsValid() && Settings.IsValid() && Display)
	{
		GameMode->OnRunEvent.AddUObject(Display.Get(), &URunDisplay::OnRunEvent);
		GameMode->OnRunStateChanged.AddUObject(this, &URunScreens::OnRunStateChanged);
		Settings->OnChanged.AddUObject(this, &URunScreens::OnProgressChanged);
		Settings->OnProgressChanged.AddUObject(this, &URunScreens::OnProgressChanged);
		OnRunStateChanged(GameMode->GetRun().GetState());
	}
}

void URunScreens::NativeDestruct()
{
	if (GameMode.IsValid())
	{
		GameMode->OnRunEvent.RemoveAll(Display.Get());
		GameMode->OnRunStateChanged.RemoveAll(this);
	}
	if (Settings.IsValid())
	{
		Settings->OnChanged.RemoveAll(this);
		Settings->OnProgressChanged.RemoveAll(this);
	}
	if (UGameViewportClient* Viewport = GetWorld() ? GetWorld()->GetGameViewport() : nullptr)
	{
		Viewport->bDisableWorldRendering = false;
	}
	Super::NativeDestruct();
}

void URunScreens::OnRunStateChanged(ERunState State)
{
	if (GameMode->GetRunNumber() != ShownRun)
	{
		ShownRun = GameMode->GetRunNumber();
		if (State == ERunState::Running) { DropCurtain(); }
	}
	Stack.Reset();
	switch (State)
	{
	case ERunState::Menu: Stack.Add(EScreen::Menu); break;
	case ERunState::Running: break;
	case ERunState::Paused: Stack.Add(EScreen::Pause); break;
	default: Stack.Add(EScreen::Result); break;
	}
	Display->OnRunStateChanged(State);
	Update();
}

void URunScreens::OnProgressChanged()
{
	if (!Stack.IsEmpty())
	{
		Find(Stack.Last())->Refresh();
	}
}

void URunScreens::Open(EScreen Screen, bool bAtOnce)
{
	Stack.Remove(Screen);
	Stack.Add(Screen);
	Update(bAtOnce);
}

bool URunScreens::GoBack()
{
	if (Stack.Num() > 1)
	{
		Stack.Pop();
		Update();
		return true;
	}
	if (GetOpen() == EScreen::Menu)
	{
		Open(EScreen::Leave);
		return true;
	}
	if (GetOpen() == EScreen::Result)
	{
		GameMode->ReturnToMenu();
		return true;
	}
	return false;
}

void URunScreens::Update(bool bAtOnce)
{
	const EScreen Front = GetOpen();
	for (int32 Index = 0; Index < Screens.Num(); ++Index)
	{
		if (Screens[Index] && Index != static_cast<int32>(Front) && Screens[Index]->IsVisible())
		{
			Screens[Index]->OnHidden();
			Screens[Index]->SetVisibility(ESlateVisibility::Collapsed);
		}
	}
	if (bInGarage != (Front == EScreen::Garage))
	{
		bInGarage = !bInGarage;
		DropCurtain();
	}
	if (bAtOnce)
	{
		CurtainLeft = 0.f;
		Curtain->SetVisibility(ESlateVisibility::Collapsed);
	}
	UGameScreen* Shown = Stack.IsEmpty() ? nullptr : Find(Front);
	Waiting = Shown && !bAtOnce ? Shown->Wait() : 0.f;
	if (Shown)
	{
		// The menu lets touches through between its buttons. Everything else catches them.
		Shown->SetVisibility(Waiting > 0.f ? ESlateVisibility::HitTestInvisible : ESlateVisibility::SelfHitTestInvisible);
		Shown->OnShown();
		Shown->Refresh();
		Arrival = bAtOnce ? 1.f : 0.f;
		Shown->SetRenderOpacity(Arrival);
		Shown->SetRenderTranslation(FVector2D::ZeroVector);
	}
	if (UGameViewportClient* Viewport = GetWorld()->GetGameViewport())
	{
		// Nobody can see the road behind a full screen, so the phone need not draw it.
		Viewport->bDisableWorldRendering = Shown && Shown->CoversWorld();
	}
}

void URunScreens::DropCurtain()
{
	CurtainLeft = CurtainTime;
	Curtain->SetRenderOpacity(1.f);
	Curtain->SetVisibility(ESlateVisibility::HitTestInvisible);
}

void URunScreens::NativeTick(const FGeometry& Geometry, float DeltaSeconds)
{
	Super::NativeTick(Geometry, DeltaSeconds);
	if (CurtainLeft > 0.f)
	{
		CurtainLeft = FMath::Max(0.f, CurtainLeft - FMath::Min(DeltaSeconds, 0.05f));
		Curtain->SetRenderOpacity(FMath::Clamp(1.4f * CurtainLeft / CurtainTime, 0.f, 1.f));
		if (CurtainLeft <= 0.f) { Curtain->SetVisibility(ESlateVisibility::Collapsed); }
	}
	if (Waiting > 0.f && !Stack.IsEmpty())
	{
		Waiting -= FMath::Min(DeltaSeconds, 0.05f);
		if (Waiting <= 0.f) { Find(Stack.Last())->SetVisibility(ESlateVisibility::SelfHitTestInvisible); }
	}
	else if (Arrival < 1.f && !Stack.IsEmpty())
	{
		Arrival = FMath::Min(1.f, Arrival + FMath::Min(DeltaSeconds, 0.05f) / ArrivalTime);
		const float Eased = 1.f - FMath::Square(1.f - Arrival);
		UGameScreen* Shown = Find(Stack.Last());
		Shown->SetRenderOpacity(Shown->CoversWorld() ? 1.f : Eased);
		Shown->SetRenderTranslation(FVector2D(0.0, 36.0 * (1.0 - Eased)));
	}
}
