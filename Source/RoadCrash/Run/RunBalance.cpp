#include "Run/RunBalance.h"

#if WITH_EDITOR
#include "Misc/DataValidation.h"
#endif

#include UE_INLINE_GENERATED_CPP_BY_NAME(RunBalance)

#define LOCTEXT_NAMESPACE "RunBalance"

URunBalance::URunBalance()
{
	Pothole = {80.f, 70.f, 15.f, 1.0f, 0.f};
	Barrier = {30.f, 95.f, 20.f, 1.0f, 0.f};
	Pipes = {60.f, 220.f, 25.f, 0.6f, 0.1f};
	Van = {205.f, 88.f, 35.f, 0.7f, 0.15f};
}

float URunBalance::PowerUpTime(ETrackItem PowerUp) const
{
	switch (PowerUp)
	{
	case ETrackItem::WaterJet: return WaterJetTime;
	case ETrackItem::Bumper: return BumperTime;
	case ETrackItem::Magnet: return MagnetTime;
	case ETrackItem::Toolbox: return ToolboxTime;
	default: return 0.f;
	}
}

const FObstacleBalance& URunBalance::GetObstacle(ETrackItem Item) const
{
	switch (Item)
	{
	case ETrackItem::Pothole: return Pothole;
	case ETrackItem::Barrier: return Barrier;
	case ETrackItem::Pipes: return Pipes;
	default: return Van;
	}
}

const FTrackSection* URunBalance::SectionAt(ERunMode Mode, double Distance) const
{
	return Mode != ERunMode::Level ? nullptr
		: Sections.FindByPredicate([Part = Distance / LevelLength()](const FTrackSection& Section) { return Part < Section.Until; });
}

double URunBalance::RestAfter(ERunMode Mode, double Start, double End) const
{
	if (Mode != ERunMode::Endless || StageMetres <= 0.f)
	{
		return 0.0;
	}
	const double Stage = StageMetres * RoadCrash::CmPerMetre;
	const double Rest = RestMetres * RoadCrash::CmPerMetre;
	const double Change = FMath::Max(1.0, FMath::RoundToDouble(0.5 * (Start + End) / Stage)) * Stage;
	return Start < Change + Rest && End > Change - Rest ? Change + Rest : 0.0;
}

float URunBalance::DifficultyAt(ERunMode Mode, double Distance) const
{
	const double Length = Mode == ERunMode::Level ? LevelLength() : EndlessRampMetres * RoadCrash::CmPerMetre;
	const float Progress = static_cast<float>(FMath::Clamp(Distance / Length, 0.0, 1.0));
	return Mode == ERunMode::Level ? FMath::Lerp(LevelStartDifficulty, LevelEndDifficulty, Progress) : Progress;
}

float URunBalance::SpeedAt(ERunMode Mode, double Distance) const
{
	if (Mode == ERunMode::Level)
	{
		const float Part = static_cast<float>(FMath::Clamp(Distance / LevelLength(), 0.0, 1.0));
		const float First = FMath::Lerp(StartSpeed, FMath::Min(LevelStartMaxSpeed, MaxSpeed), LevelStartDifficulty);
		const float Last = FMath::Max(First, FMath::Lerp(StartSpeed, MaxSpeed, LevelEndDifficulty));
		return FMath::Lerp(First, Last, FMath::Lerp(Part, FMath::SmoothStep(0.f, 1.f, Part), LevelSpeedEase));
	}
	const float Part = static_cast<float>(FMath::Clamp(Distance / (EndlessSpeedRampMetres * RoadCrash::CmPerMetre), 0.0, 1.0));
	return FMath::Lerp(StartSpeed, MaxSpeed, 1.f - FMath::Pow(1.f - Part, EndlessSpeedEase));
}

#if WITH_EDITOR
EDataValidationResult URunBalance::IsDataValid(FDataValidationContext& Context) const
{
	if (MaxSpeed < StartSpeed)
	{
		Context.AddError(LOCTEXT("Speed", "MaxSpeed is lower than StartSpeed."));
	}
	// The player must be able to see the next row, behind full dust, while there is still time to avoid it.
	const float Needed = MaxSpeed * (ReactionTime + 2.f * LaneChangeTime);
	if (FullDustSight < Needed)
	{
		Context.AddError(FText::Format(LOCTEXT("Sight", "FullDustSight must be at least {0} cm at this speed and reaction time."), Needed));
	}
	if (Barrier.HalfWidth + MachineHalfWidth >= LaneWidth || Van.HalfWidth + MachineHalfWidth >= LaneWidth || Pothole.HalfWidth + MachineHalfWidth >= LaneWidth)
	{
		Context.AddError(LOCTEXT("Width", "An obstacle reaches into the next lane."));
	}
	if (Pipes.HalfWidth + MachineHalfWidth >= 1.5f * LaneWidth)
	{
		Context.AddError(LOCTEXT("PipesWidth", "The pipes reach into the third lane."));
	}
	return Context.GetNumErrors() > 0 ? EDataValidationResult::Invalid : EDataValidationResult::Valid;
}
#endif

#undef LOCTEXT_NAMESPACE
