using UnityEngine;

namespace ExposureUnnoticed2.Scripts.Sound {
// Native InGameSoundManager: serialized SE/AudioData table (97 fields) + footstep arrays. GetAudioData/GetClip resolve
// clips by SeType (index order taken from the .SeType enum: 24 SuburbsDaytime, 25 SyburbsNight, 26 MyRoom, ...).
public class InGameSoundManager : MonoBehaviour {
    public static InGameSoundManager Instance {get; private set;}
    public AudioClip[] footStepHeel;
    public AudioClip[] footStepHeelJog;
    public AudioClip[] footStepHeelCrouch;
    public AudioClip[] footStepBarefootCrouch;
    public AudioClip[] footStepSneaker;
    public AudioClip[] footStepSneakerJog;
    public AudioClip[] footStepGrass;
    public AudioClip[] footStepGravel;
    public AudioClip[] footStepMetal;
    public AudioClip ClothesSound;
    public AudioClip ClothesDrop;
    public AudioClip[] HeartBeat;
    public AudioClip[] kuchu;
    public AudioClip[] piston;
    public AudioClip shiofuki;
    public AudioClip dokinHigh;
    public AudioClip dokinLow;
    public AudioClip buyMachine1;
    public AudioClip buyMachine2;
    public AudioClip drink;
    public AudioClip peeNormal;
    public AudioClip Equip;
    public AudioData EquipAd;
    public AudioData picking;
    public AudioData attackHandcuffs;
    public AudioData unlock;
    public AudioData braAttach;
    public AudioData braDetach;
    public AudioData pantsDetach;
    public AudioData vibratorSwitch;
    public AudioData breath1;
    public AudioData breath2;
    public AudioData slowIn;
    public AudioData slowOut;
    public AudioData gogogo;
    public AudioData reinforce;
    public AudioData commonEquip;
    public AudioData putDildo;
    public AudioData openDoor;
    public AudioData closeDoor;
    public AudioData pinpon;
    public AudioData carIdling;
    public AudioData carStart;
    public AudioData carStop;
    public AudioData carPass;
    public AudioData mentalAlert;
    public AudioData Drone;
    public AudioData ShopDoor;
    public AudioData elevatorMove;
    public AudioData elevatorOpen;
    public AudioData elevatorClose;
    public AudioData elevatorBell;
    public AudioData regi;
    public AudioData MansionPostReceiveOpen;
    public AudioData MansionPostReceiveClose;
    public AudioData WasherOpen;
    public AudioData WasherClose;
    public AudioData WasherStart;
    public AudioData WasherLoop;
    public AudioData WasherBeep;
    public AudioData Syasei;
    public AudioData TimeStop;
    public AudioData baibuLow;
    public AudioData baibuHigh;
    public AudioData rotor;
    public AudioData ToiletDoorOpen;
    public AudioData ToiletDoorClose;
    public AudioData ToiletFutaOpen;
    public AudioData ToiletFutaClose;
    public AudioData ToiletPeeWater;
    public AudioData ToiletHandWash;
    public AudioData ToiletLock;
    public AudioData ToiletUnlock;
    public AudioData ToiletWater;
    public AudioData CurtainOpen;
    public AudioData CurtainClose;
    public AudioClip sleepBed;
    public AudioData Failed;
    public AudioData RankUp;
    public AudioData KillTime;
    public AudioData collectAll;
    public AudioData suburbsDaytime;
    public AudioData suburbsNight;
    public AudioData parkDaytime;
    public AudioData parkNight;
    public AudioData myRoom;
    public AudioData shoppingMallBgm;
    public AudioData shoppingMallBgmNight;
    public AudioData bgmFashionShop;
    public AudioData Select;
    public AudioData Decide;
    public AudioData Cancel;
    public AudioData Buy;
    public AudioData SlideOpen;
    public AudioData SlideClose;
    public AudioData CompleteMission;
    public AudioSource audioSource;

    void Awake() {
        Instance = this;
        if(!audioSource) audioSource = GetComponent<AudioSource>();
        if(!audioSource) audioSource = gameObject.AddComponent<AudioSource>();
        audioSource.playOnAwake = false;
        audioSource.spatialBlend = 0f;
    }

    void OnDestroy() { if(Instance == this) Instance = null; }

    public bool IsGroupSe(int seType) { return seType >= 100; }
    public bool IsFootSe(int seType) { return (seType >= 1 && seType <= 2) || seType == 6 || seType == 30 || seType == 31 || seType == 62 || seType == 63 || seType == 68 || seType == 95; }

