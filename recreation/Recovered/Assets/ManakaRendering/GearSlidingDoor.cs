using UnityEngine;

// Two offset tracks slide into the same wall pocket. Each leaf owns its
// collision box, so player movement and the camera see the same aperture.
public sealed class GearSlidingDoor : MonoBehaviour {
    public string label;
    public Transform first,second;
    public float width,pocket;
    Vector3 homeA,homeB;
    bool opened;
    float progress,closeDelay;

    void Awake(){
        homeA=first.localPosition;
        homeB=second.localPosition;
    }
    public bool CanToggle(Vector3 feet)=>!opened || !Occupied(feet);

    public float Distance(Vector3 feet){
        var p=transform.InverseTransformPoint(feet);
        if(Mathf.Abs(p.y)>.30f || Mathf.Abs(p.x)>width*.5f+.12f || Mathf.Abs(p.z)>1.08f)
            return float.PositiveInfinity;
        return Mathf.Abs(p.z)+.15f*Mathf.Abs(p.x);
    }
    bool Occupied(Vector3 feet){
        var p=transform.InverseTransformPoint(feet);
        return Mathf.Abs(p.y)<.48f && Mathf.Abs(p.x)<width*.5f+.32f && Mathf.Abs(p.z)<.44f;
    }
    public bool Toggle(Vector3 feet){
        if(!CanToggle(feet))return false;
        closeDelay=0;
        opened=!opened;
        return true;
    }
    public bool RequestOpen(){
        // Only doors opened by the resident are candidates for closing behind him.
        if(!opened)closeDelay=Random.value<.55f?Random.Range(1.2f,3.5f):0;
        opened=true;
        return progress>=1f;
    }
    public bool Tick(Vector3 feet,float dt,Vector3 resident){
        if(!opened && progress>0 && Occupied(feet))opened=true;
        if(!opened && progress>0 && Occupied(resident))opened=true;
        if(opened && closeDelay>0 && progress>=1f && dt>0 &&
           float.IsInfinity(Distance(resident)) && float.IsInfinity(Distance(feet)) &&
           !Occupied(resident) && !Occupied(feet)){
            closeDelay=Mathf.Max(0,closeDelay-dt);
            if(closeDelay==0)opened=false;
        }
        float target=opened?1:0;
        if(progress==target || dt<=0)return false;
        progress=Mathf.MoveTowards(progress,target,dt/.56f);
        float t=progress*progress*(3-2*progress);
        first.localPosition=Vector3.Lerp(homeA,new Vector3(pocket,homeA.y,homeA.z),t);
        second.localPosition=Vector3.Lerp(homeB,new Vector3(pocket,homeB.y,homeB.z),t);
        return true;
    }
}
