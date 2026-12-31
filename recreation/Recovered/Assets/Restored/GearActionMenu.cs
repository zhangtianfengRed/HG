using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

// All visuals are serialized under a screen-space overlay. The inspection scene
// has no EventSystem, so pointer and keyboard share one selection path here.
public sealed class GearActionMenu : MonoBehaviour {
    [Serializable] public sealed class Entry {
        public string key,title,source,file,path,id,category,suggestion;
        public bool intimate,linked,expression;
        public int faceAt;
        public float duration;
        public float begin,finish;
        public Sprite icon;
        public int group;
    }
    [Serializable] public sealed class Tile {
        public Image plate,icon;
        public Text title,shortcut,context;
    }
    public Entry[] entries;
    public GameObject panel;
    public Image close,stop,nearIcon;
    public Text hint,subtitle;
    public Image[] tabs,arrows;
    public Text sourceLabel,categoryLabel;
    public Image viewport,track,thumb;
    readonly List<string> sources=new List<string>(),categories=new List<string>();
    readonly List<Entry> matches=new List<Entry>();
    readonly Dictionary<Entry,GearActionSet> cards=new Dictionary<Entry,GearActionSet>();
    readonly GearActionSet.Part[] shownParts=new GearActionSet.Part[12];
    GearActionSet detail;
    float parentScroll;
    const int Columns=4;
    const float Pitch=164;
    int sourceIndex,categoryIndex,pressed=-1;
    float scroll,limit,startY,startScroll,thumbTravel,grab;
    bool sliding,dragging;
    Entry pending;
    public Tile[] tiles;
    public Sprite seatIcon,bedIcon,menuIcon;
    public bool Open=>panel.activeSelf;
    public Entry Find(string key)=>Array.Find(entries,x=>x.key==key);
    public Entry Suggest(Entry e){
        // Only use a small, curated fallback set where there is no authored face.
        string label=e.title;
        string id=!string.IsNullOrEmpty(e.suggestion)?e.suggestion:e.key=="bed" || label.Contains("睡眠")?"preset-41":
            label.Contains("大笑")?"preset-4":label.Contains("惊讶") || label.Contains("吓了")?"preset-31":
            label.Contains("害羞")?"preset-14":label.Contains("哭泣")?"preset-34":
            label.Contains("挥手") || label.Contains("致意") || label.Contains("聊天")?"preset-1":null;
        return id==null?null:Array.Find(entries,x=>x.expression && x.source=="LoveRoom" && x.id==id);
    }
    readonly Entry[] shown=new Entry[12];
    int section;
    GearLab owner;
    static readonly Color ink=new Color32(32,46,65,255),hover=new Color32(52,82,100,255),
        accent=new Color32(121,226,213,255),warm=new Color32(255,204,160,255),light=new Color32(235,242,250,255);
    public void Setup(GearLab lab,Font font){
        owner=lab;
        foreach(var label in GetComponentsInChildren<Text>(true))label.font=font;
        panel.SetActive(false);
        Prompt(null,null);
    }
    Text residentText;
    public void ResidentStatus(GearHusband husband){
        if(!husband || husband.Suspicion<=0){
            if(residentText)residentText.transform.parent.gameObject.SetActive(false);
            return;
        }
        if(!residentText){
            var bar=Instantiate((RectTransform)hint.transform.parent,transform,false);
            bar.anchoredPosition+=Vector2.up*68;
            residentText=bar.GetComponentInChildren<Text>(true);
            bar.GetChild(0).GetComponent<Image>().sprite=menuIcon;
        }
        residentText.transform.parent.gameObject.SetActive(true);
        residentText.color=husband.Exposed?new Color(1,.43f,.38f):new Color(1,.83f,.41f);
        residentText.text=husband.Exposed?"已暴露 · 丈夫发现了你的动作":"丈夫的怀疑度   "+Mathf.CeilToInt(husband.Suspicion)+" / 100";
    }
    public void Prompt(GearFurnitureSpot spot,string message){
        var bar=hint.transform.parent.gameObject;
        bool show=!Open && !string.IsNullOrEmpty(message);
        if(bar.activeSelf!=show)bar.SetActive(show);
        if(!show)return;
        nearIcon.sprite=spot?(spot.bed?bedIcon:seatIcon):menuIcon;
        hint.text=message;
    }
    public void Toggle(){
        if(detail!=null){detail=null;scroll=parentScroll;}
        panel.SetActive(!Open);
        pending=null;pressed=-1;sliding=dragging=false;
        if(Open){Prompt(null,null);Show(section);}
    }
    static int Wrap(int i,int count)=>count==0?0:(i+count)%count;
    static bool HiddenMotion(Entry e)=>e.group==4 && !e.expression && SourceWardrobe.HiddenInMotionMenus(e.source,e.id);
    bool Included(Entry e)=>!HiddenMotion(e) && (section==3?e.intimate:section==5?e.expression:e.group==section);
    void Show(int group){
        if(detail!=null){detail=null;scroll=parentScroll;}
        if(section!=group){sourceIndex=categoryIndex=0;scroll=0;}
        section=group;
        sources.Clear();
        if(section>=3)foreach(var e in entries)
            if(Included(e) && !sources.Contains(e.source))sources.Add(e.source);
        if(section==5 && sources.Remove("LoveRoom"))sources.Insert(0,"LoveRoom");
        if(section>=3)sources.Insert(0,"全部来源");
        SelectSource(0);
    }
    void SelectSource(int delta){
        sourceIndex=Wrap(sourceIndex+delta,sources.Count);
        if(delta!=0){categoryIndex=0;scroll=0;}
        categories.Clear();
        if(section>=3)categories.Add("全部分类");
        if(section>=3)foreach(var e in entries)
            if(Included(e) && (sourceIndex==0 || e.source==sources[sourceIndex]) && !categories.Contains(e.category))
                categories.Add(e.category);
        SelectCategory(0);
    }
    void SelectCategory(int delta){
        detail=null;
        categoryIndex=Wrap(categoryIndex+delta,categories.Count);
        if(delta!=0)scroll=0;
        matches.Clear();
        cards.Clear();
        var seen=new HashSet<GearActionSet>();
        foreach(var e in entries){
            if(!Included(e))continue;
            if(section>=3 && ((sourceIndex!=0 && sources[sourceIndex]!=e.source) ||
                (categoryIndex!=0 && categories[categoryIndex]!=e.category)))continue;
            if(!owner.ActionTitle(e,out _))continue;
            var set=e.group==4 && !e.expression?GearActionSet.Find(e.source,e.id):null;
            if(set!=null){
                if(!seen.Add(set))continue;
                cards.Add(e,set);
            }
            matches.Add(e);
        }
        if(section==5 && sourceIndex==0 && categoryIndex==0){
            int start=matches.FindIndex(e=>e.source=="LoveRoom");
            if(start>0){
                var earlier=matches.GetRange(0,start);
                matches.RemoveRange(0,start);
                matches.AddRange(earlier);
            }
        }
        LayoutCards();
    }
    void ShowParts(GearActionSet set){
        parentScroll=scroll;scroll=0;detail=set;
        matches.Clear();
        foreach(var p in set.parts){
            var entry=Array.Find(entries,e=>e.group==4 && e.source==set.source && e.id==p.menu);
            if(entry==null){scroll=parentScroll;SelectCategory(0);return;}
            matches.Add(entry);
        }
        LayoutCards();
        foreach(var arrow in arrows)arrow.gameObject.SetActive(false);
        sourceLabel.text=set.source;categoryLabel.text="套内动作";
    }
    void LayoutCards(){
        float height=viewport.rectTransform.rect.height;
        limit=Mathf.Max(0,Pitch*((matches.Count+Columns-1)/Columns)-height);
        float handle=Mathf.Max(36,height*height/(limit+height));
        thumbTravel=height-handle;
        thumb.rectTransform.sizeDelta=new Vector2(10,handle);
        track.gameObject.SetActive(limit>0);
        sourceLabel.text=section>=3?sources[sourceIndex]:"快捷动作";
        categoryLabel.text=section>=3?categories[categoryIndex]:"";
        for(int j=0;j<arrows.Length;j++)
            arrows[j].gameObject.SetActive(j<2?sources.Count>1:categories.Count>1);
        Populate(scroll);
    }
    // Two visible rows plus one clipped row. The cards stay in the prefab.
    void Populate(float offset){
        idleSubtitle=null;
        pending=null;
        scroll=Mathf.Clamp(offset,0,limit);
        int first=Mathf.FloorToInt(scroll/Pitch);
        float top=scroll-first*Pitch;
        thumb.rectTransform.anchoredPosition=new Vector2(0,limit>0?thumbTravel*(.5f-scroll/limit):0);
        for(int i=0;i<tiles.Length;i++){
            int n=first*Columns+i;
            var e=shown[i]=n<matches.Count?matches[n]:null;
            var tile=tiles[i];
            tile.plate.gameObject.SetActive(e!=null);
            if(e==null)continue;
            tile.plate.rectTransform.anchoredPosition=new Vector2((i%Columns-1.5f)*210,82+top-i/Columns*Pitch);
            int number=i+1-(top>Pitch*.5f?Columns:0);
            tile.shortcut.text=number>0 && number<=8?number.ToString():"";
            owner.ActionTitle(e,out var title);
            tile.context.text=e.group!=4?"":e.source+" · "+e.category;
            shownParts[i]=null;
            if(detail!=null){
                shownParts[i]=detail.parts[n];
                title=shownParts[i].label;
                tile.context.text=(n+1)+" / "+detail.parts.Length;
            }else if(cards.TryGetValue(e,out var set)){
                title=set.title;
                tile.context.text=set.source+" · "+set.parts.Length+" 段 ▸";
            }
            tile.title.text=title;
            tile.icon.sprite=e.icon;
            tile.icon.color=section==2 || section==3?warm:accent;
        }
        subtitle.text=detail!=null?detail.title+"    选择阶段或速度    Esc 返回":
            matches.Count==0?"穿上适配衣物后，可在这里选择相应动作":
            limit>0?"本组 "+matches.Count+" 项    滚轮或拖动浏览    1–8 播放":"点击图标或按数字键播放";
    }
    static bool Hot(Image image)=>RectTransformUtility.RectangleContainsScreenPoint(image.rectTransform,Input.mousePosition,null);
    string idleSubtitle;
    public void HandleInput(){
        if(idleSubtitle!=null){subtitle.text=idleSubtitle;idleSubtitle=null;}
        bool click=Input.GetMouseButtonDown(0);
        bool dismiss=Hot(close);
        close.color=dismiss?warm:light;
        if(detail!=null && (Input.GetKeyDown(KeyCode.Escape) || Input.GetMouseButtonDown(1))){
            pressed=-1;sliding=dragging=false;scroll=parentScroll;SelectCategory(0);return;
        }
        if(Input.GetKeyDown(KeyCode.Escape) || (click && dismiss)){Toggle();return;}
        stop.color=Hot(stop)?hover:ink;
        if((click && Hot(stop)) || Input.GetKeyDown(KeyCode.Space)){
            Toggle();owner.StopAction();return;
        }
        bool inside=Hot(viewport);
        RectTransformUtility.ScreenPointToLocalPointInRectangle(viewport.rectTransform,Input.mousePosition,null,out var point);
        if(click){
            pressed=-1;
            sliding=limit>0 && Hot(track);
            dragging=inside;
            startY=point.y;startScroll=scroll;
            grab=sliding && Hot(thumb)?point.y-thumb.rectTransform.anchoredPosition.y:0;
        }
        if(sliding){
            Populate(limit*(.5f-(point.y-grab)/thumbTravel));
            if(!Input.GetMouseButton(0))sliding=false;
            return;
        }
        if(dragging && Mathf.Abs(point.y-startY)>4 && limit>0){
            pressed=-1;
            Populate(startScroll+point.y-startY);
        }
        if(!Input.GetMouseButton(0))dragging=false;
        if(limit>0 && Input.mouseScrollDelta.y!=0){
            pressed=-1;
            Populate(scroll-Input.mouseScrollDelta.y*72);
        }
        for(int j=0;j<arrows.Length;j++){
            var button=arrows[j];
            if(!button.gameObject.activeSelf)continue;
            bool hit=Hot(button);
            button.color=hit?hover:ink;
            if(!hit || !click)continue;
            int delta=j%2==0?-1:1;
            if(j<2)SelectSource(delta);
            else SelectCategory(delta);
            return;
        }
        for(int i=0;i<tabs.Length;i++){
            bool hot=Hot(tabs[i]);
            if(click && hot)Show(i);
            tabs[i].color=section==i?new Color32(38,111,113,255):hot?hover:ink;
        }
        for(int i=0;i<tiles.Length;i++){
            if(shown[i]==null)continue;
            var tile=tiles[i];
            bool hot=inside && Hot(tile.plate);
            if(hot && !shown[i].expression){
                var entry=shown[i];
                string riskKey=GearRiskRules.Key(entry);
                if(entry.key=="coat" && owner.coat && owner.coat.State==4)riskKey="action/drop";
                var rule=GearRiskRules.Get(riskKey);
                bool changeLevel=Input.GetKeyDown(KeyCode.R);
                bool changeSide=Input.GetKeyDown(KeyCode.V);
                bool whole=detail==null && cards.ContainsKey(entry);
                if(changeLevel || changeSide){
                    if(changeLevel)rule=rule.WithLevel((rule.level+1)%3);
                    if(changeSide)rule.side=(rule.side+1)%3;
                    if(whole){
                        var group=cards[entry];
                        foreach(var part in group.parts)
                            GearRiskRules.Set(GearRiskRules.Motion(group.source,part.menu),rule);
                    }else GearRiskRules.Set(riskKey,rule);
                    GearRiskRules.Save();
                }
                idleSubtitle=subtitle.text;
                subtitle.text=(whole?"整套  ":"")+rule.Label+"    R 改风险    V 改方向";
                if(changeLevel || changeSide){
                    subtitle.text=rule.Label+"    "+GearRiskRules.Message;
                    pressed=-1;return;
                }
            }
            if(hot && click)pressed=i;
            tile.plate.color=hot?hover:ink;
            tile.title.color=hot?accent:light;
            int key=i-(scroll%Pitch>Pitch*.5f?Columns:0);
            bool shortcut=key>=0 && key<8 && Input.GetKeyDown((KeyCode)((int)KeyCode.Alpha1+key));
            if(!shortcut && !(hot && pressed==i && Input.GetMouseButtonUp(0)))continue;
            pressed=-1;
            var selected=shown[i];
            if(detail==null && cards.TryGetValue(selected,out var set)){ShowParts(set);return;}
            if(selected!=pending && owner.NeedsPage(selected,out var target)){
                pending=selected;
                subtitle.text="再次选择将切换到"+target+"，当前试穿会重置";
                return;
            }
            var selection=detail;
            Toggle();
            owner.Perform(selected,null,selection,shownParts[i]);
            return;
        }
    }
}
