#pragma once

#include "CoreMinimal.h"

/**
 * An endless road through several environments. It is cut into stages of equal length. Between two stages the road runs
 * through a tunnel, where one environment takes the place of the other. Only arithmetic; the game mode does the loading.
 */
struct FJourney
{
	/** Environments of the campaign, in their order. After the last one they start again. */
	TArray<int32> Stops;
	/** In cm. A whole number of road segments. */
	double StageLength = 150000.0;
	/** The stage whose environment is around the machine now. */
	int32 Stage = 0;

	/** The next environment is loaded from here on, in cm before the change... */
	static constexpr double LoadAhead = 70000.0;
	/** ...and must be there now, because its road comes into view. */
	static constexpr double NeededAhead = 27000.0;
	/** The change happens when the camera, which follows 7 m behind, is well inside the tunnel. */
	static constexpr double ChangeBefore = 900.0;
	/** Segments of road inside the tunnel, on each side of the change. */
	static constexpr int32 TunnelSegments = 1;

	bool IsOn() const { return Stops.Num() > 1; }
	int32 StopOf(int32 AnyStage) const { return Stops[AnyStage % Stops.Num()]; }
	int32 StageAt(double Distance) const { return IsOn() ? FMath::Max(0, FMath::FloorToInt32(Distance / StageLength)) : 0; }
	/** Where the current stage ends. */
	double NextChange() const { return (Stage + 1) * StageLength; }
	/** The change of environment that is closest to this place. */
	double NearestChange(double Distance) const { return FMath::Max(1.0, FMath::RoundToDouble(Distance / StageLength)) * StageLength; }
	/** Half of the length of the tunnel, in cm. */
	static constexpr double HalfTunnel = 3000.0;
	/** 0 in the open, 1 deep in the tunnel. The light follows it. */
	float Inside(double Distance) const
	{
		constexpr double Ramp = 1200.0;
		return IsOn() ? static_cast<float>(FMath::Clamp((HalfTunnel + 0.5 * Ramp - FMath::Abs(Distance - NearestChange(Distance))) / Ramp, 0.0, 1.0)) : 0.f;
	}
	/** The glare of the open air at the far end, which hides how the next environment takes its place. 0 once the way out is near. */
	float Glare(double Distance) const
	{
		const double Before = NearestChange(Distance) - Distance;
		return IsOn() ? static_cast<float>(FMath::Clamp((Before + 0.35 * HalfTunnel) / (0.5 * HalfTunnel), 0.0, 1.0)) : 0.f;
	}
	/** From the change on, while the camera is still between the walls. Nothing can be hit there. */
	bool IsDeepInTunnel(double Distance) const
	{
		const double After = Distance - NearestChange(Distance);
		return IsOn() && After > -ChangeBefore && After < 0.0;
	}
	bool IsInTunnel(int64 Segment, double SegmentLength) const
	{
		const double Middle = (Segment + 0.5) * SegmentLength;
		return IsOn() && FMath::Abs(Middle - NearestChange(Middle)) < TunnelSegments * SegmentLength;
	}
};
