$ErrorActionPreference="Stop"
$u="http://127.0.0.1:51977"
if(Test-Path extracted/DecryptedExport){throw "exists"}
$proc=Start-Process D:/rev/tools/assetripper-2.0.0/AssetRipper.GUI.Free.exe -WindowStyle Hidden -ArgumentList '--headless --port 51977 --log-path validation/decrypted.log' -PassThru -RedirectStandardOutput "$PWD/validation/decrypted.txt" -RedirectStandardError "$PWD/validation/decrypted.err"
try {
Start-Sleep 3
curl.exe --noproxy "*" -fsS -d "ScriptContentLevel=Level1&ScriptExportMode=DllExportWithoutRenaming&EnableStaticMeshSeparation=true&PreferOriginalTextureExtension=true" "$u/Settings/Update" -o validation/decrypted-config.html
if($LASTEXITCODE){throw "settings"}
curl.exe --noproxy "*" -fsS --data-urlencode "path=$PWD\extracted\Decrypted" "$u/LoadFolder" -o validation/decrypted-load.html
if($LASTEXITCODE){throw "load"}
curl.exe --noproxy "*" -fsS --data-urlencode "Path=$PWD\extracted\DecryptedExport" "$u/Export/UnityProject" -o validation/decrypted-export.html
if($LASTEXITCODE){throw "export"}
} finally {if(!$proc.HasExited){$proc.Kill()}}
