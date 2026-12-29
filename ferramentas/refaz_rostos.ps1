cd C:\Projetos\chumbo-claude
$g='heroi','celine','cido','quintela'
foreach($f in $g){ Copy-Item build\gente_antes\$f.glb assets\gente\ -Force; Copy-Item build\gente_antes\tex\*_$f.* assets\gente\tex\ -Force; Copy-Item build\gente_antes\tex\*_${f}_*.* assets\gente\tex\ -Force }
build\blender\Scripts\python.exe ferramentas/limpa_rosto.py assets/gente heroi quintela cido celine
build\blender\Scripts\python.exe ferramentas/penteado.py assets/gente heroi celine cido quintela | select-string tri
python ferramentas/teste/rodar.py importa | select -Last 1
Remove-Item build\teste\rosto_*.png -EA SilentlyContinue
python ferramentas/teste/rodar.py rostos "heroi,celine,cido,quintela" 1 | select -Last 1
junta ferramentas/teste/juntar.py build/teste/v.jpg 1 1500 (Get-ChildItem build\teste\rosto_*.png | Select-Object -Expand FullName)
