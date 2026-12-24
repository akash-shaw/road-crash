#include "Road/RoadView.h"

#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/GameInstance.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Game/RoadCrashGameMode.h"
#include "Game/RoadCrashSettings.h"
#include "HAL/IConsoleManager.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Player/MachineDefinition.h"
#include "Run/RunBalance.h"

#include UE_INLINE_GENERATED_CPP_BY_NAME(RoadView)

namespace
{
	// Instances are moved with bMarkRenderStateDirty = false throughout. The engine then sends only what changed; with true
	// it would destroy and rebuild the whole component on the render thread every time.

	/** Zero scale draws nothing, and moving an instance costs less than removing it. It stays near the machine to keep bounds small. */
	FTransform HiddenAt(double Distance)
	{
		return FTransform(FQuat::Identity, FVector(Distance, 0.0, 0.0), FVector::ZeroVector);
	}
}

ARoadView::ARoadView()
{
	PrimaryActorTick.bCanEverTick = true;
	SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Root")));
}

UInstancedStaticMeshComponent* ARoadView::AddInstances(UStaticMesh* Mesh, int32 Count, bool bShadow, int32 CustomData)
{
	UInstancedStaticMeshComponent* Component = NewObject<UInstancedStaticMeshComponent>(this);
	Component->SetStaticMesh(Mesh);
	Component->SetMobility(EComponentMobility::Movable);
	Component->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Component->SetGenerateOverlapEvents(false);
	Component->SetCanEverAffectNavigation(false);
	Component->SetCastShadow(bShadow);
	Component->SetupAttachment(RootComponent);
	if (CustomData > 0)
	{
		Component->SetNumCustomDataFloats(CustomData);
	}
	TArray<FTransform> Start;
	Start.Init(HiddenAt(0.0), Count);
	Component->AddInstances(Start, false);
	Component->RegisterComponent();
	return Component;
}

UStaticMeshComponent* ARoadView::AddBackdrop(UStaticMesh* Mesh)
{
	UStaticMeshComponent* Component = NewObject<UStaticMeshComponent>(this);
	Component->SetStaticMesh(Mesh);
	Component->SetMobility(EComponentMobility::Movable);
	Component->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Component->SetCastShadow(false);
	Component->SetupAttachment(Backdrop);
	Component->RegisterComponent();
	return Component;
}

