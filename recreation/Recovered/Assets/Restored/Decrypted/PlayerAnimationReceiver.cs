using UnityEngine;

namespace ExposureUnnoticed2.Object3D.Player.Scripts {
// Animation event receiver on the avatar (guid d49ad9f2385d2bde11324511c83f5635). Native methods: OnPlaySe,
// FootR/FootL, OnAnimEndPick/OnAnimEndPickUpItem/OnAnimEndEcstasy/CommonOnEndAnim/OnEndSad/EndArmAction/
// CoatStateMove/ChangeHoldInHand/ChangeVisiblePants/ChangeVisibleBra/DropPants/DropBra/... The full clothing and
// item action state machines are still stubs; this class routes the sound/footstep events and forwards the rest.
public class PlayerAnimationReceiver : MonoBehaviour {
    public PlayerController Owner {get; private set;}
    public PlayerAnimationParameter Parameter {get; private set;}
    public PlayerSoundManager SoundManager {get; private set;}

    public void Bind(PlayerController owner) {
        Owner = owner;
        Parameter = GetComponent<PlayerAnimationParameter>();
        if(!Parameter) Parameter = owner.GetComponentInChildren<PlayerAnimationParameter>(true);
        SoundManager = PlayerSoundManager.Get(owner);
    }

    public void OnPlaySe(int seType) {
        if(SoundManager) SoundManager.PlaySe(seType);
    }

    public void FootR() { if(SoundManager) SoundManager.PlayFootStep(); }
    public void FootL() { if(SoundManager) SoundManager.PlayFootStep(); }

    public void OnAnimEndPick() { if(Owner && Owner.Pca) Owner.Pca.PlayerAnimationParameter?.SetAction(0); }
    public void OnAnimEndPickUpItem() { OnAnimEndPick(); }
    public void OnAnimEndDrop() { }
    public void OnAnimEndDropClothes() { }
    public void OnAnimEndChangeClothes() { }
    GearInventory Gear => Owner ? Owner.GetComponent<GearInventory>() : null;
    public void OnAnimDropClothes() { Gear?.FinishAction(10004); }
    public void OnAnimEndPickingCoat() { Gear?.FinishAction(10000); }
    public void OnAnimEndEcstasy() { }
    public void OnAnimJustHandOver() { }
    public void CommonOnEndAnim() { Gear?.CommonEnd(); }
    public void CommonOnEndSit() { }
    public void OnEndSitDown() { }
    public void OnEndSad() { }
    public void EndArmAction() { if(Owner && Owner.State) Owner.State.IsArmAction=false; }
    public void JustEffectItem() { }
    public void JustEquipAccessory() { }
    public void CoatStateMove(int state) { Gear?.MoveArm(state); }
    public void ChangeHoldInHand(int id) { }
    public void ChangeVisiblePants() { }
    public void ChangeVisibleBra() { }
    public void DropPants() { }
    public void DropBra() { }
    public void ChangeVibrator(int mode) { if(Owner && Owner.State) Owner.State.VibeMode = mode; }
    public void OnChangePistonMachine(int mode) { }
    public void PickDildo() { }
    public void OnClothesIntoWasher() { }
    public void OnClothesTakeFromWasher() { }
    public void OnChangeTimeStop(int on) { }
    public void OnSitDildoAction() { }
}
}



