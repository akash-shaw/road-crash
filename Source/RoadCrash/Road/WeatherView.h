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

/**
 * Light, sky, clouds and rain. It shows the weather that the game mode has chosen, and changes it only when a run
 * starts or ends. Between those moments nothing here costs time except the rain, which moves in its material.
 */
UCLASS(Blueprintable)
class ROADCRASH_API AWeatherView : public AActor
{
	GENERATED_BODY()

public:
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

	UPROPERTY(EditDefaultsOnly, Category = "Sky")
	TObjectPtr<UStaticMesh> SkyMesh;

	/** Needs the vectors Horizon, Top and Disc, and the scalars DiscSize, Stars, Dust and DustLight. */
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

	/** On Low, Medium and High. */
	UPROPERTY(EditDefaultsOnly, Category = "Rain")
	FIntVector Streaks = FIntVector(70, 130, 180);

private:
	void OnRunStateChanged(ERunState State);
	void Show();
	void ShowRain();

	TWeakObjectPtr<ARoadCrashGameMode> GameMode;

	/** Moves along with the machine. */
	UPROPERTY(Transient)
	TObjectPtr<USceneComponent> Backdrop;

	UPROPERTY(Transient)
	TObjectPtr<UMaterialInstanceDynamic> Sky;

	UPROPERTY(Transient)
	TObjectPtr<UInstancedStaticMeshComponent> Rain;

	UPROPERTY(Transient)
	TObjectPtr<const UWeatherDefinition> Shown;

	float ShownDust = -1.f;
};
