#pragma once

#include "Run/RunTypes.h"
#include "Run/TrackGenerator.h"

class URunBalance;

/**
 * The rules of one run: movement, collisions, health, water, dust, stars and score. It knows nothing about actors, so it can
 * be tested without a level. Nothing here depends on graphics quality or frame rate.
 */
class ROADCRASH_API FRunSimulation
{
public:
	void Reset(const URunBalance& InBalance, ERunMode InMode, int32 InSeed);

	/** Advances a running game. Does nothing when paused, failed, completed or in the menu. */
	void Advance(double DeltaSeconds);

	/** -1 moves left, 1 moves right. Returns false at the edge of the road or when not running. */
	bool ChangeLane(int32 Direction);

	void Start();
	bool Pause();
	bool Resume();
	void ReturnToMenu();

	/** Moves the machine along the safe route. For tests and performance runs. */
	void SteerSafely();

	ERunState GetState() const { return State; }
	ERunMode GetMode() const { return Mode; }
	int32 GetSeed() const { return Seed; }
	double GetDistance() const { return Distance; }
	double GetOffset() const { return Offset; }
	/** Sideways speed divided by forward speed: the machine's heading. */
	double GetHeading() const { return Heading; }
	int32 GetLane() const { return Lane; }
	double GetSpeed() const { return Speed; }
	float GetHealth() const { return Health; }
	float GetHealthFraction() const;
	float GetWater() const { return Water; }
	float GetWaterFraction() const;
	/** Seconds left of a power-up or the toolbox. This is playing time: it stands still while the run is paused. */
	double GetPowerUp(ETrackItem PowerUp) const;
	bool HasToolbox() const { return ToolboxLeft > 0.0; }
	bool WasRepaired() const { return bRepaired; }
	/** Machine is left empty, because the rules do not know who drives. */
	FRunSummary GetSummary() const;
	/** 0 is clear air, 1 is the thickest dust. */
	float GetDust() const { return Dust; }
	bool IsRecovering() const { return Recovery > 0.0 || Protection > 0.0; }
	int32 GetStars() const { return Stars; }
	int32 GetMetres() const { return static_cast<int32>(Distance / RoadCrash::CmPerMetre); }
	int32 GetScore() const;
	/** 0 to 1 in a level, 0 in endless mode. */
	float GetLevelProgress() const;
	const FTrackGenerator& GetTrack() const { return Track; }

	/** What happened since the last call. */
	TArray<FRunEvent>& GetEvents() { return Events; }

	/** For tests and performance runs. */
	void SetWater(float Value);
	void Give(ETrackItem Item);
	void SkipTo(double NewDistance);
	void SetInvulnerable(bool bValue) { bInvulnerable = bValue; }

	/** How far ahead of the machine the track exists, and how far behind it is kept, in cm. The camera is 720 cm behind. */
	static constexpr double GenerateAhead = 18000.0;
	static constexpr double KeepBehind = 1000.0;

private:
	void Step(double DeltaSeconds);
	void MoveSideways(double DeltaSeconds);
	void UseWater(double DeltaSeconds);
	void TouchItems(double From);
	void Hit(const FTrackItem& Item);
	void Collect(const FTrackItem& Item);
	void UsePowerUps(double DeltaSeconds);
	/** The time left of a power-up or the toolbox, or null for anything else. */
	double* TimeLeft(ETrackItem PowerUp);
	void DropPowerUps();
	void Repair();
	void Announce(ERunEvent Type, const FTrackItem* Item = nullptr, int32 Direction = 0);

	const URunBalance* Balance = nullptr;
	FTrackGenerator Track;
	TArray<FRunEvent> Events;
	ERunState State = ERunState::Menu;
	ERunMode Mode = ERunMode::Endless;
	int32 Seed = 0;

	double Distance = 0.0;
	double Speed = 0.0;
	int32 Lane = RoadCrash::CentreLane;
	double Offset = 0.0;
	double Heading = 0.0;
	double ChangeFrom = 0.0;
	double ChangeElapsed = 0.0;
	double ChangeDuration = 0.0;

	float Health = 0.f;
	float Water = 0.f;
	float Dust = 0.f;
	double Recovery = 0.0;
	/** Obstacles do no damage, but unlike recovery it does not slow the machine. */
	double Protection = 0.0;
	double JetLeft = 0.0;
	double MagnetLeft = 0.0;
	double BumperLeft = 0.0;
	double ToolboxLeft = 0.0;
	bool bRepaired = false;
	int32 Stars = 0;
	int32 StarsInLevel = 0;
	int32 Hits = 0;
	float LowestWater = 1.f;
	bool bInvulnerable = false;
};
