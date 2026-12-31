using System.Linq;
using UnityEngine;
using UnityEngine.Animations;
using UnityEngine.Playables;

public sealed class SelekaPreview : MonoBehaviour {
    Animator actor;
    PlayableGraph graph;
    AnimationClip playing;
    AnimationClipPlayable motion;
    GameObject placed;
    GameObject[] props;
    AnimationClip[] motions;
    Transform origin;
    public void Init(Animator animator,Transform player){
        actor=animator;origin=player;
        props=Resources.LoadAll<GameObject>("SelekaPack/Props").OrderBy(x=>x.name).ToArray();
        motions=Resources.LoadAll<AnimationClip>("SelekaPack/Motions").Where(c=>c.isHumanMotion).OrderBy(x=>x.name).ToArray();
    }
    public void Stop(){
        if(graph.IsValid())graph.Destroy();
        if(playing){Destroy(playing);playing=null;}
    }
    public bool Play(AnimationClip source){
        Stop();
        if(!actor || !actor.isHuman || !source.isHumanMotion)return false;
        playing=Instantiate(source);playing.events=new AnimationEvent[0];
        graph=PlayableGraph.Create("Seleka gear preview");
        var output=AnimationPlayableOutput.Create(graph,"Outfit motion",actor);
        motion=AnimationClipPlayable.Create(graph,playing);
        motion.SetApplyFootIK(false);
        output.SetSourcePlayable(motion);
        graph.Play();
        return true;
    }
    void Update(){
        if(graph.IsValid() && motion.GetTime()>=playing.length)Stop();
    }
    public void Clear(){
        Stop();
        if(placed)Destroy(placed);
    }
    void OnDisable(){Clear();}
    public GameObject Place(GameObject prefab){
        if(placed)Destroy(placed);
        placed=Instantiate(prefab);
        var r=placed.GetComponent<Renderer>();
        placed.transform.rotation=Quaternion.Euler(0,-90,0);
        var target=origin.position+Vector3.right*.78f;
        target.y=origin.position.y+(prefab.name.StartsWith("Doorbell")?1.1f:0);
        placed.transform.position+=target-new Vector3(r.bounds.center.x,r.bounds.min.y,r.bounds.center.z);
        return placed;
    }
    static string Title(string n){
        switch(n){
            case "BuyFromMachine":return "售货机购买";
            case "SitDownChairPark":return "长椅坐下";
            case "StandUpChairPark":return "长椅起身";
            case "OpenDoorWithPinpon":return "应门";
            case "FoundStranger":return "发现异常 · 女";
            case "FoundStrangerMale":return "发现异常 · 男";
            case "WalkMale":return "行走 · 男";
            case "Female_Walk_Forward_Npc":return "行走 · 女";
            case "Armature|Idle":return "待机姿态";
            default:return n.Replace("Female_Idle_AFK","待机 ").Replace("Female_Stagger_Small_","踉跄 ").Replace("Vending_Machine_","售货机 ").Replace("_LOD0","").Replace("park_bench","公园长椅").Replace("Doorbell_","门铃 ");
        }
    }
    public void Draw(bool busy,ref string status){
        GUILayout.Label("Seleka-san · 动作与场景道具");

        if(GUILayout.Button("停止动作并移除道具"))Clear();
        foreach(var prop in props)if(GUILayout.Button("陈列  "+Title(prop.name)))Place(prop);
        GUILayout.Label("角色动作预览 · 不触发原游戏事件");
        GUI.enabled=!busy;
        foreach(var c in motions)if(GUILayout.Button(Title(c.name)))
            status=Play(c)?"预览 "+Title(c.name):"需要人形骨架";
        GUI.enabled=true;
    }
}

