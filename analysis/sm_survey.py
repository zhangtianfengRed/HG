from sm_inspect import *
from UnityPy.helpers.MeshHelper import MeshHandler
import numpy as np
def idof(x):return re.findall(r'\[([a-zA-Z0-9.]+:-?\d+)\]',x)[0]
def row_data(x):
    k=x['节点ID']
    go=objects[k].read()
    t=go.m_Component[0].component.read()
    m=objects[idof(x['网格'])].read()
    h=MeshHandler(m);h.process()
    return go,t,m,h
if __name__=='__main__':
    for x in load('模型与挂点'):
        cat=x['分类']
        if cat not in ('穿戴','手持','特殊道具','头发与发饰','兔装附加节点','泳装附加节点','手机') and not(cat=='掉落' and x['对应物件'] in ['长筒袜','运动鞋','白衬衫']):continue
        if not x['模型文件']:continue
        go,t,m,h=row_data(x)
        v=np.array(h.m_Vertices)
        print(cat,x['对应物件'],x['节点名'],x['节点ID'],len(m.m_BindPose),len(v),len(h.get_triangles()),np.round(v.min(0),4),np.round(v.max(0),4),len(h.m_UV0 or []),x['角色标识'])

