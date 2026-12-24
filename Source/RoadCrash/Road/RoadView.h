#pragma once

#include "GameFramework/Actor.h"
#include "Run/RunTypes.h"
#include "RoadView.generated.h"

class ARoadCrashGameMode;
class UInstancedStaticMeshComponent;
class UMaterialInstanceDynamic;
class UMaterialInterface;
class UStaticMesh;
class UStaticMeshComponent;

/** One kind of roadside object, repeated along the road. It never touches gameplay. */
USTRUCT(BlueprintType)
struct FSceneryKind
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, Category = "Scenery")
	TObjectPtr<UStaticMesh> Mesh;

	/** How many stand along each road segment, both sides together, on High. */
	UPROPERTY(EditAnywhere, Category = "Scenery", meta = (ClampMin = 0, ClampMax = 32))
	int32 PerSegment = 4;

	/** Chance that each of them is there. */
	UPROPERTY(EditAnywhere, Category = "Scenery", meta = (ClampMin = 0, ClampMax = 1))
	float Chance = 1.f;

	/** Nearest and furthest distance from the middle of the road. */
	UPROPERTY(EditAnywhere, Category = "Scenery", meta = (Units = "cm"))
	float Near = 700.f;

	UPROPERTY(EditAnywhere, Category = "Scenery", meta = (Units = "cm"))
	float Far = 3000.f;

	UPROPERTY(EditAnywhere, Category = "Scenery", meta = (ClampMin = 0.1))
	float MinScale = 0.8f;

	UPROPERTY(EditAnywhere, Category = "Scenery", meta = (ClampMin = 0.1))
	float MaxScale = 1.25f;

	/** On: evenly spaced and facing along the road, as for fences and signs. Off: scattered and turned at random. */
	UPROPERTY(EditAnywhere, Category = "Scenery")
	bool bInLine = false;

	/** Fewer of them on Low and Medium. */
	UPROPERTY(EditAnywhere, Category = "Scenery")
	bool bReduceOnLowerQuality = true;
};

/**
 * Draws the road, the roadside, the broken track behind the drills, and everything standing on the road.
 *
 * It keeps a fixed number of segments. When the machine leaves one behind, that segment moves to the front. Each kind of
 * mesh is one instanced component with a fixed number of instances, so a long run creates no actors, components or
 * instances. Unused instances have zero scale.
 */
UCLASS(Blueprintable)
class ROADCRASH_API ARoadView : public AActor
{
	GENERATED_BODY()

public:
	ARoadView();

	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;

	const TMap<ETrackItem, TObjectPtr<UStaticMesh>>& GetItemMeshes() const { return ItemMeshes; }

	/** The first road segment to show for a machine at this distance. */
	static int64 FirstSegment(double Distance, double SegmentLength) { return FMath::FloorToInt64(Distance / SegmentLength) - 1; }
	/** Where to begin filling when First becomes the first segment and Shown was: only the new ones, or all after a jump. MIN_int64: nothing was shown. */
	static int64 FirstToFill(int64 First, int64 Shown, int32 NumSegments)
	{
		return Shown == MIN_int64 || First < Shown || First - Shown >= NumSegments ? First : Shown + NumSegments;
	}
	/** The place in a fixed list of segments that belongs to this one. Neighbours never share a place. */
	static int32 SlotOf(int64 Segment, int32 NumSegments) { return static_cast<int32>(((Segment % NumSegments) + NumSegments) % NumSegments); }

	/** Where the road that is shown ends. Nothing is shown beyond it. */
	static double RoadEnd(double Distance, double SegmentLength, int32 NumSegments) { return (FirstSegment(Distance, SegmentLength) + NumSegments) * SegmentLength; }

	/**
	 * The most items of one kind that can be shown at once. Unused places still cost triangles, so these are only a little
	 * above what half an hour of play needs. With more, the farthest would appear late.
	 */
	static constexpr int32 MaxShown(ETrackItem Item)
	{
		switch (Item)
		{
		case ETrackItem::Star: return 48;
		case ETrackItem::Pothole:
		case ETrackItem::Barrier: return 16;
		case ETrackItem::Van: return 12;
		case ETrackItem::Pipes: return 6;
		default: return 4;
		}
	}

	/** How many of them, the nearest, get the full model. The others are drawn as a separate group with the simplest one. */
	static constexpr int32 NearShown(ETrackItem Item)
	{
		switch (Item)
		{
		case ETrackItem::Star: return 10;
		case ETrackItem::Pipes: return 2;
		default: return 4;
		}
	}

protected:
	UPROPERTY(EditDefaultsOnly, Category = "Road", meta = (Units = "cm", ClampMin = 500))
	float SegmentLength = 3000.f;

	UPROPERTY(EditDefaultsOnly, Category = "Road", meta = (ClampMin = 3, ClampMax = 16))
	int32 NumSegments = 8;

	/** Repeating pieces that are one segment long: the road itself and the ground beside it. */
	UPROPERTY(EditDefaultsOnly, Category = "Road")
	TArray<TObjectPtr<UStaticMesh>> SegmentMeshes;

	UPROPERTY(EditDefaultsOnly, Category = "Road")
	TArray<FSceneryKind> Scenery;

	/** Heights of the ground mesh in cm, so that scenery stands on it: one row for each step along a segment, from left to right. */
	UPROPERTY(EditDefaultsOnly, Category = "Road")
	TArray<float> GroundHeights;

	UPROPERTY(EditDefaultsOnly, Category = "Road", meta = (Units = "cm", ClampMin = 50))
	float GroundStep = 250.f;