void ARoadView::BeginPlay()
{
	Super::BeginPlay();

	GameMode = GetWorld()->GetAuthGameMode<ARoadCrashGameMode>();
	if (!GameMode.IsValid())
	{
		SetActorTickEnabled(false);
		return;
	}
	AddTickPrerequisiteActor(GameMode.Get());
	GameMode->OnRunStateChanged.AddUObject(this, &ARoadView::OnRunStateChanged);

	Backdrop = NewObject<USceneComponent>(this);
	Backdrop->SetupAttachment(RootComponent);
	Backdrop->RegisterComponent();

	for (UStaticMesh* Mesh : SegmentMeshes)
	{
		SegmentInstances.Add(AddInstances(Mesh, NumSegments, false));
	}
	for (const FSceneryKind& Kind : Scenery)
	{
		SceneryInstances.Add(AddInstances(Kind.Mesh, NumSegments * Kind.PerSegment, true));
	}
	for (UStaticMesh* Mesh : DamageMeshes)
	{
		DamageInstances.Add(AddInstances(Mesh, PiecesOfEachDamageMesh, false, 2));
	}
	for (const TPair<ETrackItem, TObjectPtr<UStaticMesh>>& Pair : ItemMeshes)
	{
		const int32 Variants = ItemVariants.Contains(Pair.Key) ? 1 : 0;
		NearItems.Add(Pair.Key, AddInstances(Pair.Value, NearShown(Pair.Key), Pair.Key != ETrackItem::Pothole, Variants));
		if (MaxShown(Pair.Key) > NearShown(Pair.Key))
		{
			FarItems.Add(Pair.Key, AddInstances(Pair.Value, MaxShown(Pair.Key) - NearShown(Pair.Key), false, Variants));
		}
	}
	if (ShadowMesh)
	{
		int32 Shadows = 1;
		for (int32 Kind = 0; Kind < static_cast<int32>(ETrackItem::Count); ++Kind) { Shadows += MaxShown(static_cast<ETrackItem>(Kind)); }
		ShadowInstances = AddInstances(ShadowMesh, Shadows, false);
	}
	if (FinishMesh)
	{
		Finish = NewObject<UStaticMeshComponent>(this);
		Finish->SetStaticMesh(FinishMesh);
		Finish->SetMobility(EComponentMobility::Movable);
		Finish->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Finish->SetupAttachment(RootComponent);
		Finish->RegisterComponent();
	}
	if (HillsMesh)
	{
		AddBackdrop(HillsMesh);
	}
	if (CloudMesh && Clouds.Num() > 0)
	{
		UInstancedStaticMeshComponent* Component = AddInstances(CloudMesh, 0, false);
		Component->AttachToComponent(Backdrop, FAttachmentTransformRules::SnapToTargetIncludingScale);
		Component->AddInstances(Clouds, false);
	}
	if (SkyMesh && SkyMaterial)
	{
		UStaticMeshComponent* Component = AddBackdrop(SkyMesh);
		Component->SetRelativeScale3D(FVector(SkyScale));
		Sky = UMaterialInstanceDynamic::Create(SkyMaterial, this);
		Component->SetMaterial(0, Sky);
	}
	if (URoadCrashSettings* Settings = GetGameInstance()->GetSubsystem<URoadCrashSettings>())
	{
		Settings->OnChanged.AddUObject(this, &ARoadView::OnQualityChanged);
	}
	OnQualityChanged();
	ResetForRun();
}

void ARoadView::OnQualityChanged()
{
	const URoadCrashSettings* Settings = GetGameInstance()->GetSubsystem<URoadCrashSettings>();
	Quality = Settings ? Settings->GetQuality() : 1;
	const IConsoleVariable* Shadows = IConsoleManager::Get().FindConsoleVariable(TEXT("sg.ShadowQuality"));
	bBlobShadows = Shadows && Shadows->GetInt() == 0;
	if (ShadowInstances)
	{
		ShadowInstances->SetVisibility(bBlobShadows);
	}
	for (UInstancedStaticMeshComponent* Component : SceneryInstances)
	{
		// All instances are drawn again for shadows, however far away they are. Only High can afford that beside the road.
		Component->SetCastShadow(Quality >= 2);
	}
	for (const TPair<ETrackItem, TObjectPtr<UInstancedStaticMeshComponent>>& Pair : NearItems)
	{
		Pair.Value->SetForcedLodModel(Settings ? Settings->GetMeshLod() + 1 : 1);   // 0 would let the engine choose
	}
	for (const TPair<ETrackItem, TObjectPtr<UInstancedStaticMeshComponent>>& Pair : FarItems)
	{
		Pair.Value->SetForcedLodModel(Pair.Value->GetStaticMesh()->GetNumLODs());
		Pair.Value->SetCastShadow(Quality >= 2 && Pair.Key != ETrackItem::Pothole);
	}
	ShownFirst = MIN_int64;
}

void ARoadView::OnRunStateChanged(ERunState State)
{
	if (GameMode->GetRunNumber() != ShownRun)
	{
		ResetForRun();
	}
}

