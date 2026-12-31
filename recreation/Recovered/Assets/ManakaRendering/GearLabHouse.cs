using UnityEngine;

// Lazy reference for the inspection scene. The full prefab stays independently placeable.
public sealed class GearLabHouse : ScriptableObject {
    public GameObject prefab;

    internal sealed class Stage {
        readonly struct Room {
            public readonly string name;
            public readonly Vector3 floor,window;
            public readonly float yaw;
            public Room(string label,float x,float y,float z,float heading,float wx,float wy,float wz){
                name=label;floor=new Vector3(x,y,z);yaw=heading;
                window=new Vector3(wx,wy,wz);
            }
        }
        // Standing marks in prefab metres. Orient the room once when picked, never during orbit.
        static readonly Room[] Rooms={
            // Last three coordinates are a point on the side window or entrance sidelight.
            new Room("一楼 客厅",-4.004f,.464f,4.284f,-26f,-6.3f,2.21f,2.688f),
            new Room("一楼 餐厨",-1.708f,.45f,6.608f,150f,-6.3f,2.22f,7.35f),
            new Room("一楼 和室",2.674f,.512f,3.29f,175f,3.815f,2.21f,-1.68f),
            new Room("一楼 玄关",-0.742f,.45f,2.7244f,232f,0.182f,1.96f,0.014f),
            new Room("二楼 主卧",-3.724f,3.35f,1.0808f,-16f,-6.3f,5.17f,2.688f),
            new Room("二楼 书房",3.052f,3.364f,2.17f,-110f,6.3f,5.15f,1.092f),
            new Room("二楼 次卧",-3.234f,3.364f,6.468f,40f,-6.3f,5.18f,7.35f)
        };
        readonly GameObject root;
        public GearHusband Husband {get;}
        readonly MeshRenderer[] surfaces;
        readonly GearFurnitureSpot[] spots;
        readonly GearSlidingDoor[] doors;
        readonly MaterialPropertyBlock lighting=new MaterialPropertyBlock();
        static readonly int Origin=Shader.PropertyToID("_RoomOrigin");
        static readonly int ViewAxis=Shader.PropertyToID("_RoomView");
        static readonly int Left=Shader.PropertyToID("_LeftContact");
        static readonly int Right=Shader.PropertyToID("_RightContact");
        int index;
        bool align;
        readonly RaycastHit[] hits=new RaycastHit[96];
        float arm;
        public bool UseFade {get;private set;}=true;
        public void SetFade(bool enabled){
            UseFade=enabled;
            arm=0;
            EndView();
        }
        public string Label=>Rooms[index].name;
        public Vector3 WindowPosition=>root.transform.TransformPoint(Rooms[index].window);
        public Stage(){
            var house=Resources.Load<GearLabHouse>("GearLabHouse");
            if(!house || !house.prefab)throw new System.InvalidOperationException("缺少住宅预制体");
            root=Object.Instantiate(house.prefab);
            root.SetActive(false);
            surfaces=root.GetComponentsInChildren<MeshRenderer>(true);
            spots=root.GetComponentsInChildren<GearFurnitureSpot>(true);
            doors=root.GetComponentsInChildren<GearSlidingDoor>(true);
            var resident=Resources.Load<GameObject>("GearHusband");
            if(resident)Husband=Object.Instantiate(resident,root.transform,false).GetComponent<GearHusband>();
            if(Husband)Husband.Configure(doors,spots);else Debug.LogError("住宅缺少丈夫 NPC 预制体或组件");
        }
        public void Select(int delta){
            index=(index+Rooms.Length+delta)%Rooms.Length;
            align=true;
            arm=0;
        }
        public void Hide(){root.SetActive(false);}
        public bool NeedsPlacement=>align;
        public Vector3 Place(float cameraYaw){
            var room=Rooms[index];
            var rotation=Quaternion.Euler(0,cameraYaw+room.yaw,0);
            var anchor=new Vector3(0,room.floor.y-.45f,0);
            root.transform.SetPositionAndRotation(anchor-rotation*room.floor,rotation);
            root.SetActive(true);
            Physics.SyncTransforms();
            align=false;
            var spawn=anchor+Vector3.up*.025f;
            if(Husband)Husband.UpdateFloorShadow(spawn);
            return spawn;
        }
        public void SlideDoors(Vector3 feet,float dt){
            bool moved=false;
            foreach(var door in doors)moved|=door.Tick(feet,dt,Husband?Husband.transform.position:feet);
            if(moved)Physics.SyncTransforms();
        }
        public GearSlidingDoor NearbyDoor(Vector3 feet){
            GearSlidingDoor nearest=null;
            float best=float.PositiveInfinity;
            foreach(var door in doors){
                float d=door.Distance(feet);
                if(d>=best)continue;
                var origin=feet+Vector3.up;
                var local=door.transform.InverseTransformPoint(origin);
                local.x=Mathf.Clamp(local.x,-door.width*.46f,door.width*.46f);
                local.z=0;
                if(Physics.Linecast(origin,door.transform.TransformPoint(local),out var hit,1<<2,QueryTriggerInteraction.Ignore)
                   && !hit.transform.IsChildOf(door.transform))continue;
                nearest=door;best=d;
            }
            return nearest;
        }
        public GearFurnitureSpot Nearby(Vector3 feet){
            GearFurnitureSpot nearest=null;
            float best=float.PositiveInfinity;
            foreach(var spot in spots){
                if(Husband && Husband.UsingSofa && spot.label=="客厅沙发")continue;
                float d=spot.Distance(feet);
                if(d>=best)continue;
                // Only a wall or door should block a seat. Cast above chair backs.
                var origin=feet+Vector3.up*1.22f;
                var target=spot.transform.position;
                target.y=origin.y;
                if(Physics.Linecast(origin,target,out var hit,1<<2,QueryTriggerInteraction.Ignore)
                    && hit.transform.IsChildOf(root.transform))continue;
                best=d;
                nearest=spot;
            }
            return nearest;
        }
        public void Frame(Camera lens,Animator actor,Vector3 center,Vector3 focus,Vector4 left,Vector4 right){
            var front=Vector3.ProjectOnPlane(-lens.transform.forward,Vector3.up).normalized;
            var anchor=actor ? actor.transform.position : center;
            if(UseFade)ProjectPose(lens,actor,center,focus);
            anchor.y=0;
            lighting.SetVector(Origin,anchor);
            lighting.SetVector(ViewAxis,front);
            lighting.SetVector(Left,left);
            lighting.SetVector(Right,right);
            foreach(var r in surfaces)r.SetPropertyBlock(lighting);
        }
        // Camera-space slopes match the fragment ray at every zoom and viewport width.
        // Order matches the segment pairs in GearLabInterior.
        static readonly HumanBodyBones[] Joints={
            HumanBodyBones.Head,HumanBodyBones.Chest,HumanBodyBones.Hips,
            HumanBodyBones.LeftLowerLeg,HumanBodyBones.LeftFoot,
            HumanBodyBones.RightLowerLeg,HumanBodyBones.RightFoot,
            HumanBodyBones.LeftLowerArm,HumanBodyBones.LeftHand,
            HumanBodyBones.RightLowerArm,HumanBodyBones.RightHand
        };
        static readonly float[] Radii={.42f,.52f,.46f,.33f,.29f,.33f,.29f,.27f,.26f,.27f,.26f};
        static readonly int PoseId=Shader.PropertyToID("_GearRoomPose");
        static readonly int BoundsId=Shader.PropertyToID("_GearRoomBounds");
        static readonly int FadeId=Shader.PropertyToID("_GearRoomFade");
        readonly Transform[] joints=new Transform[Joints.Length];
        readonly Vector4[] pose=new Vector4[Joints.Length];
        Animator subject;
        Vector4 bounds,fade;
        void ProjectPose(Camera lens,Animator actor,Vector3 center,Vector3 focus){
            if(subject!=actor){
                subject=actor;
                bool human=actor && actor.avatar && actor.avatar.isValid && actor.isHuman;
                for(int i=0;i<joints.Length;i++)joints[i]=human?actor.GetBoneTransform(Joints[i]):null;
                if(human && !joints[1])joints[1]=actor.GetBoneTransform(HumanBodyBones.Spine);
            }
            var view=lens.worldToCameraMatrix;
            float range=Mathf.Max(.1f,-view.MultiplyPoint3x4(center).z);
            float near=lens.nearClipPlane;
            float end=Mathf.Clamp(.65f*range,near+.05f,.56f);
            fade=new Vector4(near+.27f*(end-near),end,float.PositiveInfinity,0);
            bounds=new Vector4(float.PositiveInfinity,float.PositiveInfinity,float.NegativeInfinity,float.NegativeInfinity);
            for(int i=0;i<pose.Length;i++){
                bool foot=i==4 || i==6;
                Vector3 fallback=foot?center-Vector3.up*.78f:center;
                Vector3 world=joints[i]?joints[i].position:(i==0?focus:fallback);
                // Keep the floor solid, without using raised feet as a cut-off
                // across the shoulders when reclining or lying on a bed.
                if(foot || i<=2)fade.z=Mathf.Min(fade.z,world.y-(foot?.045f:.18f));
                var p=view.MultiplyPoint3x4(world);
                float depth=-p.z;
                // Joints behind the camera must not project back into a close-up.
                if(depth<=near){pose[i]=Vector4.zero;continue;}
                float inv=1f/depth;
                var q=new Vector4(p.x*inv,p.y*inv,inv,Radii[i]*inv);
                pose[i]=q;
                bounds.x=Mathf.Min(bounds.x,q.x-q.w);
                bounds.y=Mathf.Min(bounds.y,q.y-q.w);
                bounds.z=Mathf.Max(bounds.z,q.x+q.w);
                bounds.w=Mathf.Max(bounds.w,q.y+q.w);
                fade.w=Mathf.Max(fade.w,depth);
            }
        }
        public void BeginView(){
            if(!UseFade)return;
            Shader.SetGlobalVectorArray(PoseId,pose);
            Shader.SetGlobalVector(BoundsId,bounds);
            Shader.SetGlobalVector(FadeId,fade);
        }
        public static void EndView()=>Shader.SetGlobalVector(FadeId,Vector4.zero);
        // Original collision camera. Only called when the user selects it.
        public void Resolve(Camera lens,Vector3 center,float fov){
            var view=lens.transform;
            Vector3 delta=view.position-center;
            float requested=delta.magnitude;
            if(requested<.001f)return;
            var direction=delta/requested;
            // Enclose the near plane even when the lens widens in a small room.
            float halfHeight=lens.nearClipPlane*Mathf.Tan(34f*Mathf.Deg2Rad);
            float radius=Mathf.Max(.115f,.035f+halfHeight*Mathf.Sqrt(1f+lens.aspect*lens.aspect));
            float clearance=requested;
            int count=Physics.SphereCastNonAlloc(center,radius,direction,hits,requested,1<<2,QueryTriggerInteraction.Ignore);
            for(int i=0;i<count;i++){
                var hit=hits[i];
                if(hit.collider.transform.IsChildOf(root.transform))
                    clearance=Mathf.Min(clearance,Mathf.Max(.02f,hit.distance-.035f));
            }
            // Retract immediately. Dampen only the return from an obstruction.
            arm=arm<=0 || clearance<arm ? clearance : Mathf.MoveTowards(arm,clearance,5f*Time.unscaledDeltaTime);
            view.position=center+direction*arm;
            float halfTan=Mathf.Tan(fov*.5f*Mathf.Deg2Rad);
            lens.fieldOfView=Mathf.Clamp(2*Mathf.Rad2Deg*Mathf.Atan(halfTan*requested/arm),fov,68f);
        }
        public void Dispose(){
            if(root){Hide();Object.Destroy(root);}
        }
    }
}

