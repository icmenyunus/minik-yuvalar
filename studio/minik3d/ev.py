import json,os
import sys; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(D,'..','minik2d')); import m2d
j=json.load(open(D+'/timing.json')); T=m2d.Timeline([tuple(w) for w in j['words']],j['sentences'],j['duration'])
if __name__=='__main__': json.dump(dict(spans=[T.span(i) for i in range(T.n)],words=[[list(w) for w in s['words']] for s in T.sent],total=T.TOTAL,geri=T.rewinds),open(D+'/www/ev.json','w')); print([tuple(round(x,2) for x in T.span(i)) for i in range(T.n)])
