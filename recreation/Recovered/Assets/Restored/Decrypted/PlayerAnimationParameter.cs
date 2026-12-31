using System.Collections.Generic;
using UnityEngine;

namespace ExposureUnnoticed2.Object3D.Player.Scripts {
// Serialized fields from Player.prefab (guid db47d4dfaa284387ee249e7fd8801c5a): ToeDegree, KneeSlide, FellaMouse.
// Drives the Animator parameters of Player.controller; parameter types are checked before writing to avoid
// "Parameter type does not match" warnings (e.g. LocomotionMotionSpeed is an int, MotionSpeedScale a float).
public class PlayerAnimationParameter : MonoBehaviour {
    public float ToeDegree;
    public float KneeSlide;
    public float FellaMouse;

    public PlayerController Owner {get; private set;}
    Animator animator;
    readonly Dictionary<int, AnimatorControllerParameterType> types = new Dictionary<int, AnimatorControllerParameterType>();
    int hSpeed, hStrafeX, hStrafeY, hIsStrafe, hIsCrouch, hHeadHeight, hEcstasy, hDokidoki,
        hLocomotionMotionSpeed, hMotionSpeedScale, hMotionSpeedScaleWhenSlow, hIsEcstasy, hAddEcstasy,
        hGaman, hActionId, hTransAction, hCoatState, hCoatStateB, hIsHandcuffs, hFaceId, hClothesId;

    public void Bind(PlayerController owner) {
        Owner = owner;
        animator = GetComponent<Animator>();
        if(!animator) animator = GetComponentInChildren<Animator>();
        if(!animator) return;
        types.Clear();
        foreach(var p in animator.parameters) types[p.nameHash] = p.type;
        hSpeed = Animator.StringToHash("Speed");
        hStrafeX = Animator.StringToHash("StrafeX");
        hStrafeY = Animator.StringToHash("StrafeY");
        hIsStrafe = Animator.StringToHash("IsStrafe");
        hIsCrouch = Animator.StringToHash("IsCrouch");
        hHeadHeight = Animator.StringToHash("HeadHeight");
        hEcstasy = Animator.StringToHash("Ecstasy");
        hDokidoki = Animator.StringToHash("Dokidoki");
        hLocomotionMotionSpeed = Animator.StringToHash("LocomotionMotionSpeed");
        hMotionSpeedScale = Animator.StringToHash("MotionSpeedScale");
        hMotionSpeedScaleWhenSlow = Animator.StringToHash("MotionSpeedScaleWhenSlow");
        hIsEcstasy = Animator.StringToHash("IsEcstasy");
        hAddEcstasy = Animator.StringToHash("AddEcstasy");
        hGaman = Animator.StringToHash("IsGamanBaibu");
        hActionId = Animator.StringToHash("ActionId");
        hTransAction = Animator.StringToHash("TransAction");
        hCoatState = Animator.StringToHash("CoatState");
        hCoatStateB = Animator.StringToHash("CoatStateB");
        hIsHandcuffs = Animator.StringToHash("IsHandcuffs");
        hFaceId = Animator.StringToHash("FaceId");
        hClothesId = Animator.StringToHash("ClothesId");
    }

    bool Has(int hash, AnimatorControllerParameterType type) {
        return types.TryGetValue(hash, out var t) && t == type;
    }

    void SetFloat(int h, float v) {
        if(!animator) return;
        if(Has(h, AnimatorControllerParameterType.Float)) animator.SetFloat(h, v);
        else if(Has(h, AnimatorControllerParameterType.Int)) animator.SetInteger(h, Mathf.RoundToInt(v));
    }

    void SetInt(int h, int v) {
        if(!animator) return;
        if(Has(h, AnimatorControllerParameterType.Int)) animator.SetInteger(h, v);
        else if(Has(h, AnimatorControllerParameterType.Float)) animator.SetFloat(h, v);
    }

    void SetBool(int h, bool v) {
        if(!animator) return;
        if(Has(h, AnimatorControllerParameterType.Bool)) animator.SetBool(h, v);
    }

    void Update() {
        if(!animator || !Owner || !Owner.Locomotion || types.Count == 0) return;
        var loco = Owner.Locomotion;
        var st = Owner.State;
        SetFloat(hSpeed, loco.CurrentMoveSpeed);
        SetFloat(hStrafeX, loco.MoveInput.x);
        SetFloat(hStrafeY, loco.MoveInput.y);
        SetBool(hIsStrafe, loco.IsStrafe);
        SetBool(hIsCrouch, loco.IsCrouching);
        SetFloat(hHeadHeight, Owner.EyeHeight);
        SetFloat(hEcstasy, st ? st.Ecstasy : 0f);
        SetFloat(hDokidoki, st ? st.Dokidoki : 0f);
        SetFloat(hLocomotionMotionSpeed, st ? st.MotionSpeedIndex : 1);
        SetFloat(hMotionSpeedScale, 1f);
        SetFloat(hMotionSpeedScaleWhenSlow, st && st.SlowRemainTime > 0f ? 0.5f : 1f);
        SetBool(hIsEcstasy, st && st.IsEcstasyMotion);
        SetFloat(hAddEcstasy, st ? st.Ecstasy : 0f);
        SetBool(hGaman, st && st.IsGamanBaibu);
        SetBool(hIsHandcuffs, false);
        if(st && st.CurrentActionType>=10000) SetInt(hActionId,st.CurrentActionType);
        SetInt(hFaceId, 0);
    }

    public void SetAction(int actionId) { SetInt(hActionId, actionId); }
    public void SetTransAction(int transAction) { if(transAction!=0) animator.SetTrigger(hTransAction); else animator.ResetTrigger(hTransAction); }
    public void SetCoatState(int state) { SetFloat(hCoatState, state); }
    public void SetCoatStateB(int state) { SetFloat(hCoatStateB, state); }
}
}

