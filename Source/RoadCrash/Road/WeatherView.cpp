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

FSkyLayout::FSkyLayout(int32 Number)
{
	// Steps of an irrational size: neighbours differ clearly, and nothing repeats soon.
	const double Side = FMath::Frac(0.62 + Number * 0.6180339887);
	const double High = FMath::Frac(0.45 + Number * 0.7548776662);
	const double Y = FMath::Lerp(0.075, 0.195, Side);
	const double Z = FMath::Lerp(0.155, 0.210, High);
	Disc = FVector(FMath::Sqrt(1.0 - Y * Y - Z * Z), Y, Z);
	if (Number > 0)
	{
		CloudTurn = FMath::Lerp(-13.0, 13.0, FMath::Frac(Number * 0.5698402910));
		CloudLift = FMath::Lerp(-700.0, 1500.0, High);
		bMirrored = Number % 2 == 1;
	}
}

FTransform FSkyLayout::Place(const FTransform& Cloud) const
{
	FVector At = Cloud.GetLocation();
	if (bMirrored) { At.Y = -At.Y; }
	At = At.RotateAngleAxis(CloudTurn, FVector::UpVector);
	At.Z += CloudLift;
	FTransform Result = Cloud;
	Result.SetLocation(At);
	return Result;
}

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
		CloudParts.Add(Component);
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
	Arrange();
	if (Wanted() != Shown)
	{
		Change(0.f);
	}
}

void AWeatherView::Arrange()
{
	const int32 Number = GameMode->GetSkyNumber();
	if (Number == ShownSky) { return; }
	ShownSky = Number;
	const FSkyLayout Layout(Number);
	if (Sky) { Sky->SetVectorParameterValue(TEXT("DiscPlace"), FLinearColor(Layout.Disc)); }
	for (int32 Kind = 0; Kind < CloudParts.Num(); ++Kind)
	{
		CloudParts[Kind]->ClearInstances();
		for (int32 Index = Kind; Index < Clouds.Num(); Index += CloudParts.Num()) { CloudParts[Kind]->AddInstance(Layout.Place(Clouds[Index])); }
	}
}

void AWeatherView::Change(float Seconds)
{
	Arrange();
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
