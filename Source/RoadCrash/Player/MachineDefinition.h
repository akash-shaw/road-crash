#pragma once

#include "Engine/DataAsset.h"
#include "MachineDefinition.generated.h"

class UMaterialInterface;
class URunBalance;
class USoundBase;
class UStaticMesh;

/** How a machine plays, as factors of the numbers in the balance asset. 1 everywhere is the balance itself. */
USTRUCT(BlueprintType)
struct FMachineStats
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, Category = "Stats", meta = (ClampMin = 0.5, ClampMax = 2))
	float Health = 1.f;

	UPROPERTY(EditAnywhere, Category = "Stats", meta = (ClampMin = 0.5, ClampMax = 2))
	float WaterTank = 1.f;

	UPROPERTY(EditAnywhere, Category = "Stats", meta = (ClampMin = 0.5, ClampMax = 2))
	float WaterUse = 1.f;

	/** Below 1 changes lanes faster. Obstacles are placed for this time, so every machine gets a fair track. */
	UPROPERTY(EditAnywhere, Category = "Stats", meta = (ClampMin = 0.5, ClampMax = 1.5))
	float LaneChangeTime = 1.f;
};

/** What a part does while the machine works. */
UENUM(BlueprintType, meta = (ScriptName = "MachinePartType"))
enum class EMachinePart : uint8
{
	/** Moves with the body. */
	Fixed,
	/** Stays on the road under the body and rolls. In front of the middle it also steers. */
	Wheel,
	/** Turns upright, and pounds a little. */
	Drill,
	/** Pounds without turning. */
	Hammer,
	/** Rolls across the road. */
	Drum,
	/** Its height shows how much water is left. */
	Water
};

USTRUCT(BlueprintType)
struct FMachinePart
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, Category = "Part")
	TObjectPtr<UStaticMesh> Mesh;

	UPROPERTY(EditAnywhere, Category = "Part")
	EMachinePart Type = EMachinePart::Fixed;

	/** From the point on the road under the middle of the machine. */
	UPROPERTY(EditAnywhere, Category = "Part", meta = (Units = "cm"))
	FVector Location = FVector::ZeroVector;

	UPROPERTY(EditAnywhere, Category = "Part", meta = (Units = "deg"))
	float Yaw = 0.f;

	UPROPERTY(EditAnywhere, Category = "Part", meta = (ClampMin = 0.1))
	float Scale = 1.f;
};

/** Tracks: one link, repeated along a path with two straight sides and two half circles, on both sides of the machine. */
USTRUCT(BlueprintType)
struct ROADCRASH_API FMachineBelt
{
	GENERATED_BODY()

	/** None: the machine has no tracks. */
	UPROPERTY(EditAnywhere, Category = "Belt")
	TObjectPtr<UStaticMesh> Link;

	UPROPERTY(EditAnywhere, Category = "Belt", meta = (ClampMin = 4, ClampMax = 40))
	int32 LinksOnEachSide = 24;

	/** Distance of both tracks from the middle. */
	UPROPERTY(EditAnywhere, Category = "Belt", meta = (Units = "cm"))
	float Side = 64.f;

	/** Centres of the front and the back half circle. */
	UPROPERTY(EditAnywhere, Category = "Belt", meta = (Units = "cm"))
	float Front = 46.f;

	UPROPERTY(EditAnywhere, Category = "Belt", meta = (Units = "cm"))
	float Back = -86.f;

	UPROPERTY(EditAnywhere, Category = "Belt", meta = (Units = "cm"))
	float Height = 33.f;

	UPROPERTY(EditAnywhere, Category = "Belt", meta = (Units = "cm", ClampMin = 1))
	float Radius = 29.f;

	double Length() const { return 2.0 * (Front - Back) + UE_DOUBLE_TWO_PI * Radius; }

	/** Place of a link after this distance along the path. It repeats after Length. */
	FTransform At(double Along) const;
};

/** A look. It changes nothing else about the machine. */
USTRUCT(BlueprintType)
struct FMachineSkin
{
	GENERATED_BODY()

	/** Never change it after a release: it is written into saved games. */
	UPROPERTY(EditAnywhere, Category = "Skin")
	FName Id;

