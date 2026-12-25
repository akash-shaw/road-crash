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
#include "Progress/Campaign.h"
#include "Road/EnvironmentDefinition.h"
#include "Road/Journey.h"
#include "Road/WeatherDefinition.h"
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
		OtherDamage.Add(AddInstances(Mesh, PiecesOfEachDamageMesh, false, 2));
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
	auto AddMesh = [this](UStaticMesh* Mesh, bool bShadow)
	{
		UStaticMeshComponent* Component = NewObject<UStaticMeshComponent>(this);
		Component->SetStaticMesh(Mesh);
		Component->SetMobility(EComponentMobility::Movable);
		Component->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Component->SetCastShadow(bShadow);
		Component->SetupAttachment(RootComponent);
		Component->RegisterComponent();
		return Component;
	};
	Finish = FinishMesh ? AddMesh(FinishMesh, true) : nullptr;
	Tunnel = TunnelMesh ? AddMesh(TunnelMesh, false) : nullptr;
	if (GlareMesh)
	{
		Glare = AddMesh(GlareMesh, false);
		Glare->SetVisibility(false);
		Glare->SetRelativeScale3D(FVector(0.01 * GlareSize.Y, 0.01 * GlareSize.X, 1.0));
		Glare->SetRelativeRotation(FRotator(90.0, 0.0, 0.0));
		GlarePaint = Glare->CreateDynamicMaterialInstance(0);
	}
	Hills = AddMesh(nullptr, false);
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
	if (ShownRun >= 0 && Quality != Sets[Current].Quality)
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
	for (const TArray<TObjectPtr<UInstancedStaticMeshComponent>>* Both : {&DamageInstances, &OtherDamage})
	{
		for (UInstancedStaticMeshComponent* Component : *Both)
		{
			Component->BatchUpdateInstancesTransforms(0, Scratch, false, false, true);
		}
	}
	bOtherDamage = false;
	if (GameMode->GetJourney().IsOn() && NextItems.IsEmpty())
	{
		for (const TPair<ETrackItem, TObjectPtr<UStaticMesh>>& Pair : ItemMeshes)
		{
			if (IsObstacle(Pair.Key)) { NextItems.Add(Pair.Key, AddInstances(Pair.Value, MaxShown(Pair.Key), false, ItemVariants.Contains(Pair.Key) ? 1 : 0)); }
		}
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
	if (IsHidden() != GameMode->IsShowcase()) { SetActorHiddenInGame(!IsHidden()); }
	const FRunSimulation& Run = GameMode->GetRun();
	Hills->SetRelativeLocation(FVector(Run.GetDistance(), 0.0, 0.0));
	Travel();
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
	if (Sets[1 - Current].Environment == Wanted)
	{
		Current = 1 - Current;   // a journey has just made it
	}
	ClearSet(Sets[1 - Current], MAX_int32);
	PrepareSet(Sets[Current], *Wanted, Wanted->Resolve(GameMode->GetRoadside()), MAX_int32);
	ShowLook();
}

