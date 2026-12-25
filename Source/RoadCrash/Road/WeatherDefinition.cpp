#include "Road/WeatherDefinition.h"

#include UE_INLINE_GENERATED_CPP_BY_NAME(WeatherDefinition)

void UWeatherDefinition::MixLook(const UWeatherDefinition& A, const UWeatherDefinition& B, float T)
{
	for (FLinearColor UWeatherDefinition::* Color : {&UWeatherDefinition::SkyTop, &UWeatherDefinition::Horizon, &UWeatherDefinition::Disc, &UWeatherDefinition::Clouds,
		&UWeatherDefinition::Sun, &UWeatherDefinition::Ambient})
	{
		this->*Color = FMath::Lerp(A.*Color, B.*Color, T);
	}
	for (float UWeatherDefinition::* Value : {&UWeatherDefinition::DiscSize, &UWeatherDefinition::Stars, &UWeatherDefinition::SunIntensity, &UWeatherDefinition::AmbientIntensity,
		&UWeatherDefinition::Night, &UWeatherDefinition::Lift, &UWeatherDefinition::DustBrightness, &UWeatherDefinition::Rain})
	{
		this->*Value = FMath::Lerp(A.*Value, B.*Value, T);
	}
	SunDirection = FQuat::Slerp(A.SunDirection.Quaternion(), B.SunDirection.Quaternion(), T).Rotator();
}
