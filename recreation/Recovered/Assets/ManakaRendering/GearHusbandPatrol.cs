using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Playables;

public sealed partial class GearHusband {
    // House-local shoe heights. Each mark connects to its parent in both directions.
    struct Mark {
        public int parent;
        public Vector3 point;
        public float yaw;
        public Mark(int parent,float x,float y,float z,float yaw=float.NaN){
            this.parent=parent;point=new Vector3(x,y+.017f,z);this.yaw=yaw;
        }
    }
    static readonly Mark[] marks={
        new Mark(-1,-5.08f,.464f,4.18f,90), // 0 living room
        new Mark(0,-3.21f,.464f,4.46f),
        new Mark(1,-3.21f,.464f,2.45f,-90), // 2 sofa
        new Mark(1,-.77f,.45f,4.46f),
        new Mark(3,-.77f,.45f,2.46f,180), // 4 entrance
        new Mark(4,.86f,.45f,2.46f),
        new Mark(5,.96f,.45f,1.43f),
        new Mark(6,1.58f,.45f,1.43f),
        new Mark(7,1.84f,.512f,1.43f),
        new Mark(8,2.32f,.512f,1.43f),
        new Mark(9,2.32f,.512f,3.51f,120), // 10 tatami
        new Mark(3,-.53f,.45f,5.98f),
        new Mark(11,-.42f,.45f,6.96f),
        new Mark(12,-2.23f,.45f,6.96f,270), // 13 dining
        new Mark(12,-.42f,.45f,9.14f),
        new Mark(14,2.52f,.45f,9.14f,90), // 15 laundry
        new Mark(15,2.52f,.45f,8.32f),
        new Mark(16,3.82f,.45f,8.32f),
        new Mark(17,3.82f,.45f,6.34f,90), // 18 bathroom
        new Mark(5,.72f,.45f,2.594f),
        new Mark(19,.72f,3.35f,8.194f), // 20 stairs
        new Mark(20,.72f,3.35f,9.14f),
        new Mark(21,3.53f,3.35f,9.14f,125), // 22 upper bathroom
        new Mark(21,-.76f,3.35f,9.14f),
        new Mark(23,-.76f,3.35f,6.76f),
        new Mark(24,-3.52f,3.364f,6.76f,200), // 25 second bedroom
        new Mark(24,-.76f,3.35f,3.68f),
        new Mark(26,-2.34f,3.35f,3.68f),
        new Mark(27,-2.34f,3.35f,1.47f),
        new Mark(28,-4.47f,3.35f,1.47f,15), // 29 master bedroom
        new Mark(26,-.76f,3.35f,1.71f),
        new Mark(30,3.36f,3.364f,1.71f,160), // 31 study
        new Mark(0,-5.08f,.45f,8.47f,180), // 32 kitchen
        new Mark(0,-5.08f,.464f,1.88f,85),
        new Mark(32,-2.23f,.45f,8.47f), // 34 kitchen bypass to dining
        new Mark(31,3.08f,3.35f,3.78f,90),
        new Mark(25,-3.67f,3.35f,8.04f,270),
        new Mark(28,-2.44f,3.35f,2.6f,270),
        new Mark(9,2.48f,.512f,.2f,90),
        new Mark(10,4.78f,.512f,3.76f,230),
        new Mark(31,4.16f,3.35f,1.16f,180)
    };