bool ARoadView::PrepareSet(FScenerySet& Set, const UEnvironmentDefinition& Wanted, TArray<int32>&& Order, int32 AtMost)
{
	const int32 NumMeshes = Wanted.Meshes.Num() + Wanted.Roads.Num();
	if (&Wanted != Set.Environment)
	{
		ClearSet(Set, MAX_int32);
		Set.Environment = &Wanted;
		Set.Ready = 0;
	}
	else if (Order == Set.Order && Quality == Set.Quality)
	{
		if (Set.Ready == NumMeshes) { return true; }
	}
	else
	{
		Set.Ready = 0;
	}
	Set.Order = MoveTemp(Order);
	Set.Quality = Quality;

	TArray<UEnvironmentDefinition::FNeed> Needs = Wanted.CountNeeds(Set.Order, NearSegments, NumSegments, Quality);
	for (int32 Kind = 0; Kind < Wanted.Roads.Num(); ++Kind)
	{
		UEnvironmentDefinition::FNeed& Most = Needs.AddDefaulted_GetRef();
		for (int32 First = 0; First < 5; ++First)
		{
			UEnvironmentDefinition::FNeed Now;
			for (int32 Offset = 0; Offset < NumSegments; ++Offset)
			{
				(Offset < NearSegments ? Now.Near : Now.Far) += RoadKind(First + Offset, Wanted.Roads.Num()) == Kind;
			}
			Most.Near = FMath::Max(Most.Near, Now.Near);
			Most.Far = FMath::Max(Most.Far, Now.Far);
		}
	}
	Set.FreeNear.SetNum(NumMeshes);
	Set.FreeFar.SetNum(NumMeshes);
	for (int32 Done = 0; Set.Ready < NumMeshes && Done < AtMost; ++Done, ++Set.Ready)
	{
		const int32 Index = Set.Ready;
		const bool bRoad = Index >= Wanted.Meshes.Num();
		UStaticMesh* Mesh = bRoad ? Wanted.Roads[Index - Wanted.Meshes.Num()] : Wanted.Meshes[Index];
		if (!Set.Near.IsValidIndex(Index))
		{
			Set.Near.Add(AddInstances(Mesh, 0, false));
			Set.Far.Add(AddInstances(Mesh, 0, false));
			Set.Far.Last()->SetForcedLodModel(Mesh->GetNumLODs());
		}
		auto Resize = [this](UInstancedStaticMeshComponent& Component, int32 Count, TArray<int32>& Free, bool bShadow)
		{
			if (Component.GetInstanceCount() != Count)
			{
				Component.ClearInstances();
				Scratch.Init(HiddenAt(GameMode->GetRun().GetDistance()), Count);
				Component.AddInstances(Scratch, false);
			}
			Component.SetCastShadow(bShadow);
			Free.Reset();
			for (int32 Instance = Count - 1; Instance >= 0; --Instance) { Free.Add(Instance); }
		};
		// Shadows draw an object once more. Beside the road only High can afford that, and only for what is near.
		const bool bLand = bRoad || Set.Order.ContainsByPredicate([&Wanted, Index](int32 Section) { return Wanted.Sections[Section].Ground == Index; });
		Resize(*Set.Near[Index], Needs[Index].Near, Set.FreeNear[Index], Quality >= 2 && !bLand);
		Resize(*Set.Far[Index], Needs[Index].Far, Set.FreeFar[Index], false);
		Set.Near[Index]->SetForcedLodModel(Quality == 0 && !bLand ? FMath::Min(2, Mesh->GetNumLODs()) : 1);
	}
	return Set.Ready == NumMeshes;
}

void ARoadView::ClearSet(FScenerySet& Set, int32 AtMost)
{
	for (int32 Done = 0; !Set.Near.IsEmpty() && Done < AtMost; ++Done)
	{
		Set.Near.Pop()->DestroyComponent();
		Set.Far.Pop()->DestroyComponent();
	}
	Set.Ready = FMath::Min(Set.Ready, Set.Near.Num());   // what is gone must be made again if this set is wanted after all
	if (Set.Near.IsEmpty())
	{
		if (Set.Environment && GameMode.IsValid()) { GameMode->CleanSoon(); }
		Set = FScenerySet();
	}
}

