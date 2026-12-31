from sm_inspect import *
import zlib
props={zlib.crc32(x['节点路径'].partition('/')[2].encode()):x['节点ID'] for x in load('模型与挂点') if x['节点路径'].startswith('PlayerArmature/')}
props.update({zlib.crc32(x['节点路径'].partition('/')[2].rsplit('/',1)[0].encode()):x['节点ID']+' parent' for x in load('模型与挂点') if x['分类']=='特殊道具'})
for x in clips:
    a=objects[x['资源ID']].read()
    bs=[(b.path,props.get(b.path)) for b in a.m_ClipBindingConstant.genericBindings if b.typeID==1]
    if bs:print(a.m_Name,bs[:5])
    if a.m_Name=='Vibrator':
        m=a.m_MuscleClip.m_Clip.data
        print(m.m_StreamedClip.curveCount, m.m_DenseClip.m_CurveCount, str(m.m_ConstantClip.data)[:160],str(m.m_DenseClip.m_SampleArray)[:240])
