$ErrorActionPreference = 'Stop'
$pptx = 'Z:\GITHUB\agentic-project-template\The-Evolution-of-AI-Agents.pptx'
$outDir = 'Z:\GITHUB\agentic-project-template\.pptx-build\render'
if (Test-Path $outDir) { Remove-Item $outDir -Recurse -Force }
New-Item -ItemType Directory -Path $outDir | Out-Null
$pp = New-Object -ComObject PowerPoint.Application
try {
  $pres = $pp.Presentations.Open($pptx, $true, $false, $false)
  $pres.Export($outDir, 'PNG', 1600, 900)
  $pres.Close()
} finally {
  $pp.Quit()
}
Get-ChildItem $outDir | Select-Object -ExpandProperty Name
