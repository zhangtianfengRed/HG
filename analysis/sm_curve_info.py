from sm_inspect import *
for r in clips:
 if r['片段名'] in ('Pose Eye Close','Expression_Flustered','Vibrator','Covering Breasts','Pose Mouth Smile','Yawn'):
    a=objects[r['资源ID']].read()
    mc=a.m_MuscleClip.m_Clip.data
    print(a.m_Name,len(a.m_ClipBindingConstant.genericBindings),a.m_MuscleClip.m_StopTime,mc.m_StreamedClip.curveCount,mc.m_DenseClip.m_CurveCount,len(mc.m_ConstantClip.data), str(mc.m_ConstantClip.data[:8]))
    print('stream',mc.m_StreamedClip.data[:12],str(mc.m_DenseClip)[:100])

