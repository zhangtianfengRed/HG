using UnityEngine;
using UnityEngine.UI;
namespace Ricimi {
public sealed class Gradient:BaseMeshEffect {
    public Color Color1,Color2;
    [Range(-180,180)] public float Angle;
    // GameAssembly 1805cf44d..1805cf645: project relative to the RectTransform center.
    public override void ModifyMesh(VertexHelper mesh){
        if(!IsActive())return;
        var rect=graphic.rectTransform.rect;
        if(rect.width==0||rect.height==0)return;
        float a=Angle*Mathf.Deg2Rad;
        var axis=new Vector2(Mathf.Sin(a)/rect.width,Mathf.Cos(a)/rect.height);
        UIVertex v=default;
        for(int i=0;i<mesh.currentVertCount;i++){
            mesh.PopulateUIVertex(ref v,i);
            float t=.5f+Vector2.Dot((Vector2)v.position-rect.center,axis);
            v.color=(Color)v.color*Color.Lerp(Color2,Color1,t);
            mesh.SetUIVertex(v,i);
        }
    }
}
}
