using UnityEngine;
using ExposureUnnoticed2.Object3D.Player.Scripts;
using ExposureUnnoticed2.Object3D.IngameManager;
using ExposureUnnoticed2.Scripts.Base;

public abstract class GarmentController : MonoBehaviour {
    protected abstract bool Hoodie {get;}
    static readonly int[] coat = {0,1,2,5}, hood = {0,1,2,3,5}, secondary = {10,11};
    int[] Main => Hoodie ? hood : coat;
    public int State {get; private set;}
    public int SubState {get; private set;} = 10;
    public SkinnedMeshRenderer Mesh {get; private set;}
    public readonly SmoothFloat MainBlend = new SmoothFloat(0);
    public readonly SmoothFloat SubBlend = new SmoothFloat(0);
    GearInventory inventory;
    public void Initialize(PlayerClassAccessor accessor) {
        Mesh = GetComponent<SkinnedMeshRenderer>();
        inventory = GetComponentInParent<GearInventory>(true);
        OnPick();
    }
    int Step(int channel,int delta) {
        if(channel!=0 && channel!=1) return -1;
        var seq = channel==0 ? Main : secondary;
        int i = System.Array.IndexOf(seq,channel==0 ? State : SubState)+delta;
        return i>=0 && i<seq.Length ? seq[i] : -1;
    }
    public int GetNextState(int channel=0) => Step(channel,1);
    public int GetPrevState(int channel=0) => Step(channel,-1);
    public bool IsEnoughSkillLevel(int channel=0) {
        int release = channel==1 ? (SubState==10 ? 1 : -1)
            : State==(Hoodie?2:1) ? 2 : State==(Hoodie?3:2) ? 3 : -1;
        if(release==-1) return true;
        var db = AssetReferencer.Catalog;
        var rule = db.MRankRelease.Get(release);
        var rank = rule ? db.MRank.Get(rule.ReleaseRank) : null;
        return inventory && rank && inventory.ExposeExp>=rank.NeedRp;
    }
    public bool TryStep(int channel,bool forward) {
        int next = forward ? GetNextState(channel) : GetPrevState(channel);
        if(next<0 || (forward && !IsEnoughSkillLevel(channel))) return false;
        if(channel==0) State=next; else SubState=next;
        return true;
    }
    public float TransAStateToBlend(int state) {
        int i = System.Array.IndexOf(Main,state);
        if(i<0) throw new System.ArgumentOutOfRangeException(nameof(state));
        return 100f*(Hoodie && i>0 ? i+2 : i);
    }
    public bool ForceSetClothesStateBlend(int a,int b) {
        if(System.Array.IndexOf(Main,a)<0 || (b!=10 && b!=11)) return false;
        State=a; SubState=b;
        OnPick();
        return true;
    }
    public void OnPick() {
        MainBlend.SetImmediate(TransAStateToBlend(State));
        SubBlend.SetImmediate(SubState==11 ? 100 : 0);
        ApplyWeights();
    }
    // CoatController.OnUpdate / SmoothFloat.UpdateTo: base 100 per 0.2 s at 1x.
    public void AdvanceMesh(float seconds) {
        if(seconds<=0) return;
        float a=TransAStateToBlend(State), b=SubState==11 ? 100 : 0;
        if(MainBlend.Current==a && SubBlend.Current==b) return;
        MainBlend.SetImmediate(Mathf.MoveTowards(MainBlend.Current,a,500f*seconds));
        SubBlend.SetImmediate(Mathf.MoveTowards(SubBlend.Current,b,500f*seconds));
        ApplyWeights();
    }
    void Weight(int index,float value) {
        if(Mesh && Mesh.sharedMesh && index<Mesh.sharedMesh.blendShapeCount)
            Mesh.SetBlendShapeWeight(index,Mathf.Clamp(value,0,100));
    }
    void ApplyWeights() {
        float a=MainBlend.Current;
        if(Hoodie) {
            Weight(10,Mathf.Min(a-200,400-a));
            Weight(11,Mathf.Min(a-300,500-a));
            Weight(15,a-400);
            Weight(13,SubBlend.Current);
        } else {
            Weight(1,100-a); Weight(2,a); Weight(3,a-100);
            Weight(7,Mathf.Min(2*a,200-2*a));
            Weight(4,SubBlend.Current);
        }
    }
}

