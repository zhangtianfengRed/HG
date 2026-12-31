using UnityEngine;
using ExposureUnnoticed2.Object3D.Player.Scripts;
using ExposureUnnoticed2.Object3D.Player.Scripts.Clothes;
using ExposureUnnoticed2.Object3D.IngameManager;
using ExposureUnnoticed2.Scripts.Save;
using System.Collections.Generic;

public sealed partial class GearInventory : MonoBehaviour {
    readonly Dictionary<int,int> counts = new Dictionary<int,int>();
    PlayerController player;
    public int ExposeExp;
    public float PendingMoisture {get; private set;}
    public void Bind(PlayerController owner) {
        player=owner;
        var c=owner.GetComponentInChildren<CoatController>(true);
        if(c) SyncCoat(c);
    }
    // PlayerClothesAction.OnUpdate 0x1806652e8, priority and dual close.
    public void HandleClothing(bool openA,bool close,bool openB) {
        var ui=InGameUiManager.Instance;
        if(!player || player.PlayerState!=0 || (ui && ui.IsOpenSomeCancelInputUi)) return;
        var coat=GetComponentInChildren<CoatController>(true);
        if(!coat || ActiveAction!=0 || player.State.IsArmAction || coat.State==5) return;
        int previous=coat.State;
        if(openA) coat.TryStep(0,true);
        else if(close) {
            coat.TryStep(0,false);
            RequestArm(coat,false);
        } else if(openB && player.State.CurrentActionType!=10004) RequestArm(coat,true);
        if(previous!=5 && coat.State==5 && !BeginAction(10004)) {
            coat.ForceSetClothesStateBlend(previous,coat.SubState);
            SyncCoat(coat);
        }
    }
    public int Count(int id) => counts.TryGetValue(id,out int n) ? n : 0;
    public bool ChangeItemNum(int id,int delta) {
        var row=AssetReferencer.Catalog.MItem.Get(id);
        if(!row) return false;
        long n=row.IsValuables && delta>0 ? 1 : (long)Count(id)+delta;
        if(n<0 || n>int.MaxValue) return false;
        counts[id]=(int)n;
        return true;
    }
    // MItem.UseItemProcess 0x1804842f1. MCommon.asset AddMoistureWater.
    public bool TryUseWater() {
        if(!player || !player.State || player.State.IsPeeing || Count(0)<1 || !BeginAction(10012)) return false;
        ChangeItemNum(0,-1);
        PendingMoisture+=1.01f;
        return true;
    }
    public void Capture(SaveData d) {
        d.gearVersion=1;
        d.hasDrop=Dropped;
        if(Dropped) d.dropPosition=Dropped.transform.position;
        var coat=GetComponentInChildren<CoatController>(true);
        d.clothesA=coat ? coat.State : 0;
        d.clothesB=coat ? coat.SubState : 10;
        d.exposeExp=ExposeExp;
        d.pendingMoisture=PendingMoisture;
        var pairs=new List<int>();
        foreach(var pair in counts) {
            if(pair.Value==0) continue;
            pairs.Add(pair.Key); pairs.Add(pair.Value);
        }
        d.itemCounts=pairs.ToArray();
    }
    public void Restore(SaveData d) {
        ResetGearAction();
        counts.Clear();
        ExposeExp=d.gearVersion==1 ? d.exposeExp : 0;
        PendingMoisture=d.gearVersion==1 ? d.pendingMoisture : 0;
        var coat=GetComponentInChildren<CoatController>(true);
        if(coat && (d.gearVersion!=1 || !coat.ForceSetClothesStateBlend(d.clothesA,d.clothesB)))
            coat.ForceSetClothesStateBlend(0,10);
        if(coat) {
            SyncCoat(coat);
            if(coat.State==5) SpawnDrop(d.hasDrop ? d.dropPosition : transform.position);
        }
        if(d.gearVersion!=1 || d.itemCounts==null) return;
        for(int i=0;i+1<d.itemCounts.Length;i+=2)
            if(d.itemCounts[i+1]>0) ChangeItemNum(d.itemCounts[i],d.itemCounts[i+1]);
    }
}





