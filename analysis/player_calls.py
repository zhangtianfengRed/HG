"""Read-only summary of player progression calls in the two local IL2CPP builds."""
from pathlib import Path
import subprocess,csv,json,re,bisect,collections
out=Path('validation/player')
tool='D:/unity/Editor/Data/PlaybackEngines/AndroidPlayer/NDK/toolchains/llvm/prebuilt/windows-x86_64/bin/llvm-objdump.exe'
sets=[('Seleka',Path('../seleka-san/input/GameAssembly.dll'),list(csv.DictReader(open('../seleka-san/evidence/methods.csv',encoding='utf-8-sig'))),
       [('ShopItemView','Initialize|OnClickBuy'),('ActionMenuView','Initialize'),('ActionItemView','Initialize'),('ShopEquipmentView','<RefreshPanel>.*'),('IntroSceneView','Start'),('ShopEquipmentView','RefreshPanel'),('GameModel','ChangeEquipAccessory|AddAccessory|IsBoughtAccessory|IsActiveAccessory'),('PlayerAccessoryController','Setup|Change'),('ActionSlotPanelView','Initialize|UpdateButtonActive'),('PlayerController','AddCoatStateIfRankRelease|PutDildo'),('DildoManager','Put'),('ActionMaster','GetAll|GetByCategory')]),
      ('Missions',Path('D:/BaiduNetdiskDownload/C642999/Secret Missions/GameAssembly.dll'),json.loads((Path('validation/mission-probe/shop-symbols.json')).read_text())['methods'],
       [('NewClothingManager','CanPlayerChangeItem|CanPlayerEquipItem|CanPlayerRemoveItem|IsItemProgressionChangeUnlocked'),('ActionMenuToyButton','HasUnlockedAction'),('BedActionWheelUI','ConfigureButtonsForState|<ConfigureButtonsForState>.*'),('BedInteractionController','StartCheckPhone|OnEnteredBed'),('ActionManager','CanPerformMissionAction|CanStartAction|StartAction'),('MissionSystem3PolicyService','CanPerformAction'),('ProgressionUnlockManager','IsActionUnlocked|ApplyDefinitionUnlocks|UnlockAction|LoadUnlockedIds'),('MissionSystem3Host','ApplyCompletedStoryMissionUnlocks|ApplyStoryUnlocksBeforeMission'),('MissionStoryProgressionRuntime','ApplyMissionStartUnlocks')])]
for name,path,methods,probes in sets:
    lookup=collections.defaultdict(list)
    for m in methods:
        if m.get('va'):lookup[int(m['va'],16)].append(m['owner']+'.'+m['method'])
    addr=sorted(lookup)
    result=[]
    for m in methods:
        if not m.get('va') or not any(m['owner']==owner and re.fullmatch(pat,m['method']) for owner,pat in probes) and not (name=="Seleka" and (45272<=int(m["index"])<=45367 and "<RefreshPanel>" in m["method"] or 45833<=int(m["index"])<=45836)):continue
        start=int(m['va'],16)
        end=min(start+0x2400,addr[bisect.bisect_right(addr,start)])
        text=subprocess.check_output([tool,'-d','--no-show-raw-insn','--start-address='+hex(start),'--stop-address='+hex(end),str(path)],encoding='utf-8',errors='replace')
        hits=[]
        for x in re.finditer(r'^\s*([a-f0-9]+):\s+(callq?|jmpq?)\s+0x([a-f0-9]+)',text,re.M):
            target=int(x[3],16)
            if target not in lookup:continue
            options=lookup[target]
            key=options[0] if len(options)==1 else '共享地址（%d 个候选）'%len(options)
            hits.append(key)
            result.append([m['owner']+'.'+m['method'],m['rva'],hex(int(x[1],16)-0x180000000),key,hex(target-0x180000000)])
        print(m['owner'],m['method'],','.join(dict.fromkeys(x for x in hits if not x.startswith('共享')))[:185])
    with (out/(name+'调用核对.csv')).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(['方法','入口RVA','调用点RVA','可能的调用目标','目标RVA']);w.writerows(result)



