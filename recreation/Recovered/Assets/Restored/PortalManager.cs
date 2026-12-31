using UnityEngine;
using ExposureUnnoticed2.Object3D.Portal;
namespace ExposureUnnoticed2.Scripts.InGame {
public sealed class PortalManager : MonoBehaviour {
    public PortalController[] Portals {get;private set;}
    void Awake(){Initialize();}
    public void Initialize(){Portals=GetComponentsInChildren<PortalController>(false);}
    public Transform GetPortalTransform(int stage){
        foreach(var portal in Portals){
            if(!portal)return null;
            if(portal.StageType==stage)return portal.transform;
        }
        return null;
    }
    public Transform GetSpawnPoint(int stage,int id){
        foreach(var portal in Portals)
            if(portal.StageType==stage && portal.Id==id)return portal.SpawnPoint;
        return null;
    }
    public PortalController GetFirstPortal()=>Portals[0];
    public Transform GetEscapeTarget()=>GetFirstPortal().transform;
}
}
