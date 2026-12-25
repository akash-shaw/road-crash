#pragma once

#include "Engine/DataAsset.h"
#include "Run/RunTypes.h"
#include "EnvironmentDefinition.generated.h"

class USoundBase;
class UStaticMesh;
class UWeatherDefinition;

/** One object of a roadside section. */
USTRUCT(BlueprintType)
struct FSceneryPlace
{
	GENERATED_BODY()

	/** Index in UEnvironmentDefinition::Meshes. */
	UPROPERTY(EditAnywhere, Category = "Place")
	int32 Mesh = 0;

	/** Along the section and sideways from the middle of the road, right is positive. */
	UPROPERTY(EditAnywhere, Category = "Place", meta = (Units = "cm"))
	FVector2D At = FVector2D::ZeroVector;

	UPROPERTY(EditAnywhere, Category = "Place", meta = (Units = "deg"))
	float Yaw = 0.f;

	UPROPERTY(EditAnywhere, Category = "Place", meta = (ClampMin = 0.1))
	float Scale = 1.f;

	/** Above the ground, for parts of something larger. */
	UPROPERTY(EditAnywhere, Category = "Place", meta = (Units = "cm"))
	float Lift = 0.f;

	/** Moves by up to this much, and differs a little in size, each time the section comes back. 0: always the same. */
	UPROPERTY(EditAnywhere, Category = "Place", meta = (Units = "cm", ClampMin = 0))
	float Vary = 0.f;

	/** Turned at random each time. */
	UPROPERTY(EditAnywhere, Category = "Place")
	bool bAnyYaw = false;

	/** The lowest preset that shows it: 0 Low, 1 Medium, 2 High. */
	UPROPERTY(EditAnywhere, Category = "Place", meta = (ClampMin = 0, ClampMax = 2))
	int32 Preset = 0;
};

/** 30 m of roadside, arranged by hand, with a character of its own: an orchard, a farmyard, a wheat field. */
USTRUCT(BlueprintType)
struct FRoadsideSection
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, Category = "Section")
	FName Id;

	/** Index in UEnvironmentDefinition::Meshes. */
	UPROPERTY(EditAnywhere, Category = "Section")
	int32 Ground = 0;

	UPROPERTY(EditAnywhere, Category = "Section")
	TArray<FSceneryPlace> Places;
};

/** Everything that makes one environment look different: its meshes and how they are arranged beside the road. */
UCLASS(BlueprintType)
class ROADCRASH_API UEnvironmentDefinition : public UDataAsset
{
	GENERATED_BODY()

public:
	/** Ground and scenery. Sections name them by their place in this list. */
	UPROPERTY(EditAnywhere, Category = "Environment")
	TArray<TObjectPtr<UStaticMesh>> Meshes;

	/** 30 m of road each. The first is the usual one. */
	UPROPERTY(EditAnywhere, Category = "Environment")
	TArray<TObjectPtr<UStaticMesh>> Roads;

	/** The far backdrop, which moves along. */
	UPROPERTY(EditAnywhere, Category = "Environment")
	TObjectPtr<UStaticMesh> Hills;

	UPROPERTY(EditAnywhere, Category = "Environment")
	TArray<FRoadsideSection> Sections;

	/** Order of the sections in endless mode. */
	UPROPERTY(EditAnywhere, Category = "Environment")
	TArray<FName> EndlessRoadside;

	/** Heights of the ground in cm, so that scenery stands on it: one row for each step along a segment, from left to right. */
	UPROPERTY(EditAnywhere, Category = "Environment")
	TArray<float> GroundHeights;

	UPROPERTY(EditAnywhere, Category = "Environment", meta = (Units = "cm", ClampMin = 50))
	float GroundStep = 125.f;

	// What the road is made of. Everything here only changes looks; an environment never changes a rule.

	/** Broken road behind the drills. Empty: the pieces of BP_Road. */
	UPROPERTY(EditAnywhere, Category = "Road")
	TArray<TObjectPtr<UStaticMesh>> DamageMeshes;

	/** Bits that the drills throw up: large, small, soft, and a flat slab. Empty: the bits of BP_RunFeedback. */
	UPROPERTY(EditAnywhere, Category = "Road")
	TArray<TObjectPtr<UStaticMesh>> Rubble;

	/** Obstacles with a look of their own. Each has the size of the one that it replaces. */
	UPROPERTY(EditAnywhere, Category = "Road")
	TMap<ETrackItem, TObjectPtr<UStaticMesh>> Items;

	/** The air when the water runs out. Unlike the ground, so that it is never taken for scenery. */
	UPROPERTY(EditAnywhere, Category = "Road")
	FLinearColor DustColor = FLinearColor(0.76f, 0.52f, 0.29f);

	/** The small clouds beside the track. */
	UPROPERTY(EditAnywhere, Category = "Road")
	FLinearColor PuffColor = FLinearColor(0.62f, 0.43f, 0.25f);

	/** What is heard here: birds, waves, traffic. A loop. */
	UPROPERTY(EditAnywhere, Category = "Sound")
	TObjectPtr<USoundBase> Air;

	/** Music of the runs. Several environments may share one. Empty: the music of the menu. */
	UPROPERTY(EditAnywhere, Category = "Sound")
	TObjectPtr<USoundBase> Music;

	/** For endless mode, one for each run in turn. Empty: those of the campaign. */
	UPROPERTY(EditAnywhere, Category = "Environment")
	TArray<TObjectPtr<UWeatherDefinition>> EndlessWeathers;

	double GroundHeightAt(double Along, double Side, double SegmentLength) const;
	/** The sections of a list of names, as indices. Unknown names are left out. */
	TArray<int32> Resolve(const TArray<FName>& Names) const;

	/** What each mesh needs at most: instances in the near segments, and in the far ones. */
	struct FNeed { int32 Near = 0; int32 Far = 0; };
	TArray<FNeed> CountNeeds(const TArray<int32>& Order, int32 NearSegments, int32 NumSegments, int32 Preset) const;

#if WITH_EDITOR
	virtual EDataValidationResult IsDataValid(class FDataValidationContext& Context) const override;
#endif
};
