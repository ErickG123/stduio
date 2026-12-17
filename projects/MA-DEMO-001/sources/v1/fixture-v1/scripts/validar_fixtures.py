#!/usr/bin/env python3
"""Verificação estrutural rápida de fixtures para Mangá Atlas Studio."""
import subprocess, json, pathlib, sys
ROOT=pathlib.Path(__file__).resolve().parents[1]
checks={
 '01_fonte_horizontal_16x9.mp4':(1920,1080,40),
 '02_corte_derivado_9x16_legendas.mp4':(1080,1920,15),
 '03_vertical_original_9x16_fonte.mp4':(1080,1920,8),
 '04_vertical_original_9x16_legendado.mp4':(1080,1920,8),
 '05_intro_referencia_16x9.mp4':(1920,1080,2),
 '06_tela_final_referencia_16x9.mp4':(1920,1080,6),
}
failed=0
for name,(w,h,dmin) in checks.items():
 path=ROOT/'videos'/name
 if not path.exists(): print('FALHOU: ausente',name);failed+=1;continue
 r=subprocess.run(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height','-show_entries','format=duration','-of','json',str(path)],capture_output=True,text=True)
 if r.returncode: print('FALHOU: ffprobe',name);failed+=1;continue
 info=json.loads(r.stdout);video=next((x for x in info['streams'] if 'width' in x),{})
 dur=float(info['format']['duration'])
 good=(video.get('width'),video.get('height'))==(w,h) and dur>=dmin
 print('OK' if good else 'FALHOU',name,video.get('width'),video.get('height'),f'{dur:.2f}s')
 failed+=not good
print('Falhas:',failed)
sys.exit(bool(failed))
