using UnityEngine;
using System.Linq;
using ExposureUnnoticed2.Object3D.Player.Scripts;
using ExposureUnnoticed2.Object3D.Player.Scripts.Clothes;
using ExposureUnnoticed2.Object3D.Player.Scripts.Costume;
using ExposureUnnoticed2.Object3D.IngameManager;
using ExposureUnnoticed2.Scripts.Save;
public static class GearChecks {
    static void Check(bool ok,string name) { if(!ok) throw new System.Exception("GearChecks "+name); }
    static void Play(GearInventory g,int id,string clip) {
        Check(g.ActiveAction==id,"start "+id);
        var anim=g.GearAnimator;
        bool seen=false;
        for(int i=0;i<600 && g.ActiveAction!=0;i++) {
            g.AdvanceClothing(1f/60f);
            anim.Update(1f/60f);
            for(int layer=0;layer<anim.layerCount;layer++)
                foreach(var info in anim.GetCurrentAnimatorClipInfo(layer))
                    if(info.clip.name==clip) seen=true;
        }
        Debug.Log($"GearChecks playback {id} {clip} seen={seen} remaining={g.ActiveAction}");
        Check(seen && g.ActiveAction==0,"event "+id);
        for(int i=0;i<30;i++) anim.Update(1f/60f);
    }
    public static void Run(PlayerController pc) {
        var db=AssetReferencer.Catalog;
        int parts=db.MCosplay.records.SelectMany(x=>x.PartsRecords).Count(x=>x);
        Debug.Log($"GearChecks items={db.MItem.records.Count(x=>x)} clothes={db.MClothes.clothes.Count(x=>x)} costumes={db.MCostume.records.Count(x=>x)} cosplay={db.MCosplay.records.Count(x=>x)} parts={parts}");
        var controllers=pc.GetComponentsInChildren<CosplayController>(true);
        Debug.Log($"GearChecks real controllers={controllers.Length} slots={controllers.Sum(x=>x.parts.Length)} objects={controllers.SelectMany(x=>x.parts).Count(x=>x)}");
        var avatar=pc.GetComponentsInChildren<PlayerAvatarObjectReferencer>(true).First(x=>x.CosplayParent);
        Check(avatar.CosplayControllers.Length==21 && parts==188 && db.MItem.records.Count(x=>x)==18,"catalog");
        foreach(var series in db.MCosplay.records) {
            var controller=avatar.CosplayControllers[series.Type];
            Check(controller && controller.parts.Length==series.PartsRecords.Length && controller.parts.All(x=>x),"series "+series.Type);
            for(int i=0;i<controller.parts.Length;i++) {
                var part=controller.parts[i];
                bool before=part.activeSelf;
                try {
                    controller.SetActiveParts(i,!before);
                    Check(part.activeSelf!=before && controller.IsActiveParts(i)==part.activeInHierarchy,"slot "+i);
                } finally { controller.SetActiveParts(i,before); }
            }
        }
        var stockings=avatar.GetComponentsInChildren<SkinnedMeshRenderer>(true).Where(x=>x.name.StartsWith("Selestia_costume_stocking (")).ToArray();
        Check(stockings.Length==9 && stockings.All(x=>x.sharedMesh && x.sharedMaterial && x.sharedMaterial.shader.isSupported && x.sharedMaterial.mainTexture),"stocking textures");
        Debug.Log("GearChecks stockings PASS "+stockings.Length+" texture="+stockings[0].sharedMaterial.mainTexture.name);
        Debug.Log("GearChecks real indexed parts PASS");
        var c=pc.GetComponentInChildren<CoatController>(true);
        var g=pc.GetComponent<GearInventory>();
        var old=new SaveData();
        g.Capture(old);
        int action=pc.State.TransAction;
        int current=pc.State.CurrentActionType;
        bool busy=pc.State.IsPeeing;
        var obj=new GameObject("GearChecks");
        try {
            g.Restore(new SaveData());
            Check(c && c.Mesh && c.Mesh.sharedMesh.blendShapeCount>7,"mesh");
            Check(c.GetPrevState()==-1 && c.Mesh.GetBlendShapeWeight(1)==100 && c.TryStep(0,true) && c.Mesh.GetBlendShapeWeight(2)==0,"initial");
            g.AdvanceClothing(.1f);
            Check(c.Mesh.GetBlendShapeWeight(2)==50 && c.Mesh.GetBlendShapeWeight(7)==100 && g.GearAnimator.GetFloat("CoatState")==.5f,"half open");
            g.AdvanceClothing(.1f);
            Check(c.Mesh.GetBlendShapeWeight(2)==100 && c.Mesh.GetBlendShapeWeight(7)==0,"full step");
            Check(c.TryStep(0,false),"close");
            g.AdvanceClothing(.1f);
            Check(c.Mesh.GetBlendShapeWeight(1)==50,"half close");
            Check(c.TryStep(0,true),"reverse");
            g.AdvanceClothing(.1f);
            Debug.Log("GearChecks smooth PASS");
            Check(!c.TryStep(0,true) && !c.TryStep(1,true),"locked");
            g.ExposeExp=300;
            Check(c.TryStep(1,true),"secondary start");
            g.AdvanceClothing(.2f);
            Check(c.Mesh.GetBlendShapeWeight(4)==100 && !c.TryStep(1,true),"secondary");
            g.ExposeExp=1500;
            Check(c.TryStep(0,true) && c.State==2 && !c.TryStep(0,true),"second");
            g.ExposeExp=5000;
            Check(c.TryStep(0,true) && c.State==5 && c.GetNextState()==-1 && c.TryStep(0,false),"last");
            var h=obj.AddComponent<HoodieController>();
            foreach(int id in new[]{1,2,3,5}) Check(h.GetNextState()==id && h.ForceSetClothesStateBlend(id,10),"hood");
            var p=obj.AddComponent<CosplayController>();
            p.parts=new[]{new GameObject(),new GameObject()};
            foreach(var part in p.parts) part.transform.SetParent(obj.transform);
            p.SetActiveParts(0,false);
            Check(!p.IsActiveParts(0) && p.IsActiveParts(1),"parts");
            obj.SetActive(false);
            Check(!p.IsActiveParts(1),"parent");
            g.ChangeItemNum(10000,3); g.ChangeItemNum(10000,1);
            Check(g.Count(10000)==1 && !g.TryUseWater(),"counts");
            Check(g.TryBuyWater() && g.Count(0)==0,"before vending event");
            Play(g,10011,"BuyFromMachine");
            Check(g.Count(0)==1,"vending event");
            g.ChangeItemNum(0,1);
            pc.State.IsPeeing=true;
            Check(!g.TryUseWater() && g.Count(0)==2,"busy");
            pc.State.IsPeeing=false;
            Check(g.TryUseWater() && pc.State.TransAction==10012 && g.PendingMoisture==1.01f,"water");
            Check(!g.TryUseWater() && g.Count(0)==1,"busy drinking");
            Play(g,10012,"DrinkWater");
            var save=new SaveData();
            g.Capture(save); g.Restore(new SaveData());
            g.Restore(JsonUtility.FromJson<SaveData>(JsonUtility.ToJson(save)));
            Check(g.Count(0)==1 && g.Count(10000)==1 && c.State==2 && c.SubState==11 && g.ExposeExp==5000,"reload");
            for(int i=0;i<100;i++) { g.AdvanceClothing(1f/60f); g.GearAnimator.Update(1f/60f); }
            g.HandleClothing(false,true,false);
            Check(c.SubState==11 && pc.State.IsArmAction,"close staged");
            for(int i=0;i<100;i++) { g.AdvanceClothing(1f/60f); g.GearAnimator.Update(1f/60f); }
            Check(!pc.State.IsArmAction,"end close");
            Check(c.State==1 && c.SubState==10,"dual close");
            g.HandleClothing(true,true,true);
            Check(c.State==2 && c.SubState==10,"priority");
            pc.State.CurrentActionType=10004;
            g.HandleClothing(false,false,true);
            Check(c.SubState==10,"block B during drop");
            pc.State.CurrentActionType=current;
            pc.State.TransAction=10004;
            g.HandleClothing(false,false,true);
            Check(c.SubState==10 && pc.State.IsArmAction,"open staged");
            for(int i=0;i<100;i++) { g.AdvanceClothing(1f/60f); g.GearAnimator.Update(1f/60f); }
            Check(c.SubState==11 && !pc.State.IsArmAction,"open B");
            Debug.Log("GearChecks arm events PASS");
            g.HandleClothing(true,false,false);
            Check(!g.Dropped,"early drop");
            Play(g,10004,"DropCoat");
            Check(g.Dropped && !avatar.Coat.activeSelf,"drop");
            var dropSave=new SaveData();
            g.Capture(dropSave);
            g.Restore(JsonUtility.FromJson<SaveData>(JsonUtility.ToJson(dropSave)));
            Check(g.Dropped && g.Dropped.transform.position==dropSave.dropPosition && !avatar.Coat.activeSelf,"reload drop");
            var area=g.Dropped.GetComponentInChildren<ExposureUnnoticed2.Object3D.InteractArea.InteractAreaController>(true);
            area.Interact();
            Play(g,10000,"PickClothes");
            Check(!g.Dropped && avatar.Coat.activeSelf && c.State==2 && c.SubState==10,"pick");
            Debug.Log("GearChecks PASS");
        } finally {
            g.Restore(old); pc.State.CurrentActionType=current; pc.State.IsPeeing=busy; pc.State.TransAction=action;
            Object.Destroy(obj);
        }
    }
}








