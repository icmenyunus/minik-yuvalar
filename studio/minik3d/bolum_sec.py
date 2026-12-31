# Bölümü motora yerleştirir: python3 bolum_sec.py sac-beyazi
import sys,shutil,os
D=os.path.dirname(os.path.abspath(__file__)); B=os.path.join(D,'bolum',sys.argv[1])
for f in('ses.mp3','timing.json','overlay.json'): shutil.copy(os.path.join(B,f),D)
for f in os.listdir(B):   # sahne + bölüme özel hayvan modülü
    if f.endswith('.js'): shutil.copy(os.path.join(B,f),os.path.join(D,'www'))