	UPROPERTY(EditAnywhere, Category = "Skin")
	FText Name;

	/** In crowns. The first skin of a machine comes with it. */
	UPROPERTY(EditAnywhere, Category = "Skin", meta = (ClampMin = 0))
	int32 Price = 0;

	/** Shown on the button of this skin: main colour and second colour. */
	UPROPERTY(EditAnywhere, Category = "Skin")
	FLinearColor Swatch = FLinearColor::White;

	UPROPERTY(EditAnywhere, Category = "Skin")
	FLinearColor SecondSwatch = FLinearColor::White;

	/** Used for every part. An instance of M_Palette with another row of colours. */
	UPROPERTY(EditAnywhere, Category = "Skin")
	TObjectPtr<UMaterialInterface> Material;
};

/**
 * One drilling machine: who it is, how it plays, how it is built, its skins and its price. What the player owns is in
 * FPlayerProgress. The list of machines is in the game mode Blueprint.
 */
UCLASS(BlueprintType)
class ROADCRASH_API UMachineDefinition : public UDataAsset
{
	GENERATED_BODY()

public:
	/** Never change it after a release: it is written into saved games. */
	UPROPERTY(EditAnywhere, Category = "Machine")
	FName Id;

	UPROPERTY(EditAnywhere, Category = "Machine")
	FText Name;

	/** One short line about how it plays. */
	UPROPERTY(EditAnywhere, Category = "Machine")
	FText Motto;

	/** In crowns. 0: every player has it. */
	UPROPERTY(EditAnywhere, Category = "Machine", meta = (ClampMin = 0))
	int32 Price = 0;

	UPROPERTY(EditAnywhere, Category = "Machine")
	FMachineStats Stats;

	/** The first one is worn unless another is chosen. */
	UPROPERTY(EditAnywhere, Category = "Machine")
	TArray<FMachineSkin> Skins;

	UPROPERTY(EditAnywhere, Category = "Build")
	TArray<FMachinePart> Parts;

	UPROPERTY(EditAnywhere, Category = "Build")
	FMachineBelt Belt;

	/** Radius of a wheel at scale 1. */
	UPROPERTY(EditAnywhere, Category = "Build", meta = (Units = "cm", ClampMin = 1))
	float WheelRadius = 46.f;

	/** Where the drills meet the road. The second is mirrored. */
	UPROPERTY(EditAnywhere, Category = "Drilling", meta = (Units = "cm"))
	FVector DrillTip = FVector(110.f, 60.f, 5.f);

	/** Width of the broken track, as a part of the usual one. */
	UPROPERTY(EditAnywhere, Category = "Drilling", meta = (ClampMin = 0.5, ClampMax = 1.2))
	float TrackWidth = 1.f;

	UPROPERTY(EditAnywhere, Category = "Drilling", meta = (ClampMin = 0))
	float TurnsPerSecond = 3.f;

	/** Each drill pounds this often, one after the other. Rubble flies at every stroke. */
	UPROPERTY(EditAnywhere, Category = "Drilling", meta = (ClampMin = 0.5, ClampMax = 12))
	float StrokesPerSecond = 5.f;

	UPROPERTY(EditAnywhere, Category = "Drilling", meta = (Units = "cm", ClampMin = 0))
	float Stroke = 5.f;

	/** Engine and tools at work. A loop. */
	UPROPERTY(EditAnywhere, Category = "Drilling")
	TObjectPtr<USoundBase> WorkSound;

	/** How strongly the body answers to lane changes, hits and bumps. Below 1 is heavy and calm. */
	UPROPERTY(EditAnywhere, Category = "Motion", meta = (ClampMin = 0, ClampMax = 2))
	float Liveliness = 1.f;

	/** The balance this machine is played with. */
	URunBalance* MakeBalance(const URunBalance& Base, UObject* Outer) const;

	/** The material of a skin, or of the first one if there is no such skin. */
	UMaterialInterface* GetSkin(int32 Index) const;

#if WITH_EDITOR
	virtual EDataValidationResult IsDataValid(class FDataValidationContext& Context) const override;
#endif
};
