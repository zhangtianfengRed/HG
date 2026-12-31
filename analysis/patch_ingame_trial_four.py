from pathlib import Path

p = Path('D:/rev/projects/secret-flasher-manaka/recreation/Recovered/Assets/Editor/InGameTrial.cs')
txt = p.read_text(encoding='utf-8')

usings_old = 'using ExposureUnnoticed2.Object3D.Player.Scripts.Clothes;\n'
usings_new = usings_old + '''using UnityEngine.Rendering.PostProcessing;
using UnityEngine.Animations.Rigging;
using AkilliMum.Standard.Mirror;
'''
assert usings_old in txt
txt = txt.replace(usings_old, usings_new, 1)

txt = txt.replace('if(EditorApplication.timeSinceStartup - started > 150)', 'if(EditorApplication.timeSinceStartup - started > 280)', 1)

old_tail = '''                SaveSystem.Delete(0);
                SaveSystem.CurrentSlot = -1;
                SaveSystem.Current = null;
                uiMgr.OnGameOver();
                var go = uiMgr.gameOverController;
                Debug.Log("InGameTrial gameover controller=" + (go ? go.currentState.ToString() : "null") + " forceDeActive=" + uiMgr.IsForceDeActive);
                if(!go || go.currentState == 0) throw new Exception("game over not triggered");
                go.End();
                uiMgr.ResetForceDeActive();
                PlayerLocomotion.TestMode = false;
                Debug.Log("InGameTrial EXTENDED PASSED walk=" + walkDist + " run=" + runDist);
                End(0); return;'''
new_tail = '''                SaveSystem.Delete(0);
                SaveSystem.CurrentSlot = -1;
                SaveSystem.Current = null;
                SetupFourSystemsRigs();
                phase = 18; Next(1.4); return;
            }
            if(phase == 18) {
                RunPhase18PhysicsAndRigChecks();
                phase = 19; Next(0.5); return;
            }
            if(phase == 19) {
                RunPhase19PostAndMirrorChecks();
                var uiMgr2 = InGameUiManager.Instance;
                uiMgr2.OnGameOver();
                var go = uiMgr2.gameOverController;
                Debug.Log("InGameTrial gameover controller=" + (go ? go.currentState.ToString() : "null") + " forceDeActive=" + uiMgr2.IsForceDeActive);
                if(!go || go.currentState == 0) throw new Exception("game over not triggered");
                go.End();
                uiMgr2.ResetForceDeActive();
                PlayerLocomotion.TestMode = false;
                Debug.Log("InGameTrial EXTENDED PASSED walk=" + walkDist + " run=" + runDist);
                End(0); return;'''
assert old_tail in txt
txt = txt.replace(old_tail, new_tail, 1)

