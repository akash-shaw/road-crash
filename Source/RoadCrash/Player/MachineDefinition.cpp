#include "Player/MachineDefinition.h"

#include "Engine/StaticMesh.h"
#include "Materials/MaterialInterface.h"
#include "Run/RunBalance.h"

#if WITH_EDITOR
#include "Misc/DataValidation.h"
#endif

#include UE_INLINE_GENERATED_CPP_BY_NAME(MachineDefinition)

#define LOCTEXT_NAMESPACE "MachineDefinition"

FTransform FMachineBelt::At(double Along) const
{
	const double Flat = Front - Back;
	const double Bend = UE_DOUBLE_PI * Radius;
	double Left = FMath::Fmod(Along, Length());
	Left = Left < 0.0 ? Left + Length() : Left;
	// Forwards along the top, down around the front, back along the road, up around the rear.
	if (Left < Flat)
	{
		return FTransform(FVector(Back + Left, 0.0, Height + Radius));
	}
	Left -= Flat;
	if (Left < Bend)
	{
		const double Angle = Left / Radius;
		return FTransform(FRotator(-FMath::RadiansToDegrees(Angle), 0.0, 0.0), FVector(Front + Radius * FMath::Sin(Angle), 0.0, Height + Radius * FMath::Cos(Angle)));
	}
	Left -= Bend;
	if (Left < Flat)
	{
		return FTransform(FRotator(-180.0, 0.0, 0.0), FVector(Front - Left, 0.0, Height - Radius));
	}
	const double Angle = (Left - Flat) / Radius;
	return FTransform(FRotator(-180.0 - FMath::RadiansToDegrees(Angle), 0.0, 0.0), FVector(Back - Radius * FMath::Sin(Angle), 0.0, Height - Radius * FMath::Cos(Angle)));
}

URunBalance* UMachineDefinition::MakeBalance(const URunBalance& Base, UObject* Outer) const
{
	URunBalance* Balance = DuplicateObject(&Base, Outer);
	Balance->ClearFlags(RF_Public | RF_Standalone);   // copied from the asset, and would keep every copy alive in the editor
	Balance->MaxHealth *= Stats.Health;
	Balance->MaxWater *= Stats.WaterTank;
	Balance->WaterPerSecond *= Stats.WaterUse;
	Balance->LaneChangeTime *= Stats.LaneChangeTime;
	return Balance;
}

UMaterialInterface* UMachineDefinition::GetSkin(int32 Index) const
{
	return Skins.IsEmpty() ? nullptr : Skins[Skins.IsValidIndex(Index) ? Index : 0].Material.Get();
}

#if WITH_EDITOR
EDataValidationResult UMachineDefinition::IsDataValid(FDataValidationContext& Context) const
{
	if (Id.IsNone() || Name.IsEmpty())
	{
		Context.AddError(LOCTEXT("Name", "The machine has no Id or no name."));
	}
	if (Skins.IsEmpty() || Skins.ContainsByPredicate([](const FMachineSkin& Skin) { return !Skin.Material || Skin.Id.IsNone() || Skin.Name.IsEmpty(); }))
	{
		Context.AddError(LOCTEXT("Skins", "A machine needs at least one skin, and each skin an Id, a name and a material."));
	}
	if (Parts.IsEmpty() || Parts.ContainsByPredicate([](const FMachinePart& Part) { return !Part.Mesh; }))
	{
		Context.AddError(LOCTEXT("Parts", "The machine has no parts, or a part has no mesh."));
	}
	if (!Parts.ContainsByPredicate([](const FMachinePart& Part) { return Part.Type == EMachinePart::Water; }))
	{
		Context.AddError(LOCTEXT("Water", "No part shows how much water is left."));
	}
	return Context.GetNumErrors() > 0 ? EDataValidationResult::Invalid : EDataValidationResult::Valid;
}
#endif

#undef LOCTEXT_NAMESPACE
