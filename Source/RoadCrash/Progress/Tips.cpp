#include "Progress/Tips.h"

#include "Progress/Edition.h"
#include "Run/RunTypes.h"

#define LOCTEXT_NAMESPACE "Tips"

const FName FTip::Swipe(TEXT("Swipe"));
const FName FTip::Hit(TEXT("Hit"));
const FName FTip::Stars(TEXT("Stars"));
const FName FTip::Crowns(TEXT("Crowns"));

const TArray<FTip>& FTip::All()
{
	static const TArray<FTip> Tips = {
		{Swipe, TEXT("Agility"), LOCTEXT("Swipe", "The machine drills by itself. Swipe left or right to change lanes.")},
		{Hit, TEXT("Health"), LOCTEXT("Hit", "Every hit costs health. Without health the machine breaks down.")},
		{Stars, TEXT("Star"), LOCTEXT("StarsTip", "Collect enough stars to reach one of the three goals.")},
		{Crowns, TEXT("Crown"), Edition::IsUnlocked() ? LOCTEXT("CrownsUnlocked", "Crowns count what you have achieved. Everything is unlocked already.") : LOCTEXT("Crowns", "Crowns unlock machines and skins in the garage.")},
		{TEXT("Water"), TEXT("Water"), LOCTEXT("Water", "Bottles refill the tank. A dry drill fills the road with dust.")},
		{TEXT("WaterJet"), TEXT("Jet"), LOCTEXT("WaterJet", "Water jet: no dust, and drilling uses no water for a few seconds.")},
		{TEXT("Bumper"), TEXT("Bumper"), LOCTEXT("Bumper", "Bumper: stops the next hit, but only for a few seconds.")},
		{TEXT("Magnet"), TEXT("Magnet"), LOCTEXT("Magnet", "Magnet: pulls in the stars of every lane for a few seconds.")},
		{TEXT("Toolbox"), TEXT("Toolbox"), LOCTEXT("Toolbox", "Toolbox: repairs one breakdown, if it happens before its time is up.")}};
	return Tips;
}

const FTip* FTip::Find(FName Id)
{
	return All().FindByPredicate([Id](const FTip& Tip) { return Tip.Id == Id; });
}

FName FTip::For(const FRunEvent& Event)
{
	switch (Event.Type)
	{
	case ERunEvent::StarCollected: return Stars;
	case ERunEvent::ObstacleHit: return Hit;
	case ERunEvent::LowWater: return TEXT("Water");
	case ERunEvent::ToolboxCollected: return TEXT("Toolbox");
	case ERunEvent::PowerUpCollected:
		return Event.Item == ETrackItem::WaterJet ? TEXT("WaterJet") : Event.Item == ETrackItem::Bumper ? TEXT("Bumper") : TEXT("Magnet");
	default: return NAME_None;
	}
}

const TArray<FName>& FTip::Basics()
{
	static const TArray<FName> Known = {Swipe, Hit, Stars, Crowns, TEXT("Water")};
	return Known;
}

#undef LOCTEXT_NAMESPACE
