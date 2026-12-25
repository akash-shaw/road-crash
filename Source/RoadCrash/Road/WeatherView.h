#pragma once

#include "GameFramework/Actor.h"
#include "WeatherView.generated.h"

class ARoadCrashGameMode;
class UDirectionalLightComponent;
class UInstancedStaticMeshComponent;
class UMaterialInstanceDynamic;
class UMaterialInterface;
class UMaterialParameterCollection;
class USkyLightComponent;
class UStaticMesh;
class UWeatherDefinition;
enum class ERunState : uint8;

/** Where the sun or moon and the clouds stand. The same number always gives the same sky. */
struct ROADCRASH_API FSkyLayout
{
	/** Direction from the camera. Always on the right, because the shadows of every weather fall to the left. */
	FVector Disc;
	/** The clouds are turned by this many degrees around the camera, and may be mirrored. */
	double CloudTurn = 0.0;
	double CloudLift = 0.0;
	bool bMirrored = false;

	explicit FSkyLayout(int32 Number);
	FTransform Place(const FTransform& Cloud) const;
};

/**
 * Light, sky, clouds and rain. It shows the weather that the game mode has chosen, and changes it only when a run
 * starts or ends. Between those moments nothing here costs time except the rain, which moves in its material.
 */
UCLASS(Blueprintable)
class ROADCRASH_API AWeatherView : public AActor
{
	GENERATED_BODY()

public:
	/** How long the light takes to change in the tunnel of a journey. */
	static constexpr float ChangeSeconds = 1.2f;

	AWeatherView();

	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;

protected:
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Light")
	TObjectPtr<UDirectionalLightComponent> Sun;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Light")
	TObjectPtr<USkyLightComponent> Ambient;

	/** Has the scalars Night, Lift, Dust and Rain, and the vector Clouds. All materials read the weather from it. */
	UPROPERTY(EditDefaultsOnly, Category = "Light")
	TObjectPtr<UMaterialParameterCollection> Parameters;

	/** The light of the workshop in the garage. */
	UPROPERTY(EditDefaultsOnly, Category = "Light")
	TObjectPtr<UWeatherDefinition> WorkshopLight;

	/** Parts of the sunlight and of the light from the sky that are missing deep in a tunnel. */
	UPROPERTY(EditDefaultsOnly, Category = "Light")
	FVector2D TunnelShade = FVector2D(0.72, 0.30);

	/** How much brighter the sky and its light become for a moment when lightning strikes. */
	UPROPERTY(EditDefaultsOnly, Category = "Light", meta = (ClampMin = 0))
	float LightningStrength = 1.6f;

	UPROPERTY(EditDefaultsOnly, Category = "Light", meta = (Units = "s", ClampMin = 0.1))
	float LightningSeconds = 0.6f;

	UPROPERTY(EditDefaultsOnly, Category = "Sky")
	TObjectPtr<UStaticMesh> SkyMesh;

	/** Needs the vectors Horizon, Top, Disc and DiscPlace, and the scalars DiscSize, Stars, Dust and DustLight. */
	UPROPERTY(EditDefaultsOnly, Category = "Sky")
	TObjectPtr<UMaterialInterface> SkyMaterial;

	UPROPERTY(EditDefaultsOnly, Category = "Sky", meta = (ClampMin = 1))
	float SkyScale = 600.f;

	UPROPERTY(EditDefaultsOnly, Category = "Sky")
	TArray<TObjectPtr<UStaticMesh>> CloudMeshes;

	/** Shared out among the meshes in turn. */
	UPROPERTY(EditDefaultsOnly, Category = "Sky")
	TArray<FTransform> Clouds;

	/** One thin streak. Its material moves it. */
	UPROPERTY(EditDefaultsOnly, Category = "Rain")
	TObjectPtr<UStaticMesh> RainMesh;

	/** Streaks of rain, or other particles, on Low, Medium and High. */
	UPROPERTY(EditDefaultsOnly, Category = "Rain")
	FIntVector Streaks = FIntVector(70, 130, 180);

private:
	void OnRunStateChanged(ERunState State);
	/** Changes to the weather of the game mode: at once for a new run, softly on a journey. */
	void Change(float Seconds);
	void Show(const UWeatherDefinition& Weather);
	void ShowRain();
	/** Puts the clouds and the sun or moon where this run has them. */
	void Arrange();
	/** The weather of the run, or the light of the workshop. */
	const UWeatherDefinition* Wanted() const;
	void ShowLightning(float DeltaSeconds);
	void ShowTunnel(bool bForce);

	TWeakObjectPtr<ARoadCrashGameMode> GameMode;

	/** Moves along with the machine. */
	UPROPERTY(Transient)
	TObjectPtr<USceneComponent> Backdrop;

	UPROPERTY(Transient)
	TObjectPtr<UMaterialInstanceDynamic> Sky;

	UPROPERTY(Transient)
	TArray<TObjectPtr<UInstancedStaticMeshComponent>> CloudParts;

	int32 ShownSky = -1;

	UPROPERTY(Transient)
	TObjectPtr<UInstancedStaticMeshComponent> Rain;

	UPROPERTY(Transient)
	TObjectPtr<const UWeatherDefinition> Shown;

	/** On the way from one weather to another: where it began, and what is shown now. */
	UPROPERTY(Transient)
	TObjectPtr<UWeatherDefinition> From;

	UPROPERTY(Transient)
	TObjectPtr<UWeatherDefinition> Mixed;

	float Way = 1.f;
	float WaySeconds = 0.f;
	const void* ShownEnvironment = nullptr;

	float ShownDust = -1.f;
	float ShownInside = 0.f;
	/** Seconds of the lightning that are left. */
	float LightningLeft = 0.f;
	float SunIntensity = 0.f;
	float AmbientIntensity = 0.f;
};
