$ErrorActionPreference="Stop"
$u="http://127.0.0.1:52996"
if(Test-Path extracted/SelekaStatic){throw "exists"}
$proc=Start-Process D:/rev/tools/assetripper-2.0.0/AssetRipper.GUI.Free.exe -WindowStyle Hidden -ArgumentList '--headless --port 52996 --log-path validation/seleka-ar.log' -PassThru -RedirectStandardOutput "$PWD/validation/seleka-ar.txt" -RedirectStandardError "$PWD/validation/seleka-ar.err"
try {
Start-Sleep 3
curl.exe --noproxy "*" -fsS -d "ScriptContentLevel=Level1&ScriptExportMode=DllExportWithoutRenaming&EnableStaticMeshSeparation=true&PreferOriginalTextureExtension=true" "$u/Settings/Update" -o validation/seleka-config.html
if($LASTEXITCODE){throw "settings"}
$d=(Get-ChildItem ../seleka-san/input -Recurse -Filter data.unity3d).FullName
curl.exe --noproxy "*" -fsS --data-urlencode "path=$d" "$u/LoadFile" -o validation/seleka-load.html
if($LASTEXITCODE){throw "load"}
curl.exe --noproxy "*" -fsS --data-urlencode "Path=$PWD\extracted\SelekaStatic" "$u/Export/UnityProject" -o validation/seleka-export.html
if($LASTEXITCODE){throw "export"}
} finally {if(!$proc.HasExited){$proc.Kill()}}

