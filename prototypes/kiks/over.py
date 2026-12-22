"""Kontrola hotových reelov: python3 over.py subor.mp4 ... ; dĺžka, hlasitosť, špička, ticho a kedy dohrá zvuk."""
import subprocess,sys,re
from concurrent.futures import ThreadPoolExecutor
def one(f):
    d=subprocess.run(['ffprobe','-v','error','-show_entries','format=duration:stream=width,height,nb_frames,codec_name','-of','csv=p=0',f],capture_output=True,text=True).stdout.split()
    e=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-vn','-af','silencedetect=n=-45dB:d=0.25,ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
    g=lambda p:(re.findall(p,e) or ['?'])[-1]
    return f"{f:24} {' '.join(d):60} {g(r'I:\s+(-?[\d.]+) LUFS')} LUFS, spicka {g(r'Peak:\s+(-?[\d.]+) dBFS')}, ticho od {re.findall(r'silence_start: ([\d.]+)',e)}"
with ThreadPoolExecutor(2) as p: print('\n'.join(p.map(one,sys.argv[1:])))
