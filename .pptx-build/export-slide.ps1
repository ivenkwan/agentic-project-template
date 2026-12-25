param(
  [string]$pptx = 'Z:\GITHUB\agentic-project-template\Bank-Operating-Model.pptx',
  [string]$out = 'Z:\GITHUB\agentic-project-template\.pptx-build\qa\render1.png'
)
$pp = New-Object -ComObject PowerPoint.Application
$pres = $pp.Presentations.Open($pptx, $true, $false, $false)
$pres.Slides[1].Export($out, 'PNG', 2667, 1500)
$pres.Close()
$pp.Quit()
Write-Output 'exported'