void ARoadView::ResetForRun()
{
	ShownRun = GameMode->GetRunNumber();
	ShownFirst = MIN_int64;
	NextDamage = 0;
	Scratch.Init(HiddenAt(GameMode->GetRun().GetDistance()), PiecesOfEachDamageMesh);
	for (UInstancedStaticMeshComponent* Component : DamageInstances)
	{
		Component->BatchUpdateInstancesTransforms(0, Scratch, false, false, true);
	}
	const FRunSimulation& Run = GameMode->GetRun();
	StartDamage(FVector2D(Run.GetDistance() + DrillAhead, Run.GetOffset()));
	if (Finish)
	{
		Finish->SetVisibility(Run.GetMode() == ERunMode::Level);
		Finish->SetRelativeLocation(FVector(GameMode->GetBalance().LevelLength(), 0.0, 0.0));
	}
	ShowItems(true);
}

void ARoadView::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	const FRunSimulation& Run = GameMode->GetRun();
	Backdrop->SetRelativeLocation(FVector(Run.GetDistance(), 0.0, 0.0));
	if (Sky && !FMath::IsNearlyEqual(Run.GetDust(), ShownDust, 0.002f))
	{
		ShownDust = Run.GetDust();
		Sky->SetScalarParameterValue(TEXT("Dust"), ShownDust);
	}

	const int64 First = FirstSegment(Run.GetDistance(), SegmentLength);
	const bool bNewSegment = First != ShownFirst;
	if (bNewSegment)
	{
		const int64 From = FirstToFill(First, ShownFirst, NumSegments);
		ShownFirst = First;
		for (int64 Segment = From; Segment < First + NumSegments; ++Segment)
		{
			FillSegment(Segment);
		}
	}
	LayDamage();
	if (Run.GetState() != ERunState::Paused)
	{
		ShowItems(bNewSegment || Run.GetTrack().GetRevision() != ShownRevision);
	}
}

double ARoadView::GroundHeightAt(double Along, double Side) const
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

void ARoadView::FillSegment(int64 Segment)
{
	const int32 Slot = SlotOf(Segment, NumSegments);
	const double Start = Segment * static_cast<double>(SegmentLength);
	for (UInstancedStaticMeshComponent* Component : SegmentInstances)
	{
		Component->UpdateInstanceTransform(Slot, FTransform(FVector(Start, 0.0, 0.0)), false, false, true);
	}

	const float Density = static_cast<float>(SceneryDensity[Quality]);
	for (int32 Index = 0; Index < Scenery.Num(); ++Index)
	{
		const FSceneryKind& Kind = Scenery[Index];
		FRandomStream Random(static_cast<int32>(HashCombineFast(GetTypeHash(Segment), GetTypeHash(Index * 7919 + 17))));
		Scratch.Reset();
		for (int32 Place = 0; Place < Kind.PerSegment; ++Place)
		{
			// Every number is drawn even for hidden objects, so that quality removes objects without moving the others.
			const double Side = Place % 2 == 0 ? -1.0 : 1.0;
			const bool bThere = Random.FRand() < Kind.Chance;
			const bool bInQuality = !Kind.bReduceOnLowerQuality || Random.FRand() < Density;
			const double Row = Place / 2;
			const double Rows = FMath::DivideAndRoundUp(Kind.PerSegment, 2);
			const double Along = Kind.bInLine ? (Row + 0.5) / Rows : (Row + Random.FRand()) / Rows;
			const double Across = FMath::Lerp(Kind.Near, Kind.Far, Random.FRand());
			const double Yaw = Kind.bInLine ? 0.0 : Random.FRandRange(-180.f, 180.f);
			const double Scale = Random.FRandRange(Kind.MinScale, Kind.MaxScale);
			Scratch.Add(bThere && bInQuality
				? FTransform(FRotator(0.0, Yaw, 0.0), FVector(Start + Along * SegmentLength, Side * Across, GroundHeightAt(Along * SegmentLength, Side * Across) - 4.0), FVector(Scale))
				: HiddenAt(Start));
		}
		SceneryInstances[Index]->BatchUpdateInstancesTransforms(Slot * Kind.PerSegment, Scratch, false, false, true);
	}
}

