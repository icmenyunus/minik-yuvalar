import json,sys
sys.path.insert(0,'/home/claude/minik-yuvalar/studio/minik2d'); import m2d
j=json.load(open('/tmp/k3/timing.json')); T=m2d.Timeline([tuple(w) for w in j['words']],j['sentences'],j['duration'])
ev=dict(lamp=T.w(3,'lambası')-.35,uvb=T.w(4,'güneş')-.05 if False else T.w(4,'lambası')-.35,soil=T.s(5)+.15,food=T.w(6,'karahindiba')-.15,water=T.w(7,'sığ')-.05,flat=T.w(11,'yassı')-.05)
if __name__=='__main__': json.dump(dict(spans=[T.span(i) for i in range(T.n)],ev=ev),open('/tmp/k3/www/ev.json','w')); print(ev)