void ARoadView::Travel()
{
	if (Tunnel)
	{
		const double Change = GameMode->GetJourney().NearestChange(GameMode->GetRun().GetDistance());
		Tunnel->SetVisibility(GameMode->GetJourney().IsOn());
		Tunnel->SetRelativeLocation(FVector(Change, 0.0, 0.0));
		const float Bright = GameMode->GetJourney().Glare(GameMode->GetRun().GetDistance());
		if (Glare && GlarePaint)
		{
			Glare->SetVisibility(Bright > 0.f && GameMode->GetJourney().IsOn());
			Glare->SetRelativeLocation(FVector(Change + FJourney::HalfTunnel - 120.0, 0.0, 0.5 * GlareSize.Y));
			if (Bright != ShownGlare)
			{
				ShownGlare = Bright;
				GlarePaint->SetScalarParameterValue(TEXT("Glare"), Bright);
				const UWeatherDefinition* Weather = GameMode->GetWeather();
				if (Weather) { GlarePaint->SetVectorParameterValue(TEXT("Color"), Weather->Horizon * 1.35f + FLinearColor(0.06f, 0.06f, 0.06f)); }
			}
		}
	}
	const UEnvironmentDefinition* Now = GameMode->GetEnvironment();
	const UEnvironmentDefinition* Next = GameMode->GetNextEnvironment();
	FScenerySet* Other = &Sets[1 - Current];
	if (Now && Now != Sets[Current].Environment)
	{
		if (Now != Other->Environment)
		{
			PrepareRoadside();
			return;
		}
		Current = 1 - Current;
		bOtherDamage = !bOtherDamage;      // pieces laid from now on look like the new road
		Scratch.Init(HiddenAt(GameMode->GetRun().GetDistance()), PiecesOfEachDamageMesh);
		for (UInstancedStaticMeshComponent* Component : Damage()) { Component->BatchUpdateInstancesTransforms(0, Scratch, false, false, true); }
		ShowLook();
		ShownRevision = MAX_uint32;        // obstacles that were beyond the change are drawn as the others from now on
		Other = &Sets[1 - Current];
	}
	if (Next && (!Other->Environment || Other->Environment == Next))
	{
		// Everything at once if its road is already in view, which only happens when loading took very long.
		const bool bLate = GameMode->GetJourney().NextChange() - GameMode->GetRun().GetDistance() < FJourney::NeededAhead;
		if (Other->Environment != Next || Other->Quality != Quality || Other->Ready < Next->Meshes.Num() + Next->Roads.Num())
		{
			PrepareSet(*Other, *Next, Next->Resolve(Next->EndlessRoadside), bLate ? MAX_int32 : MeshesInOneFrame);
		}
	}
	else if (Other->Environment && !Used.ContainsByPredicate([this](const TArray<FUsed>& Segment) { return Segment.ContainsByPredicate([this](const FUsed& Item) { return Item.Set != Current; }); }))
	{
		ClearSet(*Other, MeshesInOneFrame);
	}
}

void ARoadView::ShowLook()
{
	const UEnvironmentDefinition* Environment = Sets[Current].Environment;
	if (!Environment)
	{
		return;
	}
	Hills->SetStaticMesh(Environment->Hills);
	for (int32 Kind = 0; Kind < DamageInstances.Num(); ++Kind)
	{
		Damage()[Kind]->SetStaticMesh(Environment->DamageMeshes.IsEmpty() ? DamageMeshes[Kind] : Environment->DamageMeshes[Kind % Environment->DamageMeshes.Num()]);
	}
	for (const TMap<ETrackItem, TObjectPtr<UInstancedStaticMeshComponent>>* Group : {&NearItems, &FarItems})
	{
		for (const TPair<ETrackItem, TObjectPtr<UInstancedStaticMeshComponent>>& Pair : *Group)
		{
			Pair.Value->SetStaticMesh(MeshOf(Pair.Key, Environment));
			if (Group == &FarItems) { Pair.Value->SetForcedLodModel(Pair.Value->GetStaticMesh()->GetNumLODs()); }
		}
	}
}

UStaticMesh* ARoadView::MeshOf(ETrackItem Item, const UEnvironmentDefinition* Environment) const
{
	const TObjectPtr<UStaticMesh>* Own = Environment ? Environment->Items.Find(Item) : nullptr;
	return Own ? *Own : ItemMeshes[Item];
}

bool ARoadView::IsBeyond(const FTrackItem& Item) const
{
	return Item.Distance >= BeyondFrom && IsObstacle(Item.Type) && NextItems.Contains(Item.Type);
}

