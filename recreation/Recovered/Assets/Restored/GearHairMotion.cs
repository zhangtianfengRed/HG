using System;
using UnityEngine;

// Channels and renderer references are serialized by the prefab importer.
// Sample the final animated head after GearLab has followed the player or native rig.
[DefaultExecutionOrder(310)]
public sealed class GearHairMotion : MonoBehaviour {
    [Serializable] public struct Panel {
        public SkinnedMeshRenderer skin;
        public int first;
        public bool Visible=>skin && skin.enabled && !skin.forceRenderingOff && skin.gameObject.activeInHierarchy;
        public void Set(Vector3 value){
            Pair(first,value.x);Pair(first+2,value.y);Pair(first+4,value.z);
        }
        void Pair(int index,float weight){
            skin.SetBlendShapeWeight(index,100f*Mathf.Max(0,weight));
            skin.SetBlendShapeWeight(index+1,100f*Mathf.Max(0,-weight));
        }
    }
    public Panel[] panels;
    [Range(0,1)] public float length;
    Transform head;
    bool sampled;
    Vector3 lastPosition,lastVelocity,offset,speed;
    Quaternion lastRotation;
    float lastScale;

    public void Bind(Transform joint){head=joint;sampled=false;}
    void OnDisable(){sampled=false;}
    void LateUpdate(){
        if(!head)return;
        bool active=false;
        foreach(var p in panels)if(p.Visible){active=true;break;}
        if(!active){sampled=false;return;}
        float dt=Time.deltaTime;
        if(dt<=0)return;
        Vector3 position=head.position;
        Quaternion rotation=head.rotation;
        float scale=Mathf.Max(.01f,Mathf.Abs(head.lossyScale.y));
        Vector3 travel=position-lastPosition;
        if(!sampled || dt>.1f || travel.sqrMagnitude>.35f*.35f*scale*scale ||
           Quaternion.Angle(lastRotation,rotation)>45f || Mathf.Abs(scale-lastScale)>.03f*scale){
            offset=speed=lastVelocity=Vector3.zero;
            sampled=true;
        }else{
            float step=Mathf.Max(dt,.001f);
            var inverse=Quaternion.Inverse(rotation);
            var velocity=Vector3.ClampMagnitude(travel/(scale*step),5f);
            var acceleration=Vector3.ClampMagnitude(inverse*(velocity-lastVelocity)/step,24f);
            lastVelocity=velocity;
            var delta=Quaternion.Inverse(lastRotation)*rotation;
            // For small steps 2 * quaternion.xyz approximates angular displacement.
            var angular=new Vector3(delta.x,delta.y,delta.z)*((delta.w<0?-2f:2f)/step);
            var gravity=inverse*Vector3.down;
            var goal=new Vector3(.55f*gravity.x-.024f*acceleration.x-.13f*angular.z,
                                 .55f*gravity.z-.024f*acceleration.z+.13f*angular.x,
                                 -.22f*angular.y);
            goal=Vector3.ClampMagnitude(goal,1);
            float stiffness=Mathf.Lerp(320f,116f,length);
            float damping=Mathf.Lerp(22f,12f,length);
            int count=Mathf.CeilToInt(dt*120f);
            float h=dt/count;
            for(int i=0;i<count;i++){
                speed+=((goal-offset)*stiffness-speed*damping)*h;
                offset=Vector3.ClampMagnitude(offset+speed*h,1);
            }
        }
        lastPosition=position;lastRotation=rotation;lastScale=scale;
        foreach(var p in panels)if(p.Visible)p.Set(offset);
    }
}
