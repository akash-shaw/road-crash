#include "Progress/Campaign.h"

#include "Run/RunBalance.h"

#if WITH_EDITOR
#include "Misc/DataValidation.h"
#endif

#include UE_INLINE_GENERATED_CPP_BY_NAME(Campaign)

#define LOCTEXT_NAMESPACE "Campaign"

FText FMission::Describe() const
{
	switch (Objective)
	{
	case EObjective::NoHits: return LOCTEXT("NoHits", "Finish without damage");
	case EObjective::Stars: return FText::Format(LOCTEXT("Stars", "Collect {0} stars"), FMath::RoundToInt32(Amount));
	case EObjective::Health: return FText::Format(LOCTEXT("Health", "Finish with {0} health"), FText::AsPercent(Amount));
	case EObjective::Water: return FText::Format(LOCTEXT("Water", "Keep water above {0}"), FText::AsPercent(Amount));
	default: return FText::Format(LOCTEXT("Machine", "Finish with {0}"), FText::FromName(Machine));
	}
}

EMissionState FMission::Judge(const FRunSummary& Run) const
{
	const EMissionState AtFinish = Run.bCompleted ? EMissionState::Done : EMissionState::Open;
	switch (Objective)
	{
	case EObjective::NoHits: return Run.Hits > 0 ? EMissionState::Missed : AtFinish;
	// Like every mission it needs the finish, so that no run can be cut short for a reward.
	case EObjective::Stars: return Run.Stars >= Amount ? AtFinish : Run.bCompleted ? EMissionState::Missed : EMissionState::Open;
	// Health comes back only through the toolbox, so this stays open until the end.
	case EObjective::Health: return Run.HealthFraction >= Amount ? AtFinish : Run.bCompleted ? EMissionState::Missed : EMissionState::Open;
	case EObjective::Water: return Run.LowestWater < Amount ? EMissionState::Missed : AtFinish;
	default: return Run.Machine != Machine ? EMissionState::Missed : AtFinish;
	}
}

void ULevelDefinition::ApplyTo(URunBalance& Balance) const
{
	Balance.LevelLengthMetres = LengthMetres;
	Balance.LevelStartDifficulty = StartDifficulty;
	Balance.LevelEndDifficulty = EndDifficulty;
	Balance.Sections = Sections;
	Balance.StarLineChance = StarLineChance;
	Balance.SecondsBetweenBottles = SecondsBetweenBottles;
	Balance.SecondsBetweenPowerUps = SecondsBetweenPowerUps;
	Balance.SecondsBetweenToolboxes = SecondsBetweenToolboxes;
}

const ULevelDefinition* UCampaign::FindLevel(FName Id) const
{
	const int32 Environment = EnvironmentOf(Id);
	return Environment == INDEX_NONE ? nullptr
		: Environments[Environment].Levels.FindByPredicate([Id](const ULevelDefinition* Level) { return Level && Level->Id == Id; })->Get();
}

int32 UCampaign::EnvironmentOf(FName Id) const
{
	return Environments.IndexOfByPredicate([Id](const FCampaignEnvironment& Environment)
	{
		return Environment.Levels.ContainsByPredicate([Id](const ULevelDefinition* Level) { return Level && Level->Id == Id; });
	});
}

int32 UCampaign::NumberOf(FName Level) const
{
	int32 Number = 0;
	for (const FCampaignEnvironment& Environment : Environments)
	{
		for (const ULevelDefinition* Other : Environment.Levels)
		{
			++Number;
			if (Other && Other->Id == Level) { return Number; }
		}
	}
	return 0;
}

int32 UCampaign::NumLevels() const
{
	int32 Number = 0;
	for (const FCampaignEnvironment& Environment : Environments) { Number += Environment.Levels.Num(); }
	return Number;
}

const ULevelDefinition* UCampaign::LevelAfter(FName Id) const
{
	bool bFound = false;
	for (const FCampaignEnvironment& Environment : Environments)
	{
		for (const ULevelDefinition* Level : Environment.Levels)
		{
			if (bFound) { return Level; }
			bFound = Level && Level->Id == Id;
		}
	}
	return nullptr;
}

const ULevelDefinition* UCampaign::FirstLevel() const
{
	for (const FCampaignEnvironment& Environment : Environments)
	{
		if (!Environment.Levels.IsEmpty()) { return Environment.Levels[0]; }
	}
	return nullptr;
}

uint8 UCampaign::GoalsOf(const FRunSummary& Run) const
{
	if (!Run.bCompleted)
	{
		return 0;
	}
	return static_cast<uint8>(ELevelGoal::Finish)
		| (Run.HealthFraction >= HealthGoal ? static_cast<uint8>(ELevelGoal::Health) : 0)
		| (Run.Stars >= StarsNeeded(Run.StarsInLevel) ? static_cast<uint8>(ELevelGoal::Stars) : 0);
}

#if WITH_EDITOR
EDataValidationResult ULevelDefinition::IsDataValid(FDataValidationContext& Context) const
{
	if (Id.IsNone() || Name.IsEmpty())
	{
		Context.AddError(LOCTEXT("LevelId", "A level needs an Id and a name."));
	}
	if (EndDifficulty < StartDifficulty)
	{
		Context.AddError(LOCTEXT("LevelDifficulty", "The level gets easier towards its end."));
	}
	float Last = 0.f;
	for (const FTrackSection& Section : Sections)
	{
		if (Section.Until <= Last)
		{
			Context.AddError(LOCTEXT("SectionOrder", "Sections must be in order, each ending later than the one before."));
		}
		Last = Section.Until;
	}
	return Context.GetNumErrors() > 0 ? EDataValidationResult::Invalid : EDataValidationResult::Valid;
}

EDataValidationResult UCampaign::IsDataValid(FDataValidationContext& Context) const
{
	// Two levels or missions with one Id would share their record in the saved game.
	TSet<FName> Ids;
	auto Check = [&Ids, &Context](FName Id)
	{
		bool bTwice = false;
		Ids.Add(Id, &bTwice);
		if (bTwice || Id.IsNone()) { Context.AddError(FText::Format(LOCTEXT("Ids", "The Id '{0}' is missing or used twice."), FText::FromName(Id))); }
	};
	for (const FCampaignEnvironment& Environment : Environments)
	{
		Check(Environment.Id);
		if (!Environment.Levels.IsEmpty() && Environment.Environment.IsNull())
		{
			Context.AddError(FText::Format(LOCTEXT("NoEnvironment", "'{0}' has levels but no environment to play them in."), Environment.Name));
		}
		for (const ULevelDefinition* Level : Environment.Levels)
		{
			if (!Level)
			{
				Context.AddError(LOCTEXT("NoLevel", "An entry in the list of levels is empty."));
				continue;
			}
			Check(Level->Id);
			for (const FMission& Mission : Level->Missions) { Check(Mission.Id); }
		}
	}
	return Context.GetNumErrors() > 0 ? EDataValidationResult::Invalid : EDataValidationResult::Valid;
}
#endif

#undef LOCTEXT_NAMESPACE
