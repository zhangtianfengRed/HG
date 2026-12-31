using UnityEngine;

public sealed partial class SourceWardrobe {
    struct Drape {
        public SkinnedMeshRenderer skin;
        public int turn,trail;
        public float upper;
        public void Drive(Vector2 lower,Vector2 torso){
            if(!skin || !skin.enabled || skin.forceRenderingOff)return;
            Vector2 response=Vector2.Lerp(lower,torso,upper)*100f;
            skin.SetBlendShapeWeight(turn,Mathf.Max(0,response.x));
            skin.SetBlendShapeWeight(turn+1,Mathf.Max(0,-response.x));
            skin.SetBlendShapeWeight(trail,Mathf.Max(0,response.y));
            skin.SetBlendShapeWeight(trail+1,Mathf.Max(0,-response.y));
        }
    }
    struct FabricSpring {
        Vector3 position,velocity;
        Quaternion rotation;
        Vector2 rate;
        public Vector2 offset;
        public bool Jumped(Transform joint,float scale)=>
            (joint.position-position).sqrMagnitude>.36f*scale*scale ||
            Quaternion.Angle(rotation,joint.rotation)>55f;
        public void Sample(Transform joint,Transform root,float scale,float dt,bool reset,bool hold,float stiffness,float damping){
            if(reset){
                rate=offset=Vector2.zero;
                velocity=Vector3.zero;
            }else if(!hold){
                float seconds=Mathf.Max(.001f,dt);
                var v=Vector3.ClampMagnitude((joint.position-position)/(scale*seconds),6f);
                var local=root.InverseTransformDirection(v);
                var accel=root.InverseTransformDirection(v-velocity)/seconds;
                // World-space joint rotation includes in-place twists even when the
                // character controller never turns. Use the shortest arc across 360°.
                var delta=joint.rotation*Quaternion.Inverse(rotation);
                delta.ToAngleAxis(out float angle,out var axis);
                var spin=angle<.001f || angle>359.999f?Vector3.zero:
                    root.InverseTransformDirection(axis)*(Mathf.DeltaAngle(0,angle)/seconds);
                float turn=-spin.y*.0013f+spin.z*.00065f-accel.x*.019f;
                float trail=.105f*local.z+.019f*accel.z+.012f*accel.y-spin.x*.001f;
                var target=Vector2.ClampMagnitude(new Vector2(turn,trail),.85f);
                int steps=Mathf.CeilToInt(dt*100);
                float h=dt/steps;
                for(int i=0;i<steps;i++){
                    rate+=(stiffness*(target-offset)-damping*rate)*h;
                    offset=Vector2.ClampMagnitude(offset+rate*h,1f);
                }
                velocity=v;
            }
            position=joint.position;rotation=joint.rotation;
        }
    }
    bool dynamicsReady;
    FabricSpring hipFabric,chestFabric;
    Transform trackedHip,trackedChest;
    // All outfits share the same two samples. The imported displacement fields
    // already pin seams, contact points and fitted regions.
    public void UpdateFabric(float dt){
        if(stage==null || !stage.Model || dt<=0)return;
        var root=stage.Model.transform;
        if(!trackedHip)trackedHip=stage.Model.GetBoneTransform(HumanBodyBones.Hips);
        if(!trackedHip)return;
        if(!trackedChest)trackedChest=stage.Model.GetBoneTransform(HumanBodyBones.Chest) ??
            stage.Model.GetBoneTransform(HumanBodyBones.Spine) ?? trackedHip;
        float scale=Mathf.Max(.01f,Mathf.Abs(root.lossyScale.y));
        bool reset=!dynamicsReady || dt>.1f || (local!=null && stage.ResetDrape) ||
            hipFabric.Jumped(trackedHip,scale) || chestFabric.Jumped(trackedChest,scale);
        hipFabric.Sample(trackedHip,root,scale,dt,reset,stage.MotionHeld,300f,19f);
        chestFabric.Sample(trackedChest,root,scale,dt,reset,stage.MotionHeld,420f,27f);
        dynamicsReady=true;
        if(local==null)DriveFabric(hipFabric.offset,chestFabric.offset);
        else foreach(var owner in local.Sources)owner.DriveFabric(hipFabric.offset,chestFabric.offset);
    }
    void DriveFabric(Vector2 lower,Vector2 torso){
        foreach(var item in worn.Values)
            foreach(var panel in item.fabric)panel.Drive(lower,torso);
    }
}
