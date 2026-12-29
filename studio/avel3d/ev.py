import json,os,sys
D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(D,'..','minik2d')); import m2d
j=json.load(open(D+'/timing.json')); T=m2d.Timeline([(w[0],w[1],w[2].strip('"“”')) for w in j['words']],j['sentences'],j['duration'])
def lips():
    import subprocess,numpy as np
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',D+'/ses.mp3','-ac','1','-ar','12000','-f','s16le','-'],capture_output=True).stdout,np.int16)/32768.
    e=np.array([np.sqrt(np.mean(x[max(0,int(k*400)-240):int(k*400)+240]**2)) for k in range(int(T.TOTAL*30)+1) if len(x[max(0,int(k*400)-240):int(k*400)+240])]); return [round(float(v),2) for v in np.clip(e/np.percentile(e,92),0,1)]
if __name__=='__main__': json.dump(dict(spans=[T.span(i) for i in range(T.n)],lips=lips()),open(D+'/www/ev.json','w')); print([T.span(i) for i in range(T.n)])
