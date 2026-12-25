using System.IO;
using UnrealBuildTool;

public class RoadCrash : ModuleRules
{
	public RoadCrash(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;

		// Include project headers by their path from here, for example "Game/RoadCrashGameMode.h".
		PublicIncludePaths.Add(ModuleDirectory);

		PublicDependencyModuleNames.AddRange(new string[] { "Core", "CoreUObject", "Engine", "UMG" });

		PrivateDependencyModuleNames.AddRange(new string[] { "EnhancedInput", "InputCore", "Slate", "SlateCore" });

		if (Target.Platform == UnrealTargetPlatform.Android)
		{
			AdditionalPropertiesForReceipt.Add("AndroidPlugin", Path.Combine(ModuleDirectory, "RoadCrash_Android.xml"));
		}
	}
}
