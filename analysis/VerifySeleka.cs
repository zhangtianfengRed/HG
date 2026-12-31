using System;
using UnityEngine;
using UnityEditor;
using System.Linq;
using UnityEngine.Playables;
using UnityEngine.Animations;
using Object=UnityEngine.Object;
public static class VerifySeleka {
 public static void Run(){
 var root=Object.Instantiate(AssetDatabase.LoadAssetAtPath<GameObject>("Assets/SelekaTestRig.prefab"));
 var body=SelestiaOutfit.Body(root.transform);
 var animator=root.GetComponent<Animator>();
 animator.cullingMode=AnimatorCullingMode.AlwaysAnimate;
 animator.Rebind();
 if(!animator.isHuman || !animator.avatar.isValid)throw new Exception("invalid rig");
 var preview=root.AddComponent<SelekaPreview>();preview.Init(animator,root.transform);
 var outfits=Resources.LoadAll<GameObject>("SelekaPack/Clothes").Select(p=>Object.Instantiate(p).GetComponent<SelestiaOutfit>()).ToArray();
 foreach(var item in outfits){
  item.Bind(body);
  var r=item.GetComponent<SkinnedMeshRenderer>();
  if(r.sharedMesh.subMeshCount!=r.sharedMaterials.Length|| r.sharedMaterials.Any(m=>!m||!m.shader.isSupported))throw new Exception(item.label+" material mismatch");
 }
 var clips=Resources.LoadAll<AnimationClip>("SelekaPack/Motions");
 var props=Resources.LoadAll<GameObject>("SelekaPack/Props");
 foreach(var prop in props){
  var mesh=prop.GetComponent<MeshFilter>().sharedMesh;var r=prop.GetComponent<MeshRenderer>();
  if(!mesh||r.sharedMaterials.Length!=mesh.subMeshCount||r.sharedMaterials.Any(m=>!m))throw new Exception(prop.name);
 }
 var catalog=new GearCatalog();catalog.Load(outfits.ToList(),true);
 if(catalog.packs.Length!=1 || outfits.Count(x=>x.partType==6)!=15 || outfits.Count(x=>x.partType==8)!=1)throw new Exception("catalog");
 foreach(var item in outfits)item.gameObject.SetActive(false);
 foreach(var item in outfits.Where(x=>x.partType==6))item.Wear(outfits);
 if(outfits.Count(x=>x.gameObject.activeSelf)!=1)throw new Exception("hair swap");
 foreach(var x in outfits)x.gameObject.SetActive(true);
 var foreign=Resources.LoadAll<GameObject>("GearImports").First(g=>g.GetComponent<SelestiaOutfit>());
 var sampleOther=Object.Instantiate(foreign).GetComponent<SelestiaOutfit>();
 var normal=new GearCatalog();normal.Load(new System.Collections.Generic.List<SelestiaOutfit>{sampleOther});
 normal.other=catalog;catalog.other=normal;
 normal.Wear(sampleOther);
 if(outfits.Any(x=>x.gameObject.activeSelf))throw new Exception("cross catalog");
 catalog.Wear(outfits.First());
 if(sampleOther.gameObject.activeSelf||normal.packs.Any(p=>p.Key=="Seleka-san · NPC"))throw new Exception("catalog reverse");
 Debug.Log("Separate catalogs PASS both directions");
 var bake=new Mesh();int tests=0;
 foreach(var clip in clips){
  var graph=PlayableGraph.Create("test");
  var sample=Object.Instantiate(clip);sample.events=new AnimationEvent[0];
  AnimationPlayableOutput.Create(graph,"preview",animator).SetSourcePlayable(AnimationClipPlayable.Create(graph,sample));
  graph.Play();graph.Evaluate(clip.length*.45f);
  foreach(var item in outfits){
   item.GetComponent<SkinnedMeshRenderer>().BakeMesh(bake);
   if(bake.vertexCount!=item.garmentMesh.vertexCount || !(bake.bounds.size.sqrMagnitude>0 && bake.bounds.size.sqrMagnitude<20))throw new Exception(item.label+" "+bake.bounds);
   tests++;
  }
  Debug.Log("Seleka sampled "+clip.name+" hand="+animator.GetBoneTransform(HumanBodyBones.LeftHand).position);
  graph.Destroy();Object.DestroyImmediate(sample);
 }
 if(tests!=74*16||props.Length!=6)throw new Exception("counts "+tests);
 Debug.Log($"Seleka PASS garments={outfits.Length} motions={clips.Length} props={props.Length} baked={tests}");
 }
}


