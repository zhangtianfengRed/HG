// Native ExposureUnnoticed2.Scripts.Base.InteractType enum values are serialized as int on InteractAreaController.type.
namespace ExposureUnnoticed2.Scripts.Base {
public static class InteractLabels {
    public static string Label(int type) {
        switch(type) {
            case 0: return "调查";
            case 1: return "拾取";
            case 13: return "使用";
            case 14: return "交互";
            case 19: return "使用";
            default: return "交互";
        }
    }
}
}
