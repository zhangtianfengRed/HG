using System;
using System.Collections.Generic;
using UnityEngine;

public sealed partial class SourceWardrobe
{
#pragma warning disable 0649
    [Serializable] class UrpMap { public string key,id; public float[] uv; }
    [Serializable] class Number { public string key; public float value; }
    [Serializable] class UrpProfile {
        public string id,shader;
        public int queue;
        public string[] keywords,disabled;
        public Number[] numbers;
        public Param[] colors;
        public UrpMap[] maps;
    }
#pragma warning restore 0649
    readonly Dictionary<string,float> clothGloss=new Dictionary<string,float>();
    static Shader LookShader(string name){
        var template=Resources.Load<Material>("ManakaToon/"+name.Replace('/','_').Replace(' ','_'));
        Shader result=template ? template.shader : Shader.Find(name);
        if(result && result.name==name && result.isSupported)return result;
        Debug.LogWarning("无法使用 "+name+"，回退到 URP/Lit");
        return Shader.Find("Universal Render Pipeline/Lit");
    }
}
