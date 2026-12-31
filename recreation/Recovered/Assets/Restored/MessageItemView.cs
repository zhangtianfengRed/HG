using System;
using TMPro;
using UnityEngine;

namespace ExposureUnnoticed2.ObjectUI.InGame.MessagePanel {
// Native MessageItemView: timed message entry with canvas fade and optional destroy callback.
public class MessageItemView : MonoBehaviour {
    public const float DisplayTime = 3f;
    public const float RankUpDisplayTime = 4f;
    public TextMeshProUGUI message;
    public GameObject targetDummy;
    public CanvasGroup canvas;
    public Animator animator;
    public float startTime;
    public bool isCloseProcessed;
    public bool isDestroyProcessed;
    public Action onDestroy;
    public float displayTime = DisplayTime;

    public void Setup(string text, float time) {
        if(message) message.text = text;
        displayTime = time;
        startTime = Time.unscaledTime;
        isCloseProcessed = false;
        isDestroyProcessed = false;
        if(canvas) canvas.alpha = 1f;
    }

    void Update() {
        if(isDestroyProcessed) return;
        float elapsed = Time.unscaledTime - startTime;
        if(canvas) {
            if(elapsed > displayTime - 0.4f) canvas.alpha = Mathf.Clamp01((displayTime - elapsed) / 0.4f);
        }
        if(elapsed >= displayTime) {
            isCloseProcessed = true;
            isDestroyProcessed = true;
            onDestroy?.Invoke();
            Destroy(gameObject);
        }
    }
}
}
