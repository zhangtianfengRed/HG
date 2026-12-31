using System.Collections.Generic;
using UnityEngine;

namespace ExposureUnnoticed2.ObjectUI.InGame.LifePanel {
// Native LifePanelView: instantiates lifeItemPrefab for each max life and toggles LifeIconView fill/frame per current life.
public class LifePanelView : MonoBehaviour {
    public GameObject lifeItemPrefab;
    public Transform parent;
    readonly List<LifeIconView> lifeIconList = new List<LifeIconView>();
    int cacheMaxLife = -1;
    int cacheLife = -1;

    public void Refresh(int life, int maxLife) {
        if(!parent) parent = transform;
        if(!lifeItemPrefab) return;
        if(cacheMaxLife != maxLife) {
            foreach(var old in lifeIconList) if(old) Destroy(old.gameObject);
            lifeIconList.Clear();
            for(int i = 0; i < maxLife; i++) {
                var go = Instantiate(lifeItemPrefab, parent);
                go.SetActive(true);
                var icon = go.GetComponent<LifeIconView>();
                if(!icon) icon = go.GetComponentInChildren<LifeIconView>(true);
                if(icon) lifeIconList.Add(icon);
            }
            cacheMaxLife = maxLife;
            cacheLife = -1;
        }
        if(cacheLife == life) return;
        cacheLife = life;
        for(int i = 0; i < lifeIconList.Count; i++) {
            var icon = lifeIconList[i];
            if(!icon) continue;
            bool has = i < life;
            if(icon.frameImage) icon.frameImage.SetActive(has);
            if(icon.fillImage) icon.fillImage.SetActive(has);
        }
    }
}
}