	/** Part of the scenery that is shown on Low, Medium and High. */
	UPROPERTY(EditDefaultsOnly, Category = "Road")
	FVector SceneryDensity = FVector(0.5, 0.8, 1.0);

	// Broken road

	/** Pieces of broken road, laid one after the other along the path of the drills. */
	UPROPERTY(EditDefaultsOnly, Category = "Broken road")
	TArray<TObjectPtr<UStaticMesh>> DamageMeshes;

	UPROPERTY(EditDefaultsOnly, Category = "Broken road", meta = (Units = "cm", ClampMin = 20))
	float DamageSpacing = 100.f;

	/** How far ahead of the machine's middle the drills work. */
	UPROPERTY(EditDefaultsOnly, Category = "Broken road", meta = (Units = "cm"))
	float DrillAhead = 110.f;

	UPROPERTY(EditDefaultsOnly, Category = "Broken road", meta = (ClampMin = 4, ClampMax = 32))
	int32 PiecesOfEachDamageMesh = 8;

	// Things on the road

	UPROPERTY(EditDefaultsOnly, Category = "Items")
	TMap<ETrackItem, TObjectPtr<UStaticMesh>> ItemMeshes;

	/** How many colour variants an item has. The material adds the number of the variant to its row of the palette. */
	UPROPERTY(EditDefaultsOnly, Category = "Items")
	TMap<ETrackItem, int32> ItemVariants;

	/** Height of the middle of stars and bottles above the road. */
	UPROPERTY(EditDefaultsOnly, Category = "Items", meta = (Units = "cm"))
	float CollectibleHeight = 95.f;

	UPROPERTY(EditDefaultsOnly, Category = "Items", meta = (Units = "deg", ClampMin = 0, ClampMax = 180))
	float CollectibleSwing = 42.f;

	UPROPERTY(EditDefaultsOnly, Category = "Items")
	TObjectPtr<UStaticMesh> FinishMesh;

	/** A soft dark disc of 100 cm, drawn under objects on presets without real shadows. */
	UPROPERTY(EditDefaultsOnly, Category = "Items")
	TObjectPtr<UStaticMesh> ShadowMesh;

	// Backdrop: moves along with the machine, so it is never reached.

	UPROPERTY(EditDefaultsOnly, Category = "Backdrop")
	TObjectPtr<UStaticMesh> HillsMesh;

	UPROPERTY(EditDefaultsOnly, Category = "Backdrop")
	TObjectPtr<UStaticMesh> CloudMesh;

	UPROPERTY(EditDefaultsOnly, Category = "Backdrop")
	TArray<FTransform> Clouds;

	UPROPERTY(EditDefaultsOnly, Category = "Backdrop")
	TObjectPtr<UStaticMesh> SkyMesh;

	/** Needs a scalar parameter "Dust", from 0 to 1. */
	UPROPERTY(EditDefaultsOnly, Category = "Backdrop")
	TObjectPtr<UMaterialInterface> SkyMaterial;

	UPROPERTY(EditDefaultsOnly, Category = "Backdrop", meta = (ClampMin = 1))
	float SkyScale = 600.f;

private:
	UInstancedStaticMeshComponent* AddInstances(UStaticMesh* Mesh, int32 Count, bool bShadow, int32 CustomData = 0);
	UStaticMeshComponent* AddBackdrop(UStaticMesh* Mesh);
	void OnRunStateChanged(ERunState State);
	void OnQualityChanged();
	void ResetForRun();
	double GroundHeightAt(double Along, double Side) const;
	void FillSegment(int64 Segment);
	void LayDamage();
	void StartDamage(const FVector2D& Drill);
	void PlaceDamage(const FVector2D& Position, double Slope, double Curve);
	void ShowItems(bool bChanged);
	void ShowVariants(ETrackItem Item) const;

	TWeakObjectPtr<ARoadCrashGameMode> GameMode;

	UPROPERTY(Transient)
	TObjectPtr<USceneComponent> Backdrop;

	UPROPERTY(Transient)
	TArray<TObjectPtr<UInstancedStaticMeshComponent>> SegmentInstances;

	UPROPERTY(Transient)
	TArray<TObjectPtr<UInstancedStaticMeshComponent>> SceneryInstances;

	UPROPERTY(Transient)
	TArray<TObjectPtr<UInstancedStaticMeshComponent>> DamageInstances;

	UPROPERTY(Transient)
	TMap<ETrackItem, TObjectPtr<UInstancedStaticMeshComponent>> NearItems;

	/** Continues where NearItems is full. */
	UPROPERTY(Transient)
	TMap<ETrackItem, TObjectPtr<UInstancedStaticMeshComponent>> FarItems;

	UPROPERTY(Transient)
	TObjectPtr<UInstancedStaticMeshComponent> ShadowInstances;

	UPROPERTY(Transient)
	TObjectPtr<UStaticMeshComponent> Finish;

	UPROPERTY(Transient)
	TObjectPtr<UMaterialInstanceDynamic> Sky;

	TArray<FTransform> Scratch;
	int64 ShownFirst = MIN_int64;
	uint32 ShownRevision = 0;
	int32 Quality = 1;
	bool bBlobShadows = false;
	int32 NextDamage = 0;
	/** Where the drills were in the last frame. */
	FVector2D LastDrill = FVector2D::ZeroVector;
	double NextDamageAt = 0.0;
	/** Sideways position of the path at the last two places of pieces. */
	double DamagePath[2] = {};
	float ShownDust = -1.f;
	int32 ShownShadows = 0;
	int32 ShownRun = -1;
};
