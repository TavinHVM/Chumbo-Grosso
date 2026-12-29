# Tudo que vem depois de assar: cerca da camera, marcas de parede, importacao e conferencia. Uso: powershell -File ferramentas/depois_de_assar.ps1
Set-Location $PSScriptRoot\..; $env:PYTHONUTF8 = '1'; $py = 'build\blender\Scripts\python.exe'
& $py ferramentas/cerca_da_camera.py
& $py ferramentas/espalha_marcas.py ferramentas/pontos | Select-String 'fora'
python ferramentas/teste/rodar.py importa
python ferramentas/teste/rodar.py fases
