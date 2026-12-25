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
#include "Road/EnvironmentDefinition.h"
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
	GameMode->OnLightning.AddWeakLambda(this, [this] { LightningLeft = LightningSeconds; });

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
	From = NewObject<UWeatherDefinition>(this);
	Mixed = NewObject<UWeatherDefinition>(this);
	Change(0.f);
}

const UWeatherDefinition* AWeatherView::Wanted() const
{
	return GameMode->IsShowcase() && WorkshopLight ? WorkshopLight.Get() : GameMode->GetWeather();
}

void AWeatherView::OnRunStateChanged(ERunState State)
{
	if (Wanted() != Shown)
	{
		Change(0.f);
	}
}

void AWeatherView::Change(float Seconds)
{
	const UWeatherDefinition* Default = GetDefault<UWeatherDefinition>();
	From->CopyLook(Way < 1.f ? *Mixed : Shown ? *Shown : *Default);
	Shown = Wanted();
	Way = Seconds > 0.f ? 0.f : 1.f;
	WaySeconds = Seconds;
	if (Seconds <= 0.f) { Show(Shown ? *Shown : *Default); }
	ShowRain();
}

void AWeatherView::Show(const UWeatherDefinition& Weather)
{
	Sun->SetWorldRotation(Weather.SunDirection);
	Sun->SetLightColor(Weather.Sun);
	SunIntensity = Weather.SunIntensity;
	Ambient->SetLightColor(Weather.Ambient);
	AmbientIntensity = Weather.AmbientIntensity;
	ShowTunnel(true);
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
}

void AWeatherView::ShowTunnel(bool bForce)
{
	const float Inside = GameMode->GetRun().GetState() == ERunState::Menu ? 0.f : GameMode->GetJourney().Inside(GameMode->GetRun().GetDistance());
	if (!bForce && FMath::IsNearlyEqual(Inside, ShownInside, 0.01f))
	{
		return;
	}
	ShownInside = Inside;
	Sun->SetIntensity(SunIntensity * (1.f - static_cast<float>(TunnelShade.X) * Inside));
	Ambient->SetIntensity(AmbientIntensity * (1.f - static_cast<float>(TunnelShade.Y) * Inside));
	if (Rain) { Rain->SetVisibility(Inside < 0.5f && Rain->GetInstanceCount() > 0); }
}

void AWeatherView::ShowRain()
{
	if (!Rain)
	{
		return;
	}
	const URoadCrashSettings* Settings = GetGameInstance()->GetSubsystem<URoadCrashSettings>();
	const bool bOther = Shown && Shown->Particles;
	const float Amount = !Shown ? 0.f : bOther ? Shown->ParticleAmount : Shown->Rain;
	const int32 Count = FMath::RoundToInt32(Amount * Streaks[Settings ? Settings->GetQuality() : 1]);
	UStaticMesh* Mesh = bOther ? Shown->Particles : RainMesh;
	if (Rain->GetStaticMesh() != Mesh) { Rain->SetStaticMesh(Mesh); }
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

void AWeatherView::ShowLightning(float DeltaSeconds)
{
	LightningLeft = FMath::Max(0.f, LightningLeft - DeltaSeconds);
	// One weak flash, then the strong one that fades. Never faster, because quick flicker is unpleasant and can be harmful.
	const float Age = 1.f - LightningLeft / LightningSeconds;
	const float Bright = LightningLeft <= 0.f || ShownInside > 0.5f ? 0.f : Age < 0.25f ? 0.45f * (1.f - Age / 0.25f) : 1.f - (Age - 0.25f) / 0.75f;
	Ambient->SetIntensity(AmbientIntensity * (1.f - static_cast<float>(TunnelShade.Y) * ShownInside) * (1.f + LightningStrength * Bright));
	if (Sky)
	{
		const UWeatherDefinition& Weather = Shown ? *Shown : *GetDefault<UWeatherDefinition>();
		Sky->SetVectorParameterValue(TEXT("Top"), Weather.SkyTop * (1.f + 2.f * LightningStrength * Bright));
		Sky->SetVectorParameterValue(TEXT("Horizon"), Weather.Horizon * (1.f + 0.6f * LightningStrength * Bright));
	}
}

void AWeatherView::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	const FRunSimulation& Run = GameMode->GetRun();
	Backdrop->SetRelativeLocation(FVector(Run.GetDistance(), 0.0, 0.0));
	if (Wanted() != Shown)
	{
		// During a run only the tunnel of a journey changes the weather.
		Change(GameMode->GetRun().GetState() == ERunState::Running ? ChangeSeconds : 0.f);
	}
	if (Way < 1.f)
	{
		Way = FMath::Min(1.f, Way + DeltaSeconds / WaySeconds);
		Mixed->MixLook(*From, Shown ? *Shown : *GetDefault<UWeatherDefinition>(), Way);
		Show(*Mixed);
	}
	ShowTunnel(false);
	if (LightningLeft > 0.f) { ShowLightning(DeltaSeconds); }
	if (const UEnvironmentDefinition* Environment = GameMode->GetEnvironment(); Sky && Environment && Environment != ShownEnvironment)
	{
		ShownEnvironment = Environment;
		Sky->SetVectorParameterValue(TEXT("DustColor"), Environment->DustColor);
	}
	if (Sky && !FMath::IsNearlyEqual(Run.GetDust(), ShownDust, 0.002f))
	{
		ShownDust = Run.GetDust();
		Sky->SetScalarParameterValue(TEXT("Dust"), ShownDust);
	}
}
