#pragma once

#include "GameFramework/Actor.h"
#include "Run/RunTypes.h"
#include "RoadView.generated.h"

class ARoadCrashGameMode;
struct FTrackItem;
class UInstancedStaticMeshComponent;
class UMaterialInstanceDynamic;
class UEnvironmentDefinition;
class UStaticMesh;
class UStaticMeshComponent;
struct FJourney;

/**
 * The meshes of one environment, ready to be placed beside the road. A journey needs two of them near a change: the old one
 * behind the machine and the new one ahead. The new one is made a little in each frame, and the old one goes the same way.
 */
USTRUCT()
struct FScenerySet
{
	GENERATED_BODY()

	UPROPERTY(Transient)
	TObjectPtr<const UEnvironmentDefinition> Environment;

	/** One for each mesh of the environment, then one for each kind of road. The same number for the near and the far segments. */
	UPROPERTY(Transient)
	TArray<TObjectPtr<UInstancedStaticMeshComponent>> Near;

	UPROPERTY(Transient)
	TArray<TObjectPtr<UInstancedStaticMeshComponent>> Far;

	/** Free instances of each mesh. */
	TArray<TArray<int32>> FreeNear;
	TArray<TArray<int32>> FreeFar;
	/** Sections of the roadside in their order. */
	TArray<int32> Order;
	int32 Quality = -1;
	/** So many meshes have the instances they need. */
	int32 Ready = 0;
};

/**
 * Draws the road, the roadside, the broken track behind the drills, and everything standing on the road.
 *
 * It keeps a fixed number of segments. When the machine leaves one behind, that segment moves to the front and gets the
 * next section of the roadside. Each kind of mesh is two instanced components: one for the nearest segments with the full
 * model, one for the others with the simplest. How many instances they need is counted before the run, so a long run
 * creates no actors, components or instances. Unused instances have zero scale.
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
	static constexpr int32 SlotOf(int64 Segment, int32 NumSegments) { return static_cast<int32>(((Segment % NumSegments) + NumSegments) % NumSegments); }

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
		case ETrackItem::Barrier: return 20;
		case ETrackItem::Van: return 18;
		case ETrackItem::Pipes: return 8;
		case ETrackItem::Water: return 4;
		default: return 2;
		}
	}

	/** How many of them, the nearest, get the full model. The others are drawn as a separate group with the simplest one. */
	static constexpr int32 NearShown(ETrackItem Item)
	{
		switch (Item)
		{
		case ETrackItem::Star: return 10;
		case ETrackItem::Pipes: return 2;
		default: return FMath::Min(4, MaxShown(Item));
		}
	}

	/** Which kind of road a segment gets. Mostly the usual one, because marks of wear would be noticed if they came often. */
	static constexpr int32 RoadKind(int64 Segment, int32 Kinds)
	{
		const int32 Place = SlotOf(Segment, 5);
		return Place == 1 && Kinds > 1 ? 1 : Place == 3 && Kinds > 2 ? 2 : 0;
	}

	/** Segments with the full models of scenery, counted from the one behind the machine. */
	static constexpr int32 NearSegments = 3;

protected:
	UPROPERTY(EditDefaultsOnly, Category = "Road", meta = (Units = "cm", ClampMin = 500))
	float SegmentLength = 3000.f;

	UPROPERTY(EditDefaultsOnly, Category = "Road", meta = (ClampMin = 3, ClampMax = 16))
	int32 NumSegments = 8;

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

	/** Stands over the road where a journey changes its environment. 60 m long, with its middle at the change. */
	UPROPERTY(EditDefaultsOnly, Category = "Road")
	TObjectPtr<UStaticMesh> TunnelMesh;

	/** Upright plane of 100 cm at the end of the tunnel, with the scalar Glare and the vector Color. */
	UPROPERTY(EditDefaultsOnly, Category = "Road")
	TObjectPtr<UStaticMesh> GlareMesh;

	UPROPERTY(EditDefaultsOnly, Category = "Road")
	FVector2D GlareSize = FVector2D(1120.0, 860.0);

private:
	UInstancedStaticMeshComponent* AddInstances(UStaticMesh* Mesh, int32 Count, bool bShadow, int32 CustomData = 0);
	void OnRunStateChanged(ERunState State);
	void OnQualityChanged();
	void ResetForRun();
	/** Makes sure that every mesh of the roadside has as many instances as this run can need. */
	void PrepareRoadside();
	/** Gets at most so many more meshes ready. Returns true when all are. */
	bool PrepareSet(FScenerySet& Set, const UEnvironmentDefinition& Wanted, TArray<int32>&& Order, int32 AtMost);
	/** Destroys the components of at most so many meshes. */
	void ClearSet(FScenerySet& Set, int32 AtMost);
	/** On a journey: makes the next environment ready, and takes it over when the game mode has. */
	void Travel();
	/** Obstacles and broken road in the look of the environment around the machine. */
	void ShowLook();
	void FillSegment(int64 Segment, bool bNear);
	void EmptySegment(int32 Slot);
	void MoveSegments();
	void LayDamage();
	void StartDamage(const FVector2D& Drill);
	void PlaceDamage(const FVector2D& Position, double Slope, double Curve);
	void ShowItems(bool bChanged);
	void ShowVariants(ETrackItem Item) const;
	/** Obstacles that stand beyond the next change, in the look of the next environment. */
	void ShowNextItems();
	/** The obstacle belongs to the environment that comes next, and is drawn by ShowNextItems. */
	bool IsBeyond(const FTrackItem& Item) const;
	UStaticMesh* MeshOf(ETrackItem Item, const UEnvironmentDefinition* Environment) const;
	TArray<TObjectPtr<UInstancedStaticMeshComponent>>& Damage() { return bOtherDamage ? OtherDamage : DamageInstances; }

	TWeakObjectPtr<ARoadCrashGameMode> GameMode;

	UPROPERTY(Transient)
	TObjectPtr<UStaticMeshComponent> Hills;

	/** Sets[Current] belongs to the environment around the machine. */
	UPROPERTY(Transient)
	FScenerySet Sets[2];
	int32 Current = 0;

	struct FUsed { int32 Set = 0; int32 Mesh = 0; int32 Instance = 0; bool bNear = false; };
	/** What stands in each segment, by SlotOf. */
	TArray<TArray<FUsed>> Used;
	/** Meshes of the next environment made in one frame, and of the last one removed. */
	static constexpr int32 MeshesInOneFrame = 2;
	/** This segment is filled in the next frame, so that the work of one frame stays small. */
	int64 NextFar = MIN_int64;

	UPROPERTY(Transient)
	TArray<TObjectPtr<UInstancedStaticMeshComponent>> DamageInstances;

	/** The same again. A journey changes from one to the other, so that the track behind the machine keeps its look. */
	UPROPERTY(Transient)
	TArray<TObjectPtr<UInstancedStaticMeshComponent>> OtherDamage;
	bool bOtherDamage = false;

	/** Obstacles beyond the next change. Made for the first journey. */
	UPROPERTY(Transient)
	TMap<ETrackItem, TObjectPtr<UInstancedStaticMeshComponent>> NextItems;
	/** From here on items are drawn by NextItems, in cm. */
	double BeyondFrom = TNumericLimits<double>::Max();

	UPROPERTY(Transient)
	TObjectPtr<UStaticMeshComponent> Glare;

	UPROPERTY(Transient)
	TObjectPtr<UMaterialInstanceDynamic> GlarePaint;
	float ShownGlare = -1.f;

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
	TObjectPtr<UStaticMeshComponent> Tunnel;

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
	int32 ShownShadows = 0;
	int32 ShownRun = -1;
};
