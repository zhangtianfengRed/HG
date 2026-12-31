using System;
using UnityEngine;

namespace ExposureUnnoticed2.Scripts.Base {
// Native ExposureUnnoticed2.Scripts.Base.SmoothFloat: maxDelta/downMaxDelta lerp toward Target; isUnscaled ignores timeScale.
[Serializable]
public class SmoothFloat {
    public float maxDelta = 1f;
    public float downMaxDelta = 1f;
    public float baseValue;
    public float second = 1f;
    public float downSecond = 1f;
    public bool isLerp = true;
    public bool isUnscaled;
    public float Current {get; private set;}
    public float Target {get; private set;}

    public SmoothFloat() { }
    public SmoothFloat(float value) { Current = Target = baseValue = value; }
    public static implicit operator float(SmoothFloat s) => s == null ? 0f : s.Current;
    public void Set(float value) { Target = value; if(!isLerp) Current = value; }
    public void SetImmediate(float value) { Target = Current = value; }
    public float Update(float dt) {
        if(!isLerp) { Current = Target; return Current; }
        float d = dt > 0f ? dt : Time.unscaledDeltaTime;
        if(dt <= 0f) d = Time.unscaledDeltaTime;
        float rate = Target > Current ? (maxDelta > 0f ? maxDelta : 1f / Mathf.Max(0.0001f, second)) : (downMaxDelta > 0f ? downMaxDelta : 1f / Mathf.Max(0.0001f, downSecond));
        Current = Mathf.MoveTowards(Current, Target, rate * d);
        return Current;
    }
}
}
