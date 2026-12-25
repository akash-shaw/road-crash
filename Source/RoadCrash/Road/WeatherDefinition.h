#pragma once

#include "Engine/DataAsset.h"
#include "WeatherDefinition.generated.h"

class USoundBase;
class UStaticMesh;

/**
 * One kind of weather and time of day: colours and light only. Every environment can use every weather. It never changes
 * a rule, the track or how far the player can see in dust.
 */
UCLASS(BlueprintType)
class ROADCRASH_API UWeatherDefinition : public UDataAsset
{
	GENERATED_BODY()

public:
	UPROPERTY(EditAnywhere, Category = "Weather")
	FName Id;

	/** For the level screen. */
	UPROPERTY(EditAnywhere, Category = "Weather")
	FText Name;

	UPROPERTY(EditAnywhere, Category = "Sky")
	FLinearColor SkyTop = FLinearColor(0.03f, 0.22f, 0.78f);

	/** Also the colour of distant air, so that the hills melt into the sky. */
	UPROPERTY(EditAnywhere, Category = "Sky")
	FLinearColor Horizon = FLinearColor(0.36f, 0.68f, 0.95f);

	/** A glow around the place where the sun or moon stands above the road. */
	UPROPERTY(EditAnywhere, Category = "Sky")
	FLinearColor Disc = FLinearColor::Black;

	/** Size of the disc from 0 to 1. */
	UPROPERTY(EditAnywhere, Category = "Sky", meta = (ClampMin = 0, ClampMax = 1))
	float DiscSize = 0.f;

	UPROPERTY(EditAnywhere, Category = "Sky", meta = (ClampMin = 0, ClampMax = 1))
	float Stars = 0.f;

	UPROPERTY(EditAnywhere, Category = "Sky")
	FLinearColor Clouds = FLinearColor::White;

	UPROPERTY(EditAnywhere, Category = "Light")
	FLinearColor Sun = FLinearColor(1.f, 0.94f, 0.84f);

	UPROPERTY(EditAnywhere, Category = "Light", meta = (ClampMin = 0))
	float SunIntensity = 3.f;

	UPROPERTY(EditAnywhere, Category = "Light")
	FRotator SunDirection = FRotator(-46.f, -52.f, 0.f);

	UPROPERTY(EditAnywhere, Category = "Light")
	FLinearColor Ambient = FLinearColor::White;

	UPROPERTY(EditAnywhere, Category = "Light", meta = (ClampMin = 0))
	float AmbientIntensity = 0.6f;

	/** 0 is day, 1 is night. Windows, lamps and headlights light up with it. */
	UPROPERTY(EditAnywhere, Category = "Light", meta = (ClampMin = 0, ClampMax = 1))
	float Night = 0.f;

	/** Own light of everything on the road, so that obstacles and rewards stay as easy to see as by day. */
	UPROPERTY(EditAnywhere, Category = "Light", meta = (ClampMin = 0, ClampMax = 2))
	float Lift = 0.f;

	/** Brightness of dust in the air, on the glass and of dust clouds. */
	UPROPERTY(EditAnywhere, Category = "Light", meta = (ClampMin = 0, ClampMax = 2))
	float DustBrightness = 1.f;

	/** 0 is dry. Rain falls, and the road darkens and shines. */
	UPROPERTY(EditAnywhere, Category = "Rain", meta = (ClampMin = 0, ClampMax = 1))
	float Rain = 0.f;

	/** Something else in the air: snowflakes, blowing sand, leaves. Its material moves it. It must leave the road easy to read. */
	UPROPERTY(EditAnywhere, Category = "Air")
	TObjectPtr<UStaticMesh> Particles;

	/** How many, as a part of what AWeatherView allows on each preset. */
	UPROPERTY(EditAnywhere, Category = "Air", meta = (ClampMin = 0, ClampMax = 1))
	float ParticleAmount = 0.f;

	/** Heard on top of the environment: rain, crickets, a storm. A loop. */
	UPROPERTY(EditAnywhere, Category = "Sound")
	TObjectPtr<USoundBase> Sound;

	/** Heard now and then: thunder. */
	UPROPERTY(EditAnywhere, Category = "Sound")
	TObjectPtr<USoundBase> Strike;

	/** Colours and light only, not what falls or is heard. */
	void CopyLook(const UWeatherDefinition& Other) { MixLook(Other, Other, 1.f); }
	void MixLook(const UWeatherDefinition& A, const UWeatherDefinition& B, float T);
};
