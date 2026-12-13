param([ValidateSet('auto','audit','maintain','harden','sync','ota','rollback','finish','screen')][string]$Action='auto', [Parameter(ValueFromRemainingArguments=$true)][string[]]$Extra)
$ErrorActionPreference='Stop'
$root=$PSScriptRoot
$python=Get-Command python3,python,py -ErrorAction SilentlyContinue | Select-Object -First 1
if(!$python){throw 'Install Python 3.10+ from python.org.'}
$adb=Get-Command adb -ErrorAction SilentlyContinue
if(!$adb -and !(Test-Path (Join-Path $root 'platform-tools'))){Write-Host 'Install official Android Platform Tools: https://developer.android.com/tools/releases/platform-tools'; throw 'ADB not found. No unverified binaries are downloaded.'}
& $python.Source (Join-Path $root 'tryhardtoxin.py') $Action @Extra
exit $LASTEXITCODE