void ARoadView::ShowNextItems()
{
	const FRunSimulation& Run = GameMode->GetRun();
	const double End = RoadEnd(Run.GetDistance(), SegmentLength, NumSegments);
	for (const TPair<ETrackItem, TObjectPtr<UInstancedStaticMeshComponent>>& Pair : NextItems)
	{
		UInstancedStaticMeshComponent& Component = *Pair.Value;
		const bool bAny = BeyondFrom < End;
		if (!bAny && !Component.IsVisible()) { continue; }
		Component.SetVisibility(bAny);
		if (!bAny) { continue; }
		UStaticMesh* Mesh = MeshOf(Pair.Key, Sets[1 - Current].Environment);
		if (Component.GetStaticMesh() != Mesh)
		{
			Component.SetStaticMesh(Mesh);
			Component.SetForcedLodModel(Mesh->GetNumLODs());
		}
		Scratch.Reset();
		for (const FTrackItem& Item : Run.GetTrack().GetItems())
		{
			if (Item.Type != Pair.Key || Item.Distance >= End || !IsBeyond(Item) || Scratch.Num() == Component.GetInstanceCount()) { continue; }
			if (const int32* Variants = ItemVariants.Find(Pair.Key)) { Component.SetCustomDataValue(Scratch.Num(), 0, static_cast<float>(GetTypeHash(Item.Id * 7919) % FMath::Max(1, *Variants)), false); }
			Scratch.Add(FTransform(FVector(Item.Distance, Item.Offset, 0.0)));
		}
		while (Scratch.Num() < Component.GetInstanceCount()) { Scratch.Add(HiddenAt(Run.GetDistance())); }
		Component.BatchUpdateInstancesTransforms(0, Scratch, false, false, true);
	}
}

void ARoadView::MoveSegments()
{
	if (!Sets[Current].Environment || Sets[Current].Order.IsEmpty())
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
		FScenerySet& Set = Sets[Item.Set];
		(Item.bNear ? Set.Near : Set.Far)[Item.Mesh]->UpdateInstanceTransform(Item.Instance, Hidden, false, false, true);
		(Item.bNear ? Set.FreeNear : Set.FreeFar)[Item.Mesh].Add(Item.Instance);
	}
	Used[Slot].Reset();
}

void ARoadView::FillSegment(int64 Segment, bool bNear)
{
	const int32 Slot = SlotOf(Segment, NumSegments);
	EmptySegment(Slot);
	const double Start = Segment * static_cast<double>(SegmentLength);
	// Segments beyond the next change belong to the environment that comes next.
	const FJourney& Journey = GameMode->GetJourney();
	const bool bNext = Journey.StageAt(Start + 1.0) > Journey.Stage && Sets[1 - Current].Environment && Sets[1 - Current].Ready > 0;
	const int32 SetIndex = bNext ? 1 - Current : Current;
	FScenerySet& Set = Sets[SetIndex];
	const UEnvironmentDefinition* Environment = Set.Environment;
	const FRoadsideSection& Section = Environment->Sections[Set.Order[SlotOf(Segment, Set.Order.Num())]];
	FRandomStream Random(static_cast<int32>(HashCombineFast(GetTypeHash(Segment), 7919u)));
	auto Place = [this, &Set, SetIndex, Slot, bNear](int32 Mesh, const FTransform& Transform)
	{
		TArray<int32>& Free = (bNear ? Set.FreeNear : Set.FreeFar)[Mesh];
		if (!Free.IsEmpty())
		{
			const int32 Instance = Free.Pop(EAllowShrinking::No);
			(bNear ? Set.Near : Set.Far)[Mesh]->UpdateInstanceTransform(Instance, Transform, false, false, true);
			Used[Slot].Add({SetIndex, Mesh, Instance, bNear});
		}
	};
	Place(Environment->Meshes.Num() + RoadKind(Segment, Environment->Roads.Num()), FTransform(FVector(Start, 0.0, 0.0)));
	Place(Section.Ground, FTransform(FVector(Start, 0.0, 0.0)));

	if (Journey.IsInTunnel(Segment, SegmentLength))
	{
		return;
	}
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
	UInstancedStaticMeshComponent& Component = *Damage()[Kind];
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
	if (bChanged)
	{
		const FScenerySet& Other = Sets[1 - Current];
		const FJourney& Journey = GameMode->GetJourney();
		BeyondFrom = Journey.IsOn() && Other.Environment && Other.Environment == GameMode->GetNextEnvironment() ? Journey.NextChange() : TNumericLimits<double>::Max();
		ShowNextItems();
	}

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
			if (Item.Type != Pair.Key || Item.Distance >= End || Scratch.Num() == Count || IsBeyond(Item))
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
		if (Shown.Type != Item || Shown.Distance >= End || Index >= MaxShown(Item) || IsBeyond(Shown))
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
