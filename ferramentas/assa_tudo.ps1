# Assa as fases uma atras da outra no PC: powershell -File ferramentas/assa_tudo.ps1 bar,estacao [rapido]
param([string[]]$fases = @('bar','estacao','hotel','frigorifico','praca','secretaria','galeria'), [string]$modo = '')
Set-Location $PSScriptRoot\..; $env:PYTHONUTF8 = '1'; $env:SAIDA = ''; $env:GUARDA = ''; Set-Content build\assa_tudo.txt "comecou $(Get-Date -Format HH:mm:ss)"
foreach ($f in ($fases -split ',')) {
  $t = Get-Date; $a = @('ferramentas/gerar_fase.py', $f, 'ferramentas/fontes'); if ($modo) { $a += $modo }
  & build\blender\Scripts\python.exe @a 2>&1 | Out-File "build\assa_$f.txt" -Encoding utf8
  $m = Get-Content "build\assa_$f.txt" | Select-String 'mapa: media|Traceback|Error:|^pronto' | Select-Object -Last 4
  Add-Content build\assa_tudo.txt "$f $([int]((Get-Date) - $t).TotalSeconds) s | $($m -join ' | ')"
}
Add-Content build\assa_tudo.txt "acabou $(Get-Date -Format HH:mm:ss)"