    public AudioData GetAudioData(int seType) {
        switch(seType) {
            case 19: return Failed;
            case 20: return picking;
            case 21: return unlock;
            case 22: return attackHandcuffs;
            case 23: return RankUp;
            case 24: return suburbsDaytime;
            case 25: return suburbsNight;
            case 26: return myRoom;
            case 27: return KillTime;
            case 28: return baibuLow;
            case 29: return baibuHigh;
            case 32: return braAttach;
            case 33: return braDetach;
            case 34: return pantsDetach;
            case 35: return vibratorSwitch;
            case 36: return breath1;
            case 37: return breath2;
            case 38: return slowIn;
            case 39: return slowOut;
            case 40: return gogogo;
            case 41: return reinforce;
            case 42: return commonEquip;
            case 43: return shoppingMallBgm;
            case 45: return putDildo;
            case 46: return collectAll;
            case 47: return Buy;
            case 48: return Select;
            case 49: return Decide;
            case 50: return Cancel;
            case 51: return SlideOpen;
            case 52: return SlideClose;
            case 53: return openDoor;
            case 54: return closeDoor;
            case 55: return pinpon;
            case 56: return carIdling;
            case 57: return carStart;
            case 58: return carStop;
            case 59: return carPass;
            case 60: return parkDaytime;
            case 61: return parkNight;
            case 64: return ToiletDoorOpen;
            case 65: return ToiletDoorClose;
            case 66: return ToiletFutaOpen;
            case 67: return ToiletFutaClose;
            case 69: return mentalAlert;
            case 70: return Drone;
            case 71: return ShopDoor;
            case 72: return shoppingMallBgmNight;
            case 73: return elevatorMove;
            case 74: return elevatorOpen;
            case 75: return elevatorClose;
            case 76: return elevatorBell;
            case 77: return regi;
            case 78: return MansionPostReceiveOpen;
            case 79: return MansionPostReceiveClose;
            case 80: return ToiletPeeWater;
            case 81: return ToiletHandWash;
            case 82: return ToiletLock;
            case 83: return ToiletUnlock;
            case 84: return ToiletWater;
            case 85: return bgmFashionShop;
            case 86: return CurtainOpen;
            case 87: return CurtainClose;
            case 88: return WasherOpen;
            case 89: return WasherClose;
            case 90: return WasherStart;
            case 91: return WasherLoop;
            case 92: return WasherBeep;
            case 93: return Syasei;
            case 94: return TimeStop;
            case 96: return rotor;
            case 97: return CompleteMission;
            default: return null;
        }
    }

    public AudioClip GetClip(int seType) {
        switch(seType) {
            case 1: return footStepHeel != null && footStepHeel.Length > 0 ? footStepHeel[0] : null;
            case 2: return footStepHeelJog != null && footStepHeelJog.Length > 0 ? footStepHeelJog[0] : null;
            case 5: return HeartBeat != null && HeartBeat.Length > 0 ? HeartBeat[0] : null;
            case 6: return footStepHeelCrouch != null && footStepHeelCrouch.Length > 0 ? footStepHeelCrouch[0] : null;
            case 7: return kuchu != null && kuchu.Length > 0 ? kuchu[0] : null;
            case 30: return footStepBarefootCrouch != null && footStepBarefootCrouch.Length > 0 ? footStepBarefootCrouch[0] : null;
            case 31: return footStepSneaker != null && footStepSneaker.Length > 0 ? footStepSneaker[0] : null;
            case 44: return piston != null && piston.Length > 0 ? piston[0] : null;
            case 62: return footStepGrass != null && footStepGrass.Length > 0 ? footStepGrass[0] : null;
            case 63: return footStepGravel != null && footStepGravel.Length > 0 ? footStepGravel[0] : null;
            case 68: return footStepMetal != null && footStepMetal.Length > 0 ? footStepMetal[0] : null;
            case 95: return footStepSneakerJog != null && footStepSneakerJog.Length > 0 ? footStepSneakerJog[0] : null;
            default:
                var d = GetAudioData(seType);
                if(d != null) return d.Clip;
                if(seType == 3) return ClothesSound;
                if(seType == 4) return ClothesDrop;
                if(seType == 8) return shiofuki;
                if(seType == 9) return dokinHigh;
                if(seType == 10) return dokinLow;
                if(seType == 13) return buyMachine1;
                if(seType == 14) return buyMachine2;
                if(seType == 15) return drink;
                if(seType == 16) return peeNormal;
                if(seType == 17) return Equip;
                if(seType == 18) return sleepBed;
                return null;
        }
    }

    public AudioClip[] GetFootStepClips(int seType) {
        switch(seType) {
            case 1: return footStepHeel;
            case 2: return footStepHeelJog;
            case 5: return HeartBeat;
            case 6: return footStepHeelCrouch;
            case 7: return kuchu;
            case 30: return footStepBarefootCrouch;
            case 31: return footStepSneaker;
            case 44: return piston;
            case 62: return footStepGrass;
            case 63: return footStepGravel;
            case 68: return footStepMetal;
            case 95: return footStepSneakerJog;
            default: return footStepHeel;
        }
    }

    public void PlayOneShotAudioData(AudioData data, float volumeScale = 1f, Transform parent = null) {
        if(data == null || !data.Clip) return;
        var src = audioSource;
        if(parent) {
            src = parent.GetComponent<AudioSource>();
            if(!src) src = parent.gameObject.AddComponent<AudioSource>();
            src.spatialBlend = 1f;
        }
        if(!src) return;
        src.PlayOneShot(data.Clip, data.Volume * volumeScale);
    }

    public void PlayOneShotAudioData(int seType, float volumeScale = 1f, Transform parent = null) {
        PlayOneShotAudioData(GetAudioData(seType), volumeScale, parent);
    }

    public void PlaySeByType(int seType, Transform parent = null) {
        var clip = GetClip(seType);
        if(!clip) return;
        var src = parent ? parent.GetComponent<AudioSource>() : null;
        if(!src) src = audioSource;
        if(!src) return;
        src.PlayOneShot(clip, 0.8f);
    }

    public void PlayFootStepBySurface(int seType, Transform parent = null) {
        var arr = GetFootStepClips(seType);
        if(arr == null || arr.Length == 0) return;
        var src = audioSource;
        if(parent) {
            src = parent.GetComponent<AudioSource>();
            if(!src) src = parent.gameObject.AddComponent<AudioSource>();
        }
        if(!src) return;
        var clip = arr[Random.Range(0, arr.Length)];
        if(clip) src.PlayOneShot(clip, 0.6f);
    }

    public void RefreshState() { }
}
}
