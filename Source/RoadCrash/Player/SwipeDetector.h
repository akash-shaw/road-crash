#pragma once

#include "CoreMinimal.h"

/**
 * Turns finger movement into left and right swipes. A swipe counts as soon as the finger has moved far enough, without
 * waiting for it to lift. One gesture gives one swipe, unless the finger turns back or keeps going much further.
 * Distances are parts of the screen's shorter side, so the feel is the same on every resolution.
 */
class ROADCRASH_API FSwipeDetector
{
public:
	/** Finger travel for a swipe. */
	float Threshold = 0.055f;
	/** Further travel in the same direction, without lifting the finger, for a second swipe. */
	float RepeatThreshold = 0.24f;

	void Begin(const FVector2D& Position)
	{
		bActive = true;
		LastDirection = 0;
		Anchor = Position;
	}

	/** Returns -1 for a swipe to the left, 1 to the right, 0 for none. */
	int32 Move(const FVector2D& Position, const FVector2D& ScreenSize)
	{
		const double ShortSide = FMath::Min(ScreenSize.X, ScreenSize.Y);
		if (!bActive || ShortSide <= 0.0)
		{
			return 0;
		}
		const FVector2D Travel = (Position - Anchor) / ShortSide;
		const int32 Direction = Travel.X < 0.0 ? -1 : 1;
		if (LastDirection != 0 && Direction == LastDirection && FMath::Abs(Travel.X) < RepeatThreshold)
		{
			// Follow the finger to its furthest point, so that turning back is noticed at once.
			Furthest = Direction > 0 ? FMath::Max(Furthest, Position.X) : FMath::Min(Furthest, Position.X);
			if (FMath::Abs(Position.X - Furthest) / ShortSide >= Threshold)
			{
				return Fire(-LastDirection, Position);
			}
			return 0;
		}
		if (FMath::Abs(Travel.X) < Threshold || FMath::Abs(Travel.X) < FMath::Abs(Travel.Y))
		{
			return 0;
		}
		return Fire(Direction, Position);
	}

	void End() { bActive = false; }

private:
	int32 Fire(int32 Direction, const FVector2D& Position)
	{
		LastDirection = Direction;
		Anchor = Position;
		Furthest = Position.X;
		return Direction;
	}

	FVector2D Anchor = FVector2D::ZeroVector;
	double Furthest = 0.0;
	int32 LastDirection = 0;
	bool bActive = false;
};