void ARoadView::LayDamage()
{
	const FRunSimulation& Run = GameMode->GetRun();
	if (DamageInstances.IsEmpty())
	{
		return;
	}
	const FVector2D Now(Run.GetDistance() + DrillAhead, Run.GetOffset());
	if (FMath::Abs(Now.X - LastDrill.X) > 20.0 * DamageSpacing)
	{
		StartDamage(Now);   // the run jumped
		return;
	}
	for (; NextDamageAt <= Now.X; NextDamageAt += DamageSpacing)
	{
		// A piece is laid when the path on both sides of it is known, which happens while the machine still covers it.
		const double Side = FMath::Lerp(LastDrill.Y, Now.Y, (NextDamageAt - LastDrill.X) / FMath::Max(Now.X - LastDrill.X, UE_KINDA_SMALL_NUMBER));
		PlaceDamage(FVector2D(NextDamageAt - DamageSpacing, DamagePath[1]), 0.5 * (Side - DamagePath[0]), 0.5 * (Side + DamagePath[0]) - DamagePath[1]);
		DamagePath[0] = DamagePath[1];
		DamagePath[1] = Side;
	}
	LastDrill = Now;
}

void ARoadView::StartDamage(const FVector2D& Drill)
{
	LastDrill = Drill;
	NextDamageAt = Drill.X + DamageSpacing;
	DamagePath[0] = DamagePath[1] = Drill.Y;
}

void ARoadView::PlaceDamage(const FVector2D& Position, double Slope, double Curve)
{
	const int32 Kinds = DamageInstances.Num();
	const int32 Kind = NextDamage % Kinds;
	const int32 Round = NextDamage / Kinds;
	const int32 Place = Round % PiecesOfEachDamageMesh;
	// Half of the pieces are turned around, and heights differ slightly, which also stops overlapping pieces flickering.
	const bool bTurned = (Round * 5 + Kind * 3) % 2 != 0;
	const double Height = 0.35 * (NextDamage % 3);
	const UMachineDefinition* Machine = GameMode->GetMachine();
	const FVector Size(1.0, Machine ? Machine->TrackWidth : 1.0, 1.0);
	UInstancedStaticMeshComponent& Component = *DamageInstances[Kind];
	Component.UpdateInstanceTransform(Place, FTransform(FRotator(0.0, bTurned ? 180.0 : 0.0, 0.0), FVector(Position.X, Position.Y, Height), Size), false, false, true);
	// The material bends the piece along the path: sideways = slope * x + curve * x², with x from the middle of the piece.
	const float Bend[] = {static_cast<float>(bTurned ? -Slope : Slope), static_cast<float>(Curve)};
	for (int32 Index = 0; Index < 2; ++Index)
	{
		if (Component.PerInstanceSMCustomData[2 * Place + Index] != Bend[Index])
		{
			Component.SetCustomDataValue(Place, Index, Bend[Index], false);
		}
	}
	NextDamage = (NextDamage + 1) % (Kinds * PiecesOfEachDamageMesh * 2);
}

