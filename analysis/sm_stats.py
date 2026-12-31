from sm_proportions import *
from UnityPy.helpers.MeshHelper import MeshHandler
for k in ['Hips','Head','UpperLeg_L','LowerLeg_L','Foot_L','UpperArm_L','Hand_L','Toes_L','Toe_L','Breast_L']:
    print(k,source.get(k),target.get(k))
for item in clothes:
    if item['对应物件'] not in ('白衬衫','百褶裙','胸衣','内裤','长筒袜','运动鞋','复古夹克'):continue
    ren=objects[item['渲染组件']].read()
    m=ren.m_Mesh.read()
    h=MeshHandler(m);h.process()
    a=np.array(h.m_Vertices)
    print(item['对应物件'],len(a),a.min(0),a.max(0),len(h.get_triangles()),len(m.m_BindPose),[k.name for k in m.m_Shapes.channels][:9])
    print(item['材质'],item['主贴图'])
    print('verts',a[0],h.m_UV0[0], 'weights', h.m_BoneIndices[0],h.m_BoneWeights[0])

