using UnityEngine;

namespace ExposureUnnoticed2.Object3D.Player.Scripts {
// Minimal runtime state shared by HUD/camera/clothes systems (native PlayerStateModel field names kept for the core flags).
public class PlayerStateModel : MonoBehaviour {
    public bool IsArmAction;
    public bool IsDash;
    public bool IsStrafe;
    public bool IsCrouch;
    public bool IsPeeing;
    public int TransAction;
    public int CurrentActionType; // CurrentAction.type, separate from the pending transition
    public bool IsEcstasyMotion;
    public bool IsGamanBaibu;
    public bool IsSit;
    public float Dokidoki;
    public float StrangeBonus;
    public float Bareyasusa;
    public float BaseBareyasusa;
    public float RpBonus;
    public float RpBonusInt;
    public float Stamina = 100f;
    public float MaxStamina = 100f;
    public float Mental = 100f;
    public float MaxMental = 100f;
    public float Ecstasy;
    public float Moisture;
    public float HeartRate = 70f;
    public int Life = 3;
    public int MaxLife = 3;
    public int Rank = 1;
    public float PlayTime;
    public bool IsInvisible;
    public bool IsBlinded;
    public bool IsExposedHip;
    public bool IsExposedUpper;
    public bool IsExposedFlashing;
    public int VibeMode;
    public int MotionSpeedIndex = 1;
    public int WalkSpeedIndex = 1;
    public float SlowRemainTime;
}
}