    const int BypassStart=13,BypassEnd=34;
    readonly Stack<int> route=new Stack<int>();
    readonly float[] cost=new float[marks.Length];
    readonly int[] previous=new int[marks.Length],lastVisit=new int[marks.Length];
    readonly bool[] settled=new bool[marks.Length];
    int visit;
    float restYaw,lookAfter;
    bool sitting;
    readonly GearSlidingDoor[] portals=new GearSlidingDoor[marks.Length];
    GearFurnitureSpot sofa;
    public AnimationClip SeatClip {get;set;}
    public bool UsingSofa=>seatBlend>0 || sitting;
    int current,destination,next;
    float blocked,seatBlend;
    Vector3 seatOffset;
    Transform hips,head;
    public void Configure(GearSlidingDoor[] doors,GearFurnitureSpot[] spots){
        foreach(var spot in spots)
            if(spot.label=="客厅沙发" && spot.transform.localPosition.z>2.2f)sofa=spot;
        foreach(var door in doors){
            int edge;
            switch(door.label){
                case "客厅":edge=3;break;
                case "和室":portals[8]=door;edge=7;break;
                case "餐厨":edge=13;break;
                case "洗衣间":edge=15;break;
                case "一楼浴室":edge=18;break;
                case "二楼浴室":edge=22;break;
                case "次卧":edge=25;break;
                case "主卧":edge=27;break;
                case "书房":edge=31;break;
                default:continue;
            }
            portals[edge]=door;
        }
    }
    void ResetPatrol(Animator actor){
        head=actor.GetBoneTransform(HumanBodyBones.Head);
        hips=actor.GetBoneTransform(HumanBodyBones.Hips);
        route.Clear();
        System.Array.Clear(lastVisit,0,lastVisit.Length);
        visit=lastVisit[0]=1;
        sitting=false;
        pushLeft=avoidUntil=0;retreating=false;
        restYaw=Random.Range(55f,125f);
        lookAfter=Random.Range(2f,5f);
        current=next=destination=0;
        pause=RestDuration(false);
        blocked=seatBlend=Suspicion=unseen=attention=0;
        Exposed=false;
    }
    static float RestDuration(bool sitting){
        var g=GearRiskRules.Global;
        return sitting?Random.Range(g.minSit,g.maxSit):Random.Range(g.minWait,g.maxWait);
    }
    static bool Connected(int a,int b){
        return marks[a].parent==b || marks[b].parent==a ||
            (Mathf.Min(a,b)==BypassStart && Mathf.Max(a,b)==BypassEnd);
    }
    // Plan once per trip. Penalize an occupied segment, so the kitchen can
    // serve as a second exit when the guest is standing on the living-room path.
    void PlanTrip(Vector3 guest){
        for(int i=0;i<marks.Length;i++){
            cost[i]=float.PositiveInfinity;
            settled[i]=false;
            previous[i]=-1;
        }
        cost[current]=0;
        for(int step=0;step<marks.Length;step++){
            int from=-1;
            for(int i=0;i<marks.Length;i++)
                if(!settled[i] && (from<0 || cost[i]<cost[from]))from=i;
            if(from<0 || float.IsInfinity(cost[from]))break;
            settled[from]=true;
            for(int to=0;to<marks.Length;to++){
                if(settled[to] || !Connected(from,to))continue;
                var edge=marks[to].point-marks[from].point;
                var offset=guest-marks[from].point;
                float t=Mathf.Clamp01(Vector3.Dot(offset,edge)/edge.sqrMagnitude);
                bool occupied=Time.time<avoidUntil && t>0 && (offset-t*edge).sqrMagnitude<.55f;
                float candidate=cost[from]+edge.magnitude*Random.Range(.75f,1.25f)+(occupied?100f:0f);
                if(candidate>=cost[to])continue;
                cost[to]=candidate;
                previous[to]=from;
            }
        }
        // Mix short visits with longer trips. Recently visited rooms can recur,
        // but unvisited ones become more likely as time goes on.
        float total=0;
        bool nearby=Random.value<.46f;
        destination=current;
        for(int i=0;i<marks.Length;i++){
            if(i==current || float.IsNaN(marks[i].yaw) || cost[i]>=100f)continue;
            float weight=Mathf.Clamp(visit-lastVisit[i],1,20);
            if(nearby)weight/=1f+cost[i]*.35f;
            if(i==2 && FreeSeat(guest))weight*=2f;
            total+=weight;
            if(Random.value*total<=weight)destination=i;
        }
        if(current==destination){pause=Random.Range(1f,2.5f);return;}
        for(int i=destination;i!=current;i=previous[i])route.Push(i);
        walkSpeed=Random.Range(.88f,1.26f);
        mixer.GetInput(Walk).SetSpeed(walkSpeed/strideLength);
    }
    void Rest(Vector3 guest,bool passing){
        near=false;
        lastVisit[current]=++visit;
        sitting=!passing && current==2 && FreeSeat(guest) && Random.value<.82f;
        pause=passing?Random.Range(1f,3.2f):RestDuration(sitting);
        restYaw=marks[current].yaw+(sitting?0:Random.Range(-65f,65f));
        lookAfter=Random.Range(2f,5f);
    }
    bool FreeSeat(Vector3 guest){
        return sofa && SeatClip && hips && (guest-sofa.transform.localPosition).sqrMagnitude>1.55f;
    }
    float pushLeft,avoidUntil;
    bool retreating;
    Vector3 pushDirection;
    static bool ClearPush(CharacterController actor,Vector3 direction,float distance){
        var b=actor.bounds;
        float radius=Mathf.Max(b.extents.x,b.extents.z);
        var feet=b.center-Vector3.up*b.extents.y;
        var low=feet+Vector3.up*(radius+.10f);
        var high=b.center+Vector3.up*Mathf.Max(0,b.extents.y-radius);
        if(Physics.CapsuleCast(low,high,radius,direction,distance+.025f,1<<2,QueryTriggerInteraction.Ignore))
            return false;
        // Check support along the displacement and under the leading foot.
        int count=Mathf.CeilToInt((distance+radius)/.14f);
        for(int i=1;i<=count;i++){
            var probe=feet+direction*((distance+radius)*i/count)+Vector3.up*.14f;
            if(!Physics.Raycast(probe,Vector3.down,out var hit,.26f,1<<2,QueryTriggerInteraction.Ignore)
                || hit.normal.y<.85f || hit.distance<.05f)return false;
        }
        return true;
    }
    bool PushAside(CharacterController actor,float dt){
        if(!actor || !actor.enabled || !actor.isGrounded)return false;
        var delta=actor.transform.position-transform.position;
        if(Mathf.Abs(delta.y)>.23f || delta.sqrMagnitude>1.6f ||
            Physics.Linecast(transform.position+Vector3.up*.85f,actor.transform.position+Vector3.up*.85f,
                1<<2,QueryTriggerInteraction.Ignore))return false;
        if(pushLeft<=0){
            Vector3 side=transform.right;
            if(Vector3.Dot(delta,side)<0)side=-side;
            // Prefer the nearer shoulder. A diagonal also lets someone clear a jamb.
            for(int i=0;i<4;i++){
                var dir=(i%2==0?side:-side);
                float offset=Vector3.Dot(delta,dir);
                if(offset<-.12f)continue;
                float length=.82f-offset;
                if(i>=2){
                    dir=(dir+transform.forward*.6f).normalized;
                    length*=1.167f;
                }
                if(!ClearPush(actor,dir,length))continue;
                pushDirection=dir;pushLeft=length;
                break;
            }
        }
        if(pushLeft<=0)return false;
        float amount=Mathf.Min(pushLeft,dt*1.65f);
        if(!ClearPush(actor,pushDirection,amount))return false;
        var before=actor.transform.position;
        actor.Move(pushDirection*amount+Vector3.down*(dt*.15f));
        float moved=Vector3.Dot(actor.transform.position-before,pushDirection);
        if(moved<amount*.4f)return false;
        pushLeft=Mathf.Max(0,pushLeft-moved);
        if(pushLeft<.005f)pushLeft=0;
        return true;
    }
    int Choose(Vector3 guest,float dt,CharacterController movablePlayer){
        var here=transform.localPosition;
        if(seatBlend>0)attention=0;
        if(attention>0){
            attention=Mathf.Max(0,attention-dt);
            var look=lastSeen-here;
            look.y=0;
            Turn(look,dt);
            return Idle;
        }
        if(pause>0){
            if(!sitting && !near && (lookAfter-=dt)<=0){
                restYaw+=Random.Range(35f,105f)*(Random.value<.5f?-1:1);
                lookAfter=Random.Range(3f,7f);
            }
            Turn(Quaternion.Euler(0,restYaw,0)*Vector3.forward,dt);
            pause=Mathf.Max(0,pause-dt);
            if(sitting && FreeSeat(guest) && pause>0){
                return Quaternion.Angle(transform.localRotation,Quaternion.Euler(0,restYaw,0))<3f?Sit:Idle;
            }
            if(sitting && seatBlend>0)pause=0;
            sitting=false;
            var delta=guest-here;
            if(delta.sqrMagnitude<1.5f && CanSee(transform.parent.TransformPoint(guest)+Vector3.up)){
                if(!near){
                    near=true;
                    greeting=greeting==TalkA?TalkB:TalkA;
                    mixer.GetInput(greeting).SetTime(0);
                    speech=(greeting==TalkA?talkA:talkB).length;
                }
                speech-=dt;
                if(speech>0)return greeting;
            }else near=false;
            return Idle;
        }
        if(seatBlend>0)return Idle;
        if(current==next){
            if(route.Count==0)PlanTrip(guest);
            if(route.Count==0)return Idle;
            next=route.Pop();
        }
        var goal=marks[next].point;
        var direction=goal-here;
        direction.y=0;
        if(!Turn(direction,dt))return Idle;
        var door=portals[Mathf.Max(current,next)];
        if(door && !float.IsInfinity(door.Distance(transform.position)) && !door.RequestOpen())return Idle;
        var step=Vector3.MoveTowards(here,goal,dt*walkSpeed);
        if(pushLeft>0 || ((step-guest).sqrMagnitude<.55f && (step-guest).sqrMagnitude<(here-guest).sqrMagnitude)){
            blocked+=dt;
            if(blocked<.16f)return Idle;
            if(blocked<1.4f && PushAside(movablePlayer,dt))return Idle;
            pushLeft=0;
            if(blocked>1.4f){
                retreating=true;
                route.Clear();
                // Retrace this edge without cutting a corner through furniture.
                destination=current;
                current=next;
                next=destination;
                blocked=0;
            }
            return Idle;
        }
        blocked=0;
        transform.localPosition=step;
        if(step==goal){
            current=next;
            if(current==destination){
                if(retreating){
                    retreating=false;
                    avoidUntil=Time.time+8f;
                    restYaw=transform.localEulerAngles.y;
                    pause=Random.Range(.4f,1.2f);
                }
                else Rest(guest,false);
            }else if(!float.IsNaN(marks[current].yaw) && Random.value<.27f){
                if(Random.value<.3f)route.Clear();
                Rest(guest,true);
            }
        }
        return Walk;
    }
    void AlignSeat(int state,float dt){
        if(state!=Sit && seatBlend<=0)return;
        float previous=seatBlend;
        seatBlend=Mathf.MoveTowards(seatBlend,state==Sit?1:0,dt/.65f);
        if(state==Sit){
            // Register the animated pelvis, leaving the rig and its hierarchy intact.
            seatOffset=sofa.transform.localPosition+Vector3.up*.096f-
                transform.parent.InverseTransformVector(hips.position-transform.position)-marks[2].point;
        }
        if(previous>0 || seatBlend>0)
            transform.localPosition=marks[2].point+seatOffset*Mathf.SmoothStep(0,1,seatBlend);
    }

