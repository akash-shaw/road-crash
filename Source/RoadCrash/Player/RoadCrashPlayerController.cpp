#include "Player/RoadCrashPlayerController.h"

#include "Engine/LocalPlayer.h"
#include "Engine/World.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "Game/RoadCrashGameMode.h"
#include "UI/RunScreens.h"

#include UE_INLINE_GENERATED_CPP_BY_NAME(RoadCrashPlayerController)

ARoadCrashPlayerController::ARoadCrashPlayerController()
{
	bShowMouseCursor = true;
}

void ARoadCrashPlayerController::BeginPlay()
{
	Super::BeginPlay();

	Swipe.Threshold = SwipeThreshold;
	SetInputMode(FInputModeGameAndUI().SetHideCursorDuringCapture(false));
	if (UEnhancedInputLocalPlayerSubsystem* Input = ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(GetLocalPlayer()); Input && Keys)
	{
		Input->AddMappingContext(Keys, 0);
	}
	if (ScreensClass)
	{
		Screens = CreateWidget<URunScreens>(this, ScreensClass);
		Screens->AddToViewport();
	}
	if (ARoadCrashGameMode* GameMode = GetRunGameMode())
	{
		GameMode->OnRunStateChanged.AddUObject(this, &ARoadCrashPlayerController::OnRunStateChanged);
	}
}

void ARoadCrashPlayerController::SetupInputComponent()
{
	Super::SetupInputComponent();

	// Enhanced Input has no swipe, so fingers are read directly and keys go through it.
	InputComponent->BindTouch(IE_Pressed, this, &ARoadCrashPlayerController::TouchBegan);
	InputComponent->BindTouch(IE_Repeat, this, &ARoadCrashPlayerController::TouchMoved);
	InputComponent->BindTouch(IE_Released, this, &ARoadCrashPlayerController::TouchEnded);

	if (UEnhancedInputComponent* Input = Cast<UEnhancedInputComponent>(InputComponent))
	{
		if (LeftAction) { Input->BindAction(LeftAction, ETriggerEvent::Started, this, &ARoadCrashPlayerController::MoveLeft); }
		if (RightAction) { Input->BindAction(RightAction, ETriggerEvent::Started, this, &ARoadCrashPlayerController::MoveRight); }
		if (PauseAction) { Input->BindAction(PauseAction, ETriggerEvent::Started, this, &ARoadCrashPlayerController::TogglePause); }
	}
}

ARoadCrashGameMode* ARoadCrashPlayerController::GetRunGameMode() const
{
	return GetWorld()->GetAuthGameMode<ARoadCrashGameMode>();
}

void ARoadCrashPlayerController::TouchBegan(ETouchIndex::Type Finger, FVector Position)
{
	// The same finger can only begin again if its release was lost, for example when another app came to the front.
	if (ActiveFinger == ETouchIndex::MAX_TOUCHES || ActiveFinger == Finger)
	{
		ActiveFinger = Finger;
		Swipe.Begin(FVector2D(Position));
	}
}

void ARoadCrashPlayerController::TouchMoved(ETouchIndex::Type Finger, FVector Position)
{
	if (Finger == ActiveFinger)
	{
		FIntPoint Size = FIntPoint::ZeroValue;
		GetViewportSize(Size.X, Size.Y);
		Steer(Swipe.Move(FVector2D(Position), FVector2D(Size)));
	}
}

void ARoadCrashPlayerController::TouchEnded(ETouchIndex::Type Finger, FVector Position)
{
	if (Finger == ActiveFinger)
	{
		// A very quick flick can begin and end between two frames.
		TouchMoved(Finger, Position);
		Swipe.End();
		ActiveFinger = ETouchIndex::MAX_TOUCHES;
	}
}

void ARoadCrashPlayerController::OnRunStateChanged(ERunState State)
{
	// A touch from before a pause must not steer after it.
	Swipe.End();
	ActiveFinger = ETouchIndex::MAX_TOUCHES;
}

void ARoadCrashPlayerController::Steer(int32 Direction)
{
	if (ARoadCrashGameMode* GameMode = Direction != 0 ? GetRunGameMode() : nullptr)
	{
		GameMode->ChangeLane(Direction);
	}
}

void ARoadCrashPlayerController::MoveLeft() { Steer(-1); }
void ARoadCrashPlayerController::MoveRight() { Steer(1); }

void ARoadCrashPlayerController::TogglePause()
{
	if (Screens && Screens->GoBack())
	{
		return;
	}
	if (ARoadCrashGameMode* GameMode = GetRunGameMode())
	{
		if (GameMode->GetRun().GetState() == ERunState::Running) { GameMode->PauseRun(); }
		else { GameMode->ResumeRun(); }
	}
}
