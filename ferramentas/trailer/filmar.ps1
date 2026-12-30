# powershell -File ferramentas\trailer\filmar.ps1 tomada1,tomada2   -> build\trailer\<tomada>.avi
param([string]$quais)
$env:SEM_TELA_CHEIA='1'
New-Item build\trailer -ItemType Directory -Force | Out-Null
foreach($n in $quais.Split(',')) {
  $env:TOMADA=$n
  & $env:GODOT --path . --rendering-method forward_plus --windowed --position '-6000,0' --resolution 1920x1080 --fixed-fps 60 --write-movie "build/trailer/$n.avi" -s ferramentas/trailer/diretor.gd 2>&1 | Select-String 'COMECA|TERMINA|SCRIPT ERROR|at: _|Parse' | Out-File "build\trailer\$n.txt" -Encoding utf8
  "$n $((Get-Content "build\trailer\$n.txt") -join ' | ')"
}