void ARoadView::ShowItems(bool bChanged)
{
	const FRunSimulation& Run = GameMode->GetRun();
	const TArray<FTrackItem>& Items = Run.GetTrack().GetItems();
	ShownRevision = Run.GetTrack().GetRevision();
	const double Time = GetWorld()->GetTimeSeconds();
	const double End = RoadEnd(Run.GetDistance(), SegmentLength, NumSegments);

	for (const TPair<ETrackItem, TObjectPtr<UInstancedStaticMeshComponent>>& Pair : NearItems)
	{
		const bool bObstacle = IsObstacle(Pair.Key);
		if (bObstacle && !bChanged)
		{
			continue;
		}
		const TObjectPtr<UInstancedStaticMeshComponent>* Far = FarItems.Find(Pair.Key);
		const int32 Near = Pair.Value->GetInstanceCount();
		const int32 Count = Near + (Far ? (*Far)->GetInstanceCount() : 0);
		Scratch.Reset();
		for (const FTrackItem& Item : Items)
		{
			if (Item.Type != Pair.Key || Item.Distance >= End || Scratch.Num() == Count)
			{
				continue;
			}
			if (bObstacle)
			{
				Scratch.Add(FTransform(FVector(Item.Distance, Item.Offset, 0.0)));
			}
			else
			{
				// They swing instead of turning all the way round, because a star seen from its edge is hard to notice.
				// Neighbours are slightly out of step, which makes a line of stars ripple.
				const double Phase = Item.Distance * 0.0016;
				Scratch.Add(FTransform(FRotator(0.0, CollectibleSwing * FMath::Sin(Time * 3.2 + Phase), 0.0),
					FVector(Item.Distance, Item.Offset, CollectibleHeight + 9.0 * FMath::Sin(Time * 4.0 + Phase))));
			}
		}
		while (Scratch.Num() < Count)
		{
			Scratch.Add(HiddenAt(Run.GetDistance()));
		}
		// Rows are in order of distance, so the nearest things come first, give or take one line of stars.
		const TArrayView<const FTransform> Placed(Scratch);
		Pair.Value->BatchUpdateInstancesTransforms(0, Placed.Left(Near), false, false, true);
		if (Far)
		{
			(*Far)->BatchUpdateInstancesTransforms(0, Placed.RightChop(Near), false, false, true);
		}
		if (bChanged && ItemVariants.Contains(Pair.Key))
		{
			ShowVariants(Pair.Key);
		}
	}

	if (!bBlobShadows || !ShadowInstances)
	{
		return;
	}
	Scratch.Reset();
	Scratch.Add(FTransform(FQuat::Identity, FVector(Run.GetDistance(), Run.GetOffset(), 1.8), FVector(3.6, 2.6, 1.0)));
	for (const FTrackItem& Item : Items)
	{
		if (Item.Type == ETrackItem::Pothole || Item.Distance >= End || Scratch.Num() == ShadowInstances->GetInstanceCount())
		{
			continue;
		}
		FVector Size(0.9, 0.9, 1.0);
		if (IsObstacle(Item.Type))
		{
			const FObstacleBalance& Obstacle = GameMode->GetBalance().GetObstacle(Item.Type);
			Size = FVector(Obstacle.HalfLength * 0.026, Obstacle.HalfWidth * 0.026, 1.0);
		}
		Scratch.Add(FTransform(FQuat::Identity, FVector(Item.Distance, Item.Offset, 1.6), Size));
	}
	const int32 Used = Scratch.Num();
	while (Scratch.Num() < ShownShadows)
	{
		Scratch.Add(HiddenAt(Run.GetDistance()));
	}
	ShownShadows = Used;
	ShadowInstances->BatchUpdateInstancesTransforms(0, Scratch, false, false, true);
}

void ARoadView::ShowVariants(ETrackItem Item) const
{
	// The same order as in ShowItems. The variant comes from the item's number, so it never changes while it is in view.
	const FRunSimulation& Run = GameMode->GetRun();
	const double End = RoadEnd(Run.GetDistance(), SegmentLength, NumSegments);
	const int32 Near = NearShown(Item);
	int32 Index = 0;
	for (const FTrackItem& Shown : Run.GetTrack().GetItems())
	{
		if (Shown.Type != Item || Shown.Distance >= End || Index >= MaxShown(Item))
		{
			continue;
		}
		const float Variant = static_cast<float>(GetTypeHash(Shown.Id * 7919) % FMath::Max(1, ItemVariants[Item]));
		UInstancedStaticMeshComponent& Component = *(Index < Near ? NearItems : FarItems)[Item];
		const int32 Place = Index < Near ? Index : Index - Near;
		if (Component.PerInstanceSMCustomData[Place] != Variant)
		{
			Component.SetCustomDataValue(Place, 0, Variant, false);
		}
		++Index;
	}
}
