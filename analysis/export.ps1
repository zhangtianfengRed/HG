$ErrorActionPreference="Stop"
$u="http://127.0.0.1:51976"
if(Test-Path extracted/Static){throw "exists"}
$proc=Start-Process D:/rev/tools/assetripper-2.0.0/AssetRipper.GUI.Free.exe -WindowStyle Hidden -ArgumentList '--headless --port 51976 --log-path validation/static.log' -PassThru -RedirectStandardOutput "$PWD/validation/static.txt" -RedirectStandardError "$PWD/validation/static.err"
try {
Start-Sleep 3
curl.exe --noproxy "*" -fsS -d "ScriptContentLevel=Level1&ScriptExportMode=DllExportWithoutRenaming&EnableStaticMeshSeparation=true&PreferOriginalTextureExtension=true" "$u/Settings/Update" -o validation/config.html
if($LASTEXITCODE){throw "settings"}
$d=Get-Content input/source.txt
curl.exe --noproxy "*" -fsS --data-urlencode "path=$d" "$u/LoadFolder" -o validation/load2.html
if($LASTEXITCODE){throw "load"}
curl.exe --noproxy "*" -fsS --data-urlencode "Path=$PWD\extracted\Static" "$u/Export/UnityProject" -o validation/export2.html
if($LASTEXITCODE){throw "export"}
} finally {if(!$proc.HasExited){$proc.Kill()}}
