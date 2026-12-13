using UnrealBuildTool;
using System.Collections.Generic;

public class EchoOfTheRiftEditorTarget : TargetRules
{
    public EchoOfTheRiftEditorTarget(TargetInfo Target) : base(Target)
    {
        Type = TargetType.Editor;
        DefaultBuildSettings = BuildSettingsVersion.V7;
        bOverrideBuildEnvironment = true;
        IncludeOrderVersion = EngineIncludeOrderVersion.Unreal5_8;
        ExtraModuleNames.Add("EchoOfTheRift");
    }
}
