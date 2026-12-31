import {registerHooks, createRequire} from 'node:module'
import {readFileSync, writeFileSync,existsSync} from 'node:fs'
import {fileURLToPath, pathToFileURL} from 'node:url'
const source = new URL('../../../rea/src/',import.meta.url)
const cache = createRequire(new URL('../../../.npm-cache/_npx/a1722018f28f9df2/node_modules/rea-agents/package.json',import.meta.url))
registerHooks({resolve(id,ctx,next){
  if(ctx.parentURL?.startsWith(source.href)){
    if(id==='zod') return next(pathToFileURL(cache.resolve(id)).href,ctx)
    if(id.startsWith('.') && id.endsWith('.js')){
      const ts=new URL(id.slice(0,-3)+'.ts',ctx.parentURL)
      if(existsSync(ts))return next(ts.href,ctx)
    }
  }
  return next(id,ctx)
}})
const {readIl2cppMetadataForLinking}=await import(new URL('il2cpp/Il2cppMetadataFile.ts',source))
const {linkIl2cppBinary}=await import(new URL('il2cpp/Il2cppBinaryFile.ts',source))
const base="D:/BaiduNetdiskDownload/C642999/Secret Missions/";
const {metadata:m,link}=readIl2cppMetadataForLinking(readFileSync(base+"Secret Missions_Data/il2cpp_data/Metadata/global-metadata.dat"));
const result=linkIl2cppBinary(readFileSync(base+"GameAssembly.dll"),m,link);
const image=m.images.find(x=>x.name==="Assembly-CSharp.dll");
const isGame=t=>t>=image.type_start && t<image.type_start+image.type_count;
const methods=[],fields=[];
for(const [index,r] of m.methods.entries()){
  const a=result.method_addresses[index];
  if(!isGame(r.declaring_type))continue;
  methods.push({owner:m.types[r.declaring_type].name,method:r.name,index,rva:a.rva,va:a.address});
}
for(const [index,r] of m.fields.entries()){
  if(!isGame(r.declaring_type))continue;
  fields.push({owner:m.types[r.declaring_type].name,field:r.name,index,type:result.field_types[index].name});
}
writeFileSync("validation/mission-probe/shop-symbols.json",JSON.stringify({methods,fields},(k,v)=>typeof v==="bigint"?"0x"+v.toString(16):v));
console.log(methods.length,fields.length,methods[0])
