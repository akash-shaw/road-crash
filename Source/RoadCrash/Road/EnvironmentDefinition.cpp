#include "Road/EnvironmentDefinition.h"

#include "Engine/StaticMesh.h"

#if WITH_EDITOR
#include "Misc/DataValidation.h"
#endif

#include UE_INLINE_GENERATED_CPP_BY_NAME(EnvironmentDefinition)

#define LOCTEXT_NAMESPACE "EnvironmentDefinition"

double UEnvironmentDefinition::GroundHeightAt(double Along, double Side, double SegmentLength) const
{
	const int32 Rows = FMath::RoundToInt32(SegmentLength / GroundStep);   // the ground repeats after the last row
	const int32 Columns = Rows > 0 ? GroundHeights.Num() / Rows : 0;
	if (Columns < 2)
	{
		return 0.0;
	}
	const double X = FMath::Clamp(Along / GroundStep, 0.0, Rows - 0.001);
	const double Y = FMath::Clamp(Side / GroundStep + 0.5 * (Columns - 1), 0.0, Columns - 1.001);
	const int32 Row = FMath::FloorToInt32(X);
	const int32 Column = FMath::FloorToInt32(Y);
	auto At = [this, Rows, Columns](int32 R, int32 C) { return static_cast<double>(GroundHeights[(R % Rows) * Columns + C]); };
	return FMath::BiLerp(At(Row, Column), At(Row + 1, Column), At(Row, Column + 1), At(Row + 1, Column + 1), X - Row, Y - Column);
}

TArray<int32> UEnvironmentDefinition::Resolve(const TArray<FName>& Names) const
{
	TArray<int32> Order;
	for (const FName Name : Names)
	{
		const int32 Index = Sections.IndexOfByPredicate([Name](const FRoadsideSection& Section) { return Section.Id == Name; });
		if (Index != INDEX_NONE) { Order.Add(Index); }
	}
	return Order;
}

TArray<UEnvironmentDefinition::FNeed> UEnvironmentDefinition::CountNeeds(const TArray<int32>& Order, int32 NearSegments, int32 NumSegments, int32 Preset) const
{
	TArray<FNeed> Most;
	Most.SetNum(Meshes.Num());
	TArray<FNeed> Now;
	for (int32 First = 0; First < Order.Num(); ++First)
	{
		Now.Init(FNeed(), Meshes.Num());
		for (int32 Offset = 0; Offset < NumSegments; ++Offset)
		{
			const FRoadsideSection& Section = Sections[Order[(First + Offset) % Order.Num()]];
			auto Add = [&Now, bNear = Offset < NearSegments](int32 Mesh) { ++(bNear ? Now[Mesh].Near : Now[Mesh].Far); };
			Add(Section.Ground);
			for (const FSceneryPlace& Place : Section.Places)
			{
				if (Place.Preset <= Preset) { Add(Place.Mesh); }
			}
		}
		for (int32 Mesh = 0; Mesh < Meshes.Num(); ++Mesh)
		{
			Most[Mesh].Near = FMath::Max(Most[Mesh].Near, Now[Mesh].Near);
			Most[Mesh].Far = FMath::Max(Most[Mesh].Far, Now[Mesh].Far);
		}
	}
	return Most;
}

#if WITH_EDITOR
EDataValidationResult UEnvironmentDefinition::IsDataValid(FDataValidationContext& Context) const
{
	if (Meshes.Contains(nullptr) || Roads.IsEmpty() || Roads.Contains(nullptr) || !Hills)
	{
		Context.AddError(LOCTEXT("Meshes", "A mesh is missing."));
	}
	for (const FRoadsideSection& Section : Sections)
	{
		if (!Meshes.IsValidIndex(Section.Ground) || Section.Places.ContainsByPredicate([this](const FSceneryPlace& Place) { return !Meshes.IsValidIndex(Place.Mesh); }))
		{
			Context.AddError(FText::Format(LOCTEXT("Index", "Section '{0}' uses a mesh that is not in the list."), FText::FromName(Section.Id)));
		}
		// Nothing may stand on the road or its shoulder.
		if (Section.Places.ContainsByPredicate([](const FSceneryPlace& Place) { return FMath::Abs(Place.At.Y) - Place.Vary < 450.0; }))
		{
			Context.AddError(FText::Format(LOCTEXT("OnRoad", "Section '{0}' puts something on the road."), FText::FromName(Section.Id)));
		}
	}
	if (DamageMeshes.Contains(nullptr) || Rubble.Contains(nullptr) || (Rubble.Num() != 0 && Rubble.Num() != 4) || EndlessWeathers.Contains(nullptr))
	{
		Context.AddError(LOCTEXT("RoadLook", "A piece of the road or a weather is missing. Rubble needs none or four meshes."));
	}
	if (Resolve(EndlessRoadside).Num() != EndlessRoadside.Num() || EndlessRoadside.IsEmpty())
	{
		Context.AddError(LOCTEXT("Endless", "The order for endless mode is empty or names a section that does not exist."));
	}
	return Context.GetNumErrors() > 0 ? EDataValidationResult::Invalid : EDataValidationResult::Valid;
}
#endif

#undef LOCTEXT_NAMESPACE
