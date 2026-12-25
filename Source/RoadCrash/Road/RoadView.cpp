#include "Road/RoadView.h"

#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/GameInstance.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Game/RoadCrashGameMode.h"
#include "Game/RoadCrashSettings.h"
#include "HAL/IConsoleManager.h"
#include "Player/MachineDefinition.h"
#include "Progress/Campaign.h"
#include "Road/EnvironmentDefinition.h"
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
	Hills = NewObject<UStaticMeshComponent>(this);
	Hills->SetMobility(EComponentMobility::Movable);
	Hills->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Hills->SetCastShadow(false);
	Hills->SetupAttachment(RootComponent);
	Hills->RegisterComponent();
	Used.SetNum(NumSegments);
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
	for (const TPair<ETrackItem, TObjectPtr<UInstancedStaticMeshComponent>>& Pair : NearItems)
	{
		Pair.Value->SetForcedLodModel(Settings ? Settings->GetMeshLod() + 1 : 1);   // 0 would let the engine choose
	}
	for (const TPair<ETrackItem, TObjectPtr<UInstancedStaticMeshComponent>>& Pair : FarItems)
	{
		Pair.Value->SetForcedLodModel(Pair.Value->GetStaticMesh()->GetNumLODs());
		Pair.Value->SetCastShadow(Quality >= 2 && Pair.Key != ETrackItem::Pothole);
	}
	if (ShownRun >= 0 && Quality != PreparedQuality)
	{
		PrepareRoadside();
	}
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
	PrepareRoadside();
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
	Hills->SetRelativeLocation(FVector(Run.GetDistance(), 0.0, 0.0));
	const bool bNewSegment = FirstSegment(Run.GetDistance(), SegmentLength) != ShownFirst;
	MoveSegments();
	LayDamage();
	if (Run.GetState() != ERunState::Paused)
	{
		ShowItems(bNewSegment || Run.GetTrack().GetRevision() != ShownRevision);
	}
}

void ARoadView::PrepareRoadside()
{
	ShownFirst = MIN_int64;
	NextFar = MIN_int64;
	for (int32 Slot = 0; Slot < Used.Num(); ++Slot)
	{
		EmptySegment(Slot);
	}
	const UEnvironmentDefinition* Wanted = GameMode->GetEnvironment();
	if (!Wanted)
	{
		return;
	}
	TArray<int32> NewOrder = Wanted->Resolve(GameMode->GetRoadside());
	if (Wanted == Environment && NewOrder == Order && Quality == PreparedQuality)
	{
		return;
	}
	if (Wanted != Environment)
	{
		for (const TArray<TObjectPtr<UInstancedStaticMeshComponent>>* List : {&NearScenery, &FarScenery})
		{
			for (UInstancedStaticMeshComponent* Component : *List) { Component->DestroyComponent(); }
		}
		NearScenery.Reset();
		FarScenery.Reset();
		Environment = Wanted;
		TArray<TObjectPtr<UStaticMesh>> All(Environment->Meshes);
		All.Append(Environment->Roads);
		for (UStaticMesh* Mesh : All)
		{
			NearScenery.Add(AddInstances(Mesh, 0, false));
			FarScenery.Add(AddInstances(Mesh, 0, false));
			FarScenery.Last()->SetForcedLodModel(Mesh->GetNumLODs());
		}
		Hills->SetStaticMesh(Environment->Hills);
	}
	Order = MoveTemp(NewOrder);
	PreparedQuality = Quality;

	TArray<UEnvironmentDefinition::FNeed> Needs = Environment->CountNeeds(Order, NearSegments, NumSegments, Quality);
	for (int32 Kind = 0; Kind < Environment->Roads.Num(); ++Kind)
	{
		UEnvironmentDefinition::FNeed& Most = Needs.AddDefaulted_GetRef();
		for (int32 First = 0; First < 5; ++First)
		{
			UEnvironmentDefinition::FNeed Now;
			for (int32 Offset = 0; Offset < NumSegments; ++Offset)
			{
				(Offset < NearSegments ? Now.Near : Now.Far) += RoadKind(First + Offset, Environment->Roads.Num()) == Kind;
			}
			Most.Near = FMath::Max(Most.Near, Now.Near);
			Most.Far = FMath::Max(Most.Far, Now.Far);
		}
	}
	FreeNear.SetNum(Needs.Num());
	FreeFar.SetNum(Needs.Num());
	for (int32 Index = 0; Index < Needs.Num(); ++Index)
	{
		auto Resize = [this](UInstancedStaticMeshComponent& Component, int32 Count, TArray<int32>& Free, bool bShadow)
		{
			if (Component.GetInstanceCount() != Count)
			{
				Component.ClearInstances();
				Scratch.Init(HiddenAt(0.0), Count);
				Component.AddInstances(Scratch, false);
			}
			Component.SetCastShadow(bShadow);
			Free.Reset();
			for (int32 Instance = Count - 1; Instance >= 0; --Instance) { Free.Add(Instance); }
		};
		// Shadows draw an object once more. Beside the road only High can afford that, and only for what is near.
		const bool bLand = Index >= Environment->Meshes.Num() || Order.ContainsByPredicate([this, Index](int32 Section) { return Environment->Sections[Section].Ground == Index; });
		Resize(*NearScenery[Index], Needs[Index].Near, FreeNear[Index], Quality >= 2 && !bLand);
		Resize(*FarScenery[Index], Needs[Index].Far, FreeFar[Index], false);
		NearScenery[Index]->SetForcedLodModel(Quality == 0 && !bLand ? FMath::Min(2, NearScenery[Index]->GetStaticMesh()->GetNumLODs()) : 1);
	}
}

