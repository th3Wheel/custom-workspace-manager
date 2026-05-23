# fix_fritzing_module_id.ps1
param(
  [string]$PartsRoot = "$env:USERPROFILE\OneDrive\Documents\Fritzing\parts",
  [string]$TargetFileName = "M5StackIR_abae6d382bd447bc2d240960f13802e3_3.fzp",
  [string]$OldModuleId = "M5StackIR_abae6d382bd447bc2d240960f13802e3_3"
)

function Get-ShortHash([string]$s) {
  $md5 = [System.Security.Cryptography.MD5]::Create()
  $bytes = [System.Text.Encoding]::UTF8.GetBytes($s)
  $hash = $md5.ComputeHash($bytes)
  ($hash | ForEach-Object { $_.ToString("x2") }) -join "" | Select-String -Pattern '^(.{8})' | ForEach-Object { $_.Matches[0].Groups[1].Value }
}

Write-Host "Scanning for .fzp files under $PartsRoot ..."
$fzpFiles = Get-ChildItem -Path $PartsRoot -Recurse -Filter *.fzp -ErrorAction SilentlyContinue
$duplicates = @()
foreach ($f in $fzpFiles) {
  $content = Get-Content -Raw -Path $f.FullName -ErrorAction SilentlyContinue
  if ($content -match "<moduleId>\s*([^<]+)\s*</moduleId>") {
    $mid = $matches[1].Trim()
    if ($mid -eq $OldModuleId) { $duplicates += $f.FullName }
  }
}

Write-Host "Found $($duplicates.Count) occurrences of moduleId '$OldModuleId'."
$duplicates | ForEach-Object { Write-Host $_ }

$targetPath = Join-Path -Path $PartsRoot -ChildPath ("user\" + $TargetFileName)
if (-not (Test-Path $targetPath)) {
  Write-Host "Target file not found at $targetPath. Searching globally..."
  $found = $fzpFiles | Where-Object {
    (Get-Content -Raw -Path $_.FullName) -match "<moduleId>\s*${OldModuleId}\s*</moduleId>"
  }
  if ($found.Count -gt 0) { $targetPath = $found[0].FullName } else { Write-Host "Target .fzp not found. Exiting."; exit 1 }
}

$xml = Get-Content -Raw -Path $targetPath
if ($xml -notmatch "<moduleId>\s*([^<]+)\s*</moduleId>") { Write-Host "No moduleId found in $targetPath. Exiting."; exit 1 }
$currentModuleId = $matches[1].Trim()
Write-Host "Current moduleId in file is '$currentModuleId'."

$short = Get-ShortHash $currentModuleId
$newModuleId = "m5stack_ir_${short}_v1"
Write-Host "New moduleId will be '$newModuleId'."

Copy-Item -Path $targetPath -Destination ($targetPath + ".bak") -Force
Write-Host "Backup created: $targetPath.bak"

$newXml = $xml -replace ("<moduleId>\s*"+[regex]::Escape($currentModuleId)+ "\s*</moduleId>"), "<moduleId>$newModuleId</moduleId>"
Set-Content -Path $targetPath -Value $newXml -Encoding UTF8
Write-Host "Replaced moduleId inside $targetPath."

$dir = Split-Path -Parent $targetPath
$newFileName = $newModuleId + ".fzp"
$newPath = Join-Path -Path $dir -ChildPath $newFileName
Rename-Item -Path $targetPath -NewName $newFileName -Force
Write-Host "Renamed file to $newFileName."

Write-Host "Updating references to old moduleId across $PartsRoot ..."
Get-ChildItem -Path $PartsRoot -Recurse -Filter *.fzp -ErrorAction SilentlyContinue | ForEach-Object {
  $p = $_.FullName
  (Get-Content -Raw -Path $p) -replace [regex]::Escape($currentModuleId), $newModuleId | Set-Content -Path $p -Encoding UTF8
}
Write-Host "Reference update complete."

Write-Host "Done. New moduleId: $newModuleId. Please restart Fritzing and validate the part."
