using UnrealBuildTool;

public class RoadCrashEditorTarget : TargetRules
{
	public RoadCrashEditorTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Editor;
		DefaultBuildSettings = BuildSettingsVersion.V8;
		IncludeOrderVersion = EngineIncludeOrderVersion.Unreal5_9;
		ExtraModuleNames.Add("RoadCrash");
	}
}
