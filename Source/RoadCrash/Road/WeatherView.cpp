#include "Road/WeatherView.h"

#include "Components/DirectionalLightComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/SkyLightComponent.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "Game/RoadCrashGameMode.h"
#include "Game/RoadCrashSettings.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialParameterCollection.h"
#include "Materials/MaterialParameterCollectionInstance.h"
#include "Road/WeatherDefinition.h"

#include UE_INLINE_GENERATED_CPP_BY_NAME(WeatherView)

AWeatherView::AWeatherView()
{
	PrimaryActorTick.bCanEverTick = true;
	SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Root")));

	Sun = CreateDefaultSubobject<UDirectionalLightComponent>(TEXT("Sun"));
	Sun->SetupAttachment(RootComponent);
	Sun->SetMobility(EComponentMobility::Movable);
	Sun->DynamicShadowDistanceMovableLight = 4500.f;
	Sun->DynamicShadowCascades = 2;

	Ambient = CreateDefaultSubobject<USkyLightComponent>(TEXT("Ambient"));
	Ambient->SetupAttachment(RootComponent);
	Ambient->SetMobility(EComponentMobility::Movable);
	Ambient->SourceType = SLS_SpecifiedCubemap;

	Backdrop = CreateDefaultSubobject<USceneComponent>(TEXT("Backdrop"));
	Backdrop->SetupAttachment(RootComponent);
}

void AWeatherView::BeginPlay()
{
	Super::BeginPlay();
	GameMode = GetWorld()->GetAuthGameMode<ARoadCrashGameMode>();
	if (!GameMode.IsValid())
	{
		SetActorTickEnabled(false);
		return;
	}
	AddTickPrerequisiteActor(GameMode.Get());
	GameMode->OnRunStateChanged.AddUObject(this, &AWeatherView::OnRunStateChanged);

	auto SetUp = [this](UStaticMeshComponent* Component, UStaticMesh* Mesh)
	{
		Component->SetStaticMesh(Mesh);
		Component->SetMobility(EComponentMobility::Movable);
		Component->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Component->SetCastShadow(false);
		Component->SetupAttachment(Backdrop);
		Component->RegisterComponent();
	};
	if (SkyMesh && SkyMaterial)
	{
		UStaticMeshComponent* Component = NewObject<UStaticMeshComponent>(this);
		SetUp(Component, SkyMesh);
		Component->SetRelativeScale3D(FVector(SkyScale));
		Sky = UMaterialInstanceDynamic::Create(SkyMaterial, this);
		Component->SetMaterial(0, Sky);
	}
	for (int32 Kind = 0; Kind < CloudMeshes.Num(); ++Kind)
	{
		UInstancedStaticMeshComponent* Component = NewObject<UInstancedStaticMeshComponent>(this);
		SetUp(Component, CloudMeshes[Kind]);
		for (int32 Index = Kind; Index < Clouds.Num(); Index += CloudMeshes.Num()) { Component->AddInstance(Clouds[Index]); }
	}
	if (RainMesh)
	{
		Rain = NewObject<UInstancedStaticMeshComponent>(this);
		SetUp(Rain, RainMesh);
	}
	if (URoadCrashSettings* Settings = GetGameInstance()->GetSubsystem<URoadCrashSettings>())
	{
		Settings->OnChanged.AddUObject(this, &AWeatherView::ShowRain);
	}
	Show();
}

void AWeatherView::OnRunStateChanged(ERunState State)
{
	if (GameMode->GetWeather() != Shown)
	{
		Show();
	}
}

void AWeatherView::Show()
{
	Shown = GameMode->GetWeather();
	const UWeatherDefinition& Weather = Shown ? *Shown : *GetDefault<UWeatherDefinition>();
	Sun->SetWorldRotation(Weather.SunDirection);
	Sun->SetLightColor(Weather.Sun);
	Sun->SetIntensity(Weather.SunIntensity);
	Ambient->SetLightColor(Weather.Ambient);
	Ambient->SetIntensity(Weather.AmbientIntensity);
	if (Sky)
	{
		Sky->SetVectorParameterValue(TEXT("Top"), Weather.SkyTop);
		Sky->SetVectorParameterValue(TEXT("Horizon"), Weather.Horizon);
		Sky->SetVectorParameterValue(TEXT("Disc"), Weather.Disc);
		Sky->SetScalarParameterValue(TEXT("DiscSize"), Weather.DiscSize);
		Sky->SetScalarParameterValue(TEXT("Stars"), Weather.Stars);
		Sky->SetScalarParameterValue(TEXT("DustLight"), Weather.DustBrightness);
	}
	if (UMaterialParameterCollectionInstance* Values = Parameters ? GetWorld()->GetParameterCollectionInstance(Parameters) : nullptr)
	{
		Values->SetScalarParameterValue(TEXT("Night"), Weather.Night);
		Values->SetScalarParameterValue(TEXT("Lift"), Weather.Lift);
		Values->SetScalarParameterValue(TEXT("Dust"), Weather.DustBrightness);
		Values->SetScalarParameterValue(TEXT("Rain"), Weather.Rain);
		Values->SetVectorParameterValue(TEXT("Clouds"), Weather.Clouds);
	}
	ShowRain();
}

void AWeatherView::ShowRain()
{
	if (!Rain)
	{
		return;
	}
	const URoadCrashSettings* Settings = GetGameInstance()->GetSubsystem<URoadCrashSettings>();
	const int32 Count = Shown && Shown->Rain > 0.f ? FMath::RoundToInt32(Shown->Rain * Streaks[Settings ? Settings->GetQuality() : 1]) : 0;
	if (Rain->GetInstanceCount() == Count)
	{
		return;
	}
	Rain->ClearInstances();
	FRandomStream Random(5);
	TArray<FTransform> Places;
	for (int32 Index = 0; Index < Count; ++Index)
	{
		// In front of the camera, which stands 7 m behind the machine. The material lets each fall from its own height.
		Places.Add(FTransform(FRotator::ZeroRotator, FVector(Random.FRandRange(-450.f, 1900.f), Random.FRandRange(-650.f, 650.f), Random.FRandRange(0.f, 900.f))));
	}
	Rain->AddInstances(Places, false);
	Rain->SetVisibility(Count > 0);
}

void AWeatherView::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	const FRunSimulation& Run = GameMode->GetRun();
	Backdrop->SetRelativeLocation(FVector(Run.GetDistance(), 0.0, 0.0));
	if (Sky && !FMath::IsNearlyEqual(Run.GetDust(), ShownDust, 0.002f))
	{
		ShownDust = Run.GetDust();
		Sky->SetScalarParameterValue(TEXT("Dust"), ShownDust);
	}
}