void ARoadView::MoveSegments()
{
	if (!Environment || Order.IsEmpty())
	{
		return;
	}
	if (NextFar != MIN_int64)
	{
		FillSegment(NextFar, false);
		NextFar = MIN_int64;
	}
	const int64 First = FirstSegment(GameMode->GetRun().GetDistance(), SegmentLength);
	if (First == ShownFirst)
	{
		return;
	}
	if (First == ShownFirst + 1)
	{
		// The one left behind first, then the one that comes near. Only then are there enough free instances for a new one,
		// which is so far away that nobody sees it arrive a frame late.
		EmptySegment(SlotOf(ShownFirst, NumSegments));
		FillSegment(First + NearSegments - 1, true);
		NextFar = First + NumSegments - 1;
	}
	else
	{
		for (int32 Slot = 0; Slot < NumSegments; ++Slot) { EmptySegment(Slot); }
		for (int64 Segment = First; Segment < First + NumSegments; ++Segment) { FillSegment(Segment, Segment < First + NearSegments); }
	}
	ShownFirst = First;
}

void ARoadView::EmptySegment(int32 Slot)
{
	const FTransform Hidden = HiddenAt(GameMode->GetRun().GetDistance());
	for (const FUsed& Item : Used[Slot])
	{
		(Item.bNear ? NearScenery : FarScenery)[Item.Mesh]->UpdateInstanceTransform(Item.Instance, Hidden, false, false, true);
		(Item.bNear ? FreeNear : FreeFar)[Item.Mesh].Add(Item.Instance);
	}
	Used[Slot].Reset();
}

void ARoadView::FillSegment(int64 Segment, bool bNear)
{
	const int32 Slot = SlotOf(Segment, NumSegments);
	EmptySegment(Slot);
	const double Start = Segment * static_cast<double>(SegmentLength);
	const FRoadsideSection& Section = Environment->Sections[Order[SlotOf(Segment, Order.Num())]];
	FRandomStream Random(static_cast<int32>(HashCombineFast(GetTypeHash(Segment), 7919u)));
	auto Place = [this, Slot, bNear](int32 Mesh, const FTransform& Transform)
	{
		TArray<int32>& Free = (bNear ? FreeNear : FreeFar)[Mesh];
		if (!Free.IsEmpty())
		{
			const int32 Instance = Free.Pop(EAllowShrinking::No);
			(bNear ? NearScenery : FarScenery)[Mesh]->UpdateInstanceTransform(Instance, Transform, false, false, true);
			Used[Slot].Add({Mesh, Instance, bNear});
		}
	};
	Place(Environment->Meshes.Num() + RoadKind(Segment, Environment->Roads.Num()), FTransform(FVector(Start, 0.0, 0.0)));
	Place(Section.Ground, FTransform(FVector(Start, 0.0, 0.0)));

	for (const FSceneryPlace& Item : Section.Places)
	{
		// Every number is drawn also for hidden objects, so that quality removes objects without moving the others.
		const double Along = Item.At.X + Item.Vary * Random.FRandRange(-1.f, 1.f);
		const double Across = Item.At.Y + Item.Vary * Random.FRandRange(-1.f, 1.f);
		const double Turn = Random.FRandRange(-180.f, 180.f);
		const double Size = Item.Scale * (Item.Vary > 0.f ? Random.FRandRange(0.88f, 1.14f) : 1.f);
		if (Item.Preset <= Quality)
		{
			Place(Item.Mesh, FTransform(FRotator(0.0, Item.bAnyYaw ? Turn : Item.Yaw, 0.0),
				FVector(Start + Along, Across, Environment->GroundHeightAt(Along, Across, SegmentLength) + Item.Lift - 3.0), FVector(Size)));
		}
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
		// Each piece is one part of a smooth curve (a quadratic B-spline), so that neighbours meet at the same place and in the same direction.
		const double Curve = 0.5 * (Side + DamagePath[0]) - DamagePath[1];
		PlaceDamage(FVector2D(NextDamageAt - DamageSpacing, DamagePath[1] + 0.25 * Curve), 0.5 * (Side - DamagePath[0]), Curve);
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
	const int32 Shown = Scratch.Num();
	while (Scratch.Num() < ShownShadows)
	{
		Scratch.Add(HiddenAt(Run.GetDistance()));
	}
	ShownShadows = Shown;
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