    public float Suspicion {get;private set;}
    public bool Exposed {get;private set;}
    float unseen,attention;
    Vector3 lastSeen;
    void Notice(Vector3 chest,float seconds){
        lastSeen=transform.parent.InverseTransformPoint(chest);
        attention=seconds;
    }
    readonly RaycastHit[] sightHits=new RaycastHit[32];
    bool CanSee(Vector3 point){
        Vector3 origin=head?head.position:transform.position+Vector3.up*1.55f;
        var ray=point-origin;
        float distance=ray.magnitude;
        var flat=Vector3.ProjectOnPlane(ray,Vector3.up);
        var g=GearRiskRules.Global;
        if(distance>g.range || flat.sqrMagnitude<.0001f ||
            Vector3.Dot(transform.forward,flat.normalized)<Mathf.Cos(g.angle*.5f*Mathf.Deg2Rad))return false;
        int count=Physics.RaycastNonAlloc(origin,ray.normalized,sightHits,distance,1<<2,QueryTriggerInteraction.Ignore);
        for(int i=0;i<count;i++)
            if(!sightHits[i].transform.IsChildOf(transform))return false;
        return count<sightHits.Length;
    }
    float nextReadout;
    public void Observe(List<string> evidence,Vector3 chest,Vector3 hips,Vector3 forward,float dt){
        if(!graph.IsValid() || dt<=0)return;
        if(Exposed){GearRiskRules.DebugLine="已暴露";return;}
        dt=Mathf.Min(dt,.1f);
        var eye=head?head.position:transform.position+Vector3.up*1.55f;
        var towardEye=Vector3.ProjectOnPlane(eye-hips,Vector3.up);
        float side=Vector3.Dot(forward,towardEye.normalized);
        float rate=0;
        var point=chest;
        string reason="安全";
        // Each item needs its own visible target. A visible shirt cannot reveal a hidden gesture.
        foreach(var key in evidence){
            var rule=GearRiskRules.Get(key);
            if(rule.level==0)continue;
            if((rule.side==2 && side>-.5f) || (rule.side==1 && side<.5f)){
                if(rate==0)reason="方向不符";
                continue;
            }
            var target=rule.side==0?(GearRiskRules.Layer(key)==-2?hips:chest):
                rule.side==2?hips-forward*.12f:
                (GearRiskRules.ChestTarget(key)?chest:hips)+forward*.12f;
            bool unclothed=key==GearRiskRules.Unclothed;
            bool visible=CanSee(target);
            if(unclothed && (!visible || (eye-hips).sqrMagnitude<(eye-target).sqrMagnitude) && CanSee(hips)){
                target=hips;
                visible=true;
            }
            if(!visible){
                if(rate==0)reason="未看见";
                continue;
            }
            float distance=Vector3.Distance(eye,target);
            if(rule.near>0 && distance<=rule.near){
                Suspicion=100;Exposed=true;
                GearRiskRules.DebugLine="已暴露";
                Notice(target,3f);return;
            }
            float falloff=Mathf.Lerp(1,unclothed ? .75f : .35f,distance/GearRiskRules.Global.range);
            float speed=rule.rate*GearRiskRules.Global.scale*falloff;
            if(speed>rate){rate=speed;point=target;reason=unclothed?"未穿衣·高危":GearRiskRules.Levels[rule.level];}
        }
        if(Time.unscaledTime>=nextReadout){
            nextReadout=Time.unscaledTime+.2f;
            GearRiskRules.DebugLine=reason+"  "+Vector3.Distance(eye,point).ToString("0.0")+" 米  "+
                (side<=-.5f?"后侧":side>=.5f?"前侧":"侧面")+"  +"+rate.ToString("0.0")+"/秒";
        }
        if(rate<=0){
            unseen+=dt;
            if(unseen>GearRiskRules.Global.delay)Suspicion=Mathf.Max(0,Suspicion-GearRiskRules.Global.decay*dt);
            return;
        }
        unseen=0;
        float before=Suspicion;
        Suspicion=Mathf.Min(99,Suspicion+rate*dt);
        if(before<50 && Suspicion>=50)Notice(point,1.6f);
    }
}
