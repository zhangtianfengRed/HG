using UnityEngine;
using ExposureUnnoticed2.Object3D.Player.Scripts;
using ExposureUnnoticed2.Object3D.Player.Scripts.Clothes;
using ExposureUnnoticed2.Object3D.IngameManager;
using ExposureUnnoticed2.Object3D.InteractArea;

public sealed partial class GearInventory {
    public int ActiveAction {get; private set;}
    public GameObject Dropped {get; private set;}
    public Animator GearAnimator {get; private set;}
    PlayerAvatarObjectReferencer avatar;
    public bool ExternalInventory;
    bool inventoryOpen;
    void FindRig() {
        if(!avatar) avatar=GetComponentInChildren<PlayerAvatarObjectReferencer>(true);
        if(!GearAnimator && avatar) GearAnimator=avatar.GetComponent<Animator>();
    }
    int requestedB;
    void RequestArm(CoatController coat,bool opening) {
        int next=opening ? coat.GetNextState(1) : coat.GetPrevState(1);
        if(next<0 || (opening && !coat.IsEnoughSkillLevel(1))) return;
        requestedB=next;
        player.State.IsArmAction=true;
    }
    public void MoveArm(int direction) {
        if(requestedB==0 || (direction==0 ? 11 : direction==1 ? 10 : -1)!=requestedB) return;
        var coat=GetComponentInChildren<CoatController>(true);
        if(coat.SubState!=requestedB) coat.TryStep(1,requestedB==11);
        requestedB=0;
    }
    CoatController movingCoat;
    float poseA,poseB;
    // PlayerAnimationManager.OnUpdate uses an independent 1-unit ramp.
    public void AdvanceClothing(float seconds) {
        if(!movingCoat || !GearAnimator || seconds<=0) return;
        movingCoat.AdvanceMesh(seconds);
        poseA=Mathf.MoveTowards(poseA,movingCoat.State,5f*seconds);
        poseB=Mathf.MoveTowards(poseB,requestedB!=0 ? requestedB : movingCoat.SubState,5f*seconds);
        GearAnimator.SetFloat("CoatState",poseA);
        GearAnimator.SetFloat("CoatStateB",poseB);
    }
    void SyncCoat(CoatController c) {
        movingCoat=c;
        poseA=c.State; poseB=c.SubState;
        FindRig();
        if(!GearAnimator) return;
        GearAnimator.SetFloat("CoatState",c.State);
        GearAnimator.SetFloat("CoatStateB",requestedB!=0 ? requestedB : c.SubState);
    }
    bool BeginAction(int id) {
        FindRig();
        if(ActiveAction!=0 || player.State.IsArmAction || !GearAnimator || !GearAnimator.isActiveAndEnabled || !GearAnimator.runtimeAnimatorController) return false;
        if(id==10004 && !AssetReferencer.Catalog.DroppedCoat) return false;
        ActiveAction=id;
        player.State.CurrentActionType=id;
        player.State.TransAction=id;
        GearAnimator.SetInteger("ActionId",id);
        if(id!=10004) GearAnimator.SetTrigger("TransAction");
        if(id==10012 && avatar.BottleWater) avatar.BottleWater.SetActive(true);
        return true;
    }
    public bool TryBuyWater() => player && player.PlayerState==0 && BeginAction(10011);
    public void CommonEnd() {
        if(ActiveAction==10011 || ActiveAction==10012) FinishAction(ActiveAction);
    }
    void EndAction() {
        if(player && player.State) {
            player.State.CurrentActionType=-1;
            player.State.TransAction=-1;
        }
        if(GearAnimator) {
            GearAnimator.ResetTrigger("DirectDropClothes");
            GearAnimator.ResetTrigger("TransAction");
            GearAnimator.SetInteger("ActionId",-1);
        }
        if(avatar && avatar.BottleWater) avatar.BottleWater.SetActive(false);
        ActiveAction=0;
    }
    void ClearDrop() {
        if(Dropped) {
            Dropped.SetActive(false);
            Destroy(Dropped);
            Dropped=null;
        }
        if(avatar && avatar.Coat) avatar.Coat.SetActive(true);
    }
    void ResetGearAction() {
        FindRig();
        requestedB=0;
        player.State.IsArmAction=false;
        EndAction();
        ClearDrop();
    }
    void OnDestroy() { if(Dropped) Destroy(Dropped); }
    void SpawnDrop(Vector3 point) {
        if(Dropped) return;
        Dropped=Instantiate(AssetReferencer.Catalog.DroppedCoat,point,transform.rotation);
        var area=Dropped.GetComponentInChildren<InteractAreaController>(true);
        if(area) {
            area.onInteract=()=>{ if(Dropped) BeginAction(10000); };
            area.gameObject.SetActive(true);
        }
        if(avatar.Coat) avatar.Coat.SetActive(false);
    }
    // Animation events 0x18064c7c0 / 0x18064c820 / 0x18064d8b0
    public void FinishAction(int id) {
        if(ActiveAction!=id) return;
        if(id==10011) ChangeItemNum(0,1);
        if(id==10004) SpawnDrop(transform.position);
        if(id==10000) {
            ClearDrop();
            var c=GetComponentInChildren<CoatController>(true);
            c.ForceSetClothesStateBlend(AssetReferencer.Catalog.MClothes.Get(0).ClothesStateAAfterPick,10);
            SyncCoat(c);
        }
        EndAction();
    }
    void Update() {
        if(Time.timeScale>0f) AdvanceClothing(Time.deltaTime/Time.timeScale);
        if(!player || player.PlayerState!=0 || Time.timeScale==0) return;
        if(!ExternalInventory && Input.GetKeyDown(KeyCode.I)) inventoryOpen=!inventoryOpen;
    }
    // Temporary inventory view until the original menu is wired.
    void OnGUI() {
        if(!inventoryOpen) return;
        GUILayout.BeginArea(new Rect(20,80,250,300),GUI.skin.box);
        GUILayout.Label("Inventory  [I]");
        foreach(var row in AssetReferencer.Catalog.MItem.records) {
            if(!row || Count(row.Type)==0) continue;
            GUI.enabled=row.Type==0 && ActiveAction==0;
            if(GUILayout.Button(row.NameKey+" x "+Count(row.Type)) && TryUseWater()) inventoryOpen=false;
            GUI.enabled=true;
        }
        GUILayout.EndArea();
    }
}