helpers = '''
    // --- Four systems verification: DynamicBone/Collider, Rigging ChainIK, PostProcessing, Planar Mirror ---
    static GameObject dbChainGoB, dbColGo, ppTestCamGo, ppTestVolGo;
    static DynamicBone dbTestA, dbTestB;
    static Transform seg1A, seg1B, tipB;
    static Vector3 seg1InitA, sphereCenterB;
    static DynamicBoneCollider sphereColB;
    static PostProcessLayer ppTestLayer;
    static PostProcessVolume ppTestVolume;
    static PostProcessProfile ppTestProfile;
    static ColorGrading ppCg;
    static RenderTexture ppTestRt;

    static DynamicBone BuildTestChain(string name, Vector3 pos, out Transform seg1, out Transform tip) {
        var rootGo = new GameObject(name);
        rootGo.transform.position = pos;
        rootGo.transform.rotation = Quaternion.identity;
        GameObject s0 = new GameObject("seg0"); s0.transform.SetParent(rootGo.transform, false); s0.transform.localPosition = Vector3.zero;
        GameObject s1 = new GameObject("seg1"); s1.transform.SetParent(s0.transform, false); s1.transform.localPosition = new Vector3(0.15f, 0f, 0f);
        GameObject s2 = new GameObject("seg2"); s2.transform.SetParent(s1.transform, false); s2.transform.localPosition = new Vector3(0.15f, 0f, 0f);
        GameObject s3 = new GameObject("tip"); s3.transform.SetParent(s2.transform, false); s3.transform.localPosition = new Vector3(0.15f, 0f, 0f);
        var db = rootGo.AddComponent<DynamicBone>();
        db.enabled = false;
        db.m_Root = s0.transform;
        db.m_Damping = 0.05f; db.m_Elasticity = 0.05f; db.m_Stiffness = 0f; db.m_Inert = 0.2f;
        db.m_Radius = 0.01f; db.m_Gravity = new Vector3(0f, -1.5f, 0f); db.m_Force = Vector3.zero;
        db.m_EndLength = 0f; db.m_EndOffset = Vector3.zero;
        db.m_UpdateRate = 60f; db.m_UpdateMode = DynamicBone.UpdateMode.Default; db.m_BlendWeight = 1f; db.m_Multithread = false;
        seg1 = s1.transform; tip = s3.transform;
        return db;
    }

    static void SetupFourSystemsRigs() {
        DynamicBone tmpTip1, tmpTip2;
        dbTestA = BuildTestChain("DBTestChainA", new Vector3(1000f, 80f, 1000f), out seg1A, out tmpTip1);
        seg1InitA = seg1A.position;
        dbTestB = BuildTestChain("DBTestChainB", new Vector3(1010f, 80f, 1000f), out seg1B, out tipB);
        dbTestA.enabled = true;
        dbTestB.enabled = true;
        dbColGo = new GameObject("DBTestSphereCollider");
        sphereCenterB = dbTestB.transform.position + new Vector3(0f, -0.15f, 0f);
        dbColGo.transform.position = sphereCenterB;
        sphereColB = dbColGo.AddComponent<DynamicBoneCollider>();
        sphereColB.m_Radius = 0.11f; sphereColB.m_Height = 0f; sphereColB.m_Radius2 = 0f;
        sphereColB.m_Center = Vector3.zero;
        sphereColB.m_Direction = DynamicBoneColliderBase.Direction.Y;
        sphereColB.m_Bound = DynamicBoneColliderBase.Bound.Outside;
        dbTestB.m_Colliders = new List<DynamicBoneColliderBase> { sphereColB };

        // PostProcessing test camera + global volume profile on dedicated layer 28.
        var sceneLayers = UnityEngine.Object.FindObjectsOfType<PostProcessLayer>();
        UnityEngine.Object resObj = null;
        foreach(var sl in sceneLayers) {
            var so = new UnityEditor.SerializedObject(sl);
            var prop = so.FindProperty("m_Resources");
            if(prop != null && prop.objectReferenceValue != null) { resObj = prop.objectReferenceValue; break; }
        }
        if(resObj == null) throw new Exception("scene PostProcessLayer m_Resources not resolved");
        var ppRes = (PostProcessResources)resObj;
        Debug.Log("InGameTrial PP sceneLayers=" + sceneLayers.Length + " res=" + ppRes.name + " bloomShader=" + (ppRes.shaders.bloom ? ppRes.shaders.bloom.name : "null") + " bloomSupported=" + (ppRes.shaders.bloom && ppRes.shaders.bloom.isSupported));
        if(!ppRes.shaders.bloom || !ppRes.shaders.bloom.isSupported) throw new Exception("official bloom shader missing or unsupported");

        ppTestCamGo = new GameObject("PPTestCamera");
        ppTestCamGo.transform.position = new Vector3(1500f, 300f, 1500f);
        ppTestCamGo.layer = 28;
        var cam = ppTestCamGo.AddComponent<Camera>();
        cam.enabled = false;
        cam.clearFlags = CameraClearFlags.SolidColor;
        cam.backgroundColor = new Color(0.8f, 0.8f, 0.8f, 1f);
        cam.cullingMask = 0;
        cam.allowHDR = true;
        cam.nearClipPlane = 0.1f; cam.farClipPlane = 100f;
        ppTestRt = new RenderTexture(64, 64, 24, RenderTextureFormat.ARGB32);
        ppTestRt.Create();
        cam.targetTexture = ppTestRt;
        ppTestLayer = ppTestCamGo.AddComponent<PostProcessLayer>();
        var lso = new UnityEditor.SerializedObject(ppTestLayer);
        lso.FindProperty("m_Resources").objectReferenceValue = resObj;
        lso.ApplyModifiedPropertiesWithoutUndo();
        ppTestLayer.volumeTrigger = ppTestCamGo.transform;
        ppTestLayer.volumeLayer = 1 << 28;
        ppTestLayer.antialiasingMode = PostProcessLayer.Antialiasing.None;

        ppTestVolGo = new GameObject("PPTestGlobalVolume");
        ppTestVolGo.layer = 28;
        ppTestVolGo.transform.position = new Vector3(1500f, 300f, 1500f);
        ppTestVolume = ppTestVolGo.AddComponent<PostProcessVolume>();
        ppTestVolume.isGlobal = true;
        ppTestVolume.weight = 1f;
        ppTestVolume.priority = 1000f;
        ppTestProfile = ScriptableObject.CreateInstance<PostProcessProfile>();
        ppCg = ppTestProfile.AddSettings<ColorGrading>();
        ppCg.active = true;
        ppCg.enabled.Override(true);
        ppCg.tonemapper.Override(Tonemapper.None);
        ppCg.colorFilter.Override(new Color(1f, 0.15f, 0.15f));
        ppTestVolume.sharedProfile = ppTestProfile;
        Debug.Log("InGameTrial PP test rig ready volumes=" + UnityEngine.Object.FindObjectsOfType<PostProcessVolume>().Length + " profileSettings=" + ppTestProfile.settings.Count);
    }

    static Color AverageRtColor(RenderTexture rt, out int redDominantPixels) {
        var prev = RenderTexture.active;
        RenderTexture.active = rt;
        var tex = new Texture2D(rt.width, rt.height, TextureFormat.RGB24, false);
        tex.ReadPixels(new Rect(0, 0, rt.width, rt.height), 0, 0);
        tex.Apply();
        RenderTexture.active = prev;
        var px = tex.GetPixels();
        float r = 0f, g = 0f, b = 0f;
        int redDom = 0;
        foreach(var c in px) {
            r += c.r; g += c.g; b += c.b;
            if(c.r > c.g + 0.25f && c.r > c.b + 0.25f) redDom++;
        }
        UnityEngine.Object.Destroy(tex);
        float inv = 1f / Mathf.Max(1, px.Length);
        redDominantPixels = redDom;
        return new Color(r * inv, g * inv, b * inv, 1f);
    }

    static void RunPhase18PhysicsAndRigChecks() {
        // 1. DynamicBone free swing vs collider-deflected chain.
        float dropA = seg1InitA.y - seg1A.position.y;
        float movedA = Vector3.Distance(seg1InitA, seg1A.position);
        Vector3 cB = sphereColB.transform.TransformPoint(sphereColB.m_Center);
        float distB = Vector3.Distance(seg1B.position, cB);
        float diffAB = Vector3.Distance(seg1A.position, seg1B.position);
        Debug.Log("InGameTrial DynamicBone chainA drop=" + dropA + " moved=" + movedA + " chainB distFromSphereCenter=" + distB + " seg1AtoB=" + diffAB);

        // Direct collider math unit check (OutsideSphere -> distance = radius + particleRadius).
        var uGo = new GameObject("UnitColTest");
        uGo.transform.position = new Vector3(500f, 0f, 500f);
        var uCol = uGo.AddComponent<DynamicBoneCollider>();
        uCol.m_Radius = 0.2f; uCol.m_Height = 0f; uCol.m_Radius2 = 0f; uCol.m_Center = Vector3.zero;
        uCol.m_Bound = DynamicBoneColliderBase.Bound.Outside;
        uCol.Prepare();
        Vector3 pt = uGo.transform.position + new Vector3(0.05f, 0f, 0f);
        bool hit = uCol.Collide(ref pt, 0.02f);
        float dCenter = Vector3.Distance(pt, uGo.transform.position);
        UnityEngine.Object.Destroy(uGo);
        Debug.Log("InGameTrial DynamicBoneCollider unit hit=" + hit + " pushedDist=" + dCenter);
        if(!hit || Mathf.Abs(dCenter - 0.22f) > 0.002f) throw new Exception("DynamicBoneCollider.Collide sphere math wrong: " + dCenter);
        if(dropA < 0.03f || movedA < 0.03f) throw new Exception("DynamicBone chain did not swing under gravity: drop=" + dropA);
        if(distB < 0.11f - 0.03f || diffAB < 0.04f) throw new Exception("DynamicBone collider did not deflect chain enough: distB=" + distB + " diffAB=" + diffAB);

        var playerDbs = PlayerController.Instance.GetComponentsInChildren<DynamicBone>(true);
        int enabledDb = 0;
        foreach(var d in playerDbs) if(d.enabled && d.m_Root) enabledDb++;
        Debug.Log("InGameTrial player DynamicBone components=" + playerDbs.Length + " enabledWithRoot=" + enabledDb);
        if(playerDbs.Length == 0) throw new Exception("player prefab has no DynamicBone components");

        // 2. Animation Rigging: official RigBuilder graph + ChainIKConstraint convergence.
        var rbs = UnityEngine.Object.FindObjectsOfType<RigBuilder>();
        RigBuilder rb = null;
        foreach(var r in rbs) { if(r.gameObject.name == "HandcuffsChain") rb = r; }
        if(!rb) rb = rbs.Length > 0 ? rbs[0] : null;
        if(!rb) throw new Exception("no RigBuilder in scene");
        if(!rb.graph.IsValid()) {
            bool built = rb.Build();
            Debug.Log("InGameTrial rebuilt RigBuilder graph built=" + built);
        }
        if(!rb.graph.IsValid()) throw new Exception("RigBuilder graph invalid");
        Debug.Log("InGameTrial RigBuilder on " + rb.gameObject.name + " active=" + rb.gameObject.activeInHierarchy + " layers=" + rb.layers.Count + " graphValid=" + rb.graph.IsValid() + " playing=" + rb.graph.IsPlaying() + " outputs=" + rb.graph.GetOutputCount());

        ChainIKConstraint chainIK = rb.GetComponentInChildren<ChainIKConstraint>(true);
        if(!chainIK) chainIK = UnityEngine.Object.FindObjectOfType<ChainIKConstraint>();
        if(!chainIK) throw new Exception("ChainIKConstraint missing");
        ChainIKConstraintData cd = chainIK.data;
        Transform rootT = cd.root, tipT = cd.tip, targetT = cd.target;
        if(!rootT || !tipT || !targetT) throw new Exception("ChainIK root/tip/target missing");
        Vector3 origTarget = targetT.position;
        Vector3 tipBefore = tipT.position;
        Vector3 toRoot = (rootT.position - origTarget).normalized;
        if(toRoot.sqrMagnitude < 0.001f) toRoot = Vector3.right;
        Vector3 shifted = origTarget + toRoot * 0.1f;
        float initialDist = Vector3.Distance(tipBefore, shifted);
        rb.graph.Play();
        for(int i = 0; i < 12; i++) {
            targetT.position = shifted;
            rb.Evaluate(0.016f);
        }
        Vector3 tipAfter = tipT.position;
        float finalDist = Vector3.Distance(tipAfter, shifted);
        targetT.position = origTarget;
        rb.Evaluate(0.016f);
        Debug.Log("InGameTrial ChainIK weight=" + chainIK.weight + " root=" + rootT.name + " tip=" + tipT.name + " target=" + targetT.name + " tipBeforeToShifted=" + initialDist + " tipAfterToShifted=" + finalDist + " tipMoved=" + Vector3.Distance(tipAfter, tipBefore));
        if(finalDist > initialDist - 0.015f && finalDist > 0.05f) throw new Exception("ChainIK did not converge toward target: before=" + initialDist + " after=" + finalDist);
    }

    static void RunPhase19PostAndMirrorChecks() {
        // 3. PostProcessing pixel-level effect check on test camera render target.
        var testCam = ppTestCamGo.GetComponent<Camera>();
        ppTestLayer.enabled = false;
        testCam.Render();
        int redOff;
        Color avgOff = AverageRtColor(ppTestRt, out redOff);
        ppTestLayer.enabled = true;
        testCam.Render();
        int redOn;
        Color avgOn = AverageRtColor(ppTestRt, out redOn);
        Debug.Log("InGameTrial PostProcessing render avgOff=" + avgOff + " avgOn=" + avgOn + " expectedRedFilter=(1,0.15,0.15)");
        if(avgOff.g < 0.6f) throw new Exception("PostProcessing baseline render unexpected color " + avgOff);
        if(!(avgOn.g < avgOff.g * 0.5f && avgOn.b < avgOff.b * 0.5f && avgOn.r > avgOff.r * 0.7f)) throw new Exception("PostProcessing ColorGrading effect did not alter render output");
        var sceneVols = UnityEngine.Object.FindObjectsOfType<PostProcessVolume>();
        int validProfiles = 0;
        foreach(var v in sceneVols) if(v.sharedProfile && v.sharedProfile.settings != null && v.sharedProfile.settings.Count > 0) validProfiles++;
        Debug.Log("InGameTrial scene PostProcessVolumes=" + sceneVols.Length + " withNonEmptyProfiles=" + validProfiles);

        UnityEngine.Object.Destroy(ppTestCamGo);
        UnityEngine.Object.Destroy(ppTestVolGo);
        UnityEngine.Object.Destroy(ppTestProfile);
        UnityEngine.Object.Destroy(ppCg);
        ppTestRt.Release();
        UnityEngine.Object.Destroy(ppTestRt);

        // 4. Planar mirror real-time reflection check on Apartment Plane Mirror.
        Renderer pmRenderer = null;
        foreach(var r in UnityEngine.Object.FindObjectsOfType<MeshRenderer>(true)) if(r.name == "Plane Mirror") pmRenderer = r;
        if(!pmRenderer) throw new Exception("Plane Mirror renderer not found in scene");
        if(!pmRenderer.gameObject.activeSelf) pmRenderer.gameObject.SetActive(true);
        var mms = UnityEngine.Object.FindObjectsOfType<AkilliMum.Standard.Mirror.MirrorManager>(true);
        MirrorManager mm = null;
        foreach(var m in mms) if(m.gameObject.name == "MainCamera") mm = m;
        if(!mm && mms.Length > 0) mm = mms[0];
        if(!mm) throw new Exception("no MirrorManager in scene");
        if(!mm.gameObject.activeInHierarchy) mm.gameObject.SetActive(true);
        mm.enabled = true;
        mm.IsEnabled = true;

        Transform tr = pmRenderer.transform;
        Vector3 upAxis = tr.up.normalized;
        var backT = tr.Find("MirrorBack");
        if(backT && Vector3.Dot(backT.position - tr.position, upAxis) > 0f) upAxis = -upAxis;
        Vector3 planePos = tr.position;

        var srcGo = new GameObject("MirrorSrcCamTest");
        srcGo.transform.position = planePos + upAxis * 2.2f;
        srcGo.transform.rotation = Quaternion.LookRotation(-upAxis, Vector3.up);
        var srcCam = srcGo.AddComponent<Camera>();
        srcCam.enabled = false;
        srcCam.fieldOfView = 60f; srcCam.nearClipPlane = 0.1f; srcCam.farClipPlane = 100f;
        srcCam.clearFlags = CameraClearFlags.SolidColor;
        srcCam.backgroundColor = new Color(0.3f, 0.35f, 0.4f, 1f);

        Camera prevAttached = mm._cameraAttached;
        mm._cameraAttached = srcCam;
        mm.ReflectLayers = ~0;
        mm.EnsureInitialized();
        if(mm.MirrorCount < 1) throw new Exception("MirrorManager found 0 mirror surfaces");
        RenderTexture mirrorRt = pmRenderer.sharedMaterial.GetTexture("_ReflectionTex") as RenderTexture;
        if(!mirrorRt || !mirrorRt.IsCreated()) throw new Exception("Plane Mirror material _ReflectionTex is not a live RenderTexture");
        if(!pmRenderer.sharedMaterial.shader.isSupported) throw new Exception("mirror shader not supported/compiled");

        mm.RenderReflectionNow(true);
        int redBefore;
        Color cBefore = AverageRtColor(mirrorRt, out redBefore);
        Debug.Log("InGameTrial Mirror initialized mirrors=" + mm.MirrorCount + " texSize=" + mirrorRt.width + "x" + mirrorRt.height + " baseAvgColor=" + cBefore + " shaderSupported=" + pmRenderer.sharedMaterial.shader.isSupported);

        // Projection alignment on mirror plane points between source camera and oblique reflection camera.
        Vector3 testPt = planePos + tr.right * 0.15f;
        Vector4 c1 = srcCam.projectionMatrix * srcCam.worldToCameraMatrix * new Vector4(testPt.x, testPt.y, testPt.z, 1f);
        Vector4 c2 = mm.ReflectionCamera.projectionMatrix * mm.ReflectionCamera.worldToCameraMatrix * new Vector4(testPt.x, testPt.y, testPt.z, 1f);
        Vector2 uv1 = new Vector2(c1.x / c1.w, c1.y / c1.w);
        Vector2 uv2 = new Vector2(c2.x / c2.w, c2.y / c2.w);
        float uvDiff = Vector2.Distance(uv1, uv2);
        Debug.Log("InGameTrial Mirror plane-point UV alignment diff=" + uvDiff);

        // Live scene-change test: put bright red cube in front of mirror, render reflection, then move away.
        GameObject cube = GameObject.CreatePrimitive(PrimitiveType.Cube);
        cube.name = "MirrorRedCubeTest";
        UnityEngine.Object.Destroy(cube.GetComponent<Collider>());
        cube.layer = 0;
        cube.transform.position = planePos + upAxis * 1.0f + Vector3.up * 0.2f;
        cube.transform.localScale = new Vector3(0.7f, 0.7f, 0.7f);
        var uShader = Shader.Find("Unlit/Color");
        Material cmat = uShader ? new Material(uShader) : new Material(Shader.Find("Standard"));
        cmat.color = Color.red;
        cube.GetComponent<Renderer>().sharedMaterial = cmat;

        mm.RenderReflectionNow(true);
        int redDuring;
        Color cDuring = AverageRtColor(mirrorRt, out redDuring);
        cube.transform.position += Vector3.up * 200f;
        mm.RenderReflectionNow(true);
        int redAfterMove;
        Color cAfterMove = AverageRtColor(mirrorRt, out redAfterMove);
        UnityEngine.Object.Destroy(cube);
        UnityEngine.Object.Destroy(cmat);

        Debug.Log("InGameTrial Mirror live update cubePresent avg=" + cDuring + " redDomPixels=" + redDuring + " cubeRemoved avg=" + cAfterMove + " redDomPixels=" + redAfterMove + " renderedFrames=" + mm.RenderedFrames);
        if(uvDiff > 0.01f) throw new Exception("mirror reflection projection not aligned on mirror plane: " + uvDiff);
        if(!(cDuring.r - cAfterMove.r > 0.03f || redDuring - redAfterMove > 30)) throw new Exception("mirror RenderTexture did not reflect live red cube change");
        mm.RenderedFrames.ToString();
        mm._cameraAttached = prevAttached;
        UnityEngine.Object.Destroy(srcGo);

        if(dbTestA) UnityEngine.Object.Destroy(dbTestA.gameObject);
        if(dbTestB) UnityEngine.Object.Destroy(dbTestB.gameObject);
        if(dbColGo) UnityEngine.Object.Destroy(dbColGo);
    }
}
'''
# replace final closing brace of class
idx = txt.rstrip().rfind('}')
txt = txt[:idx].rstrip() + '\n' + helpers
p.write_text(txt, encoding='utf-8')
print('InGameTrial patched with four-system checks')
