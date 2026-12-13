import sys, json; sys.path.insert(0, sys.argv[1])
import dictko as d
from collections import Counter
import os
I=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','input')+'/'
d.load_all(I+'mhg_trans', I+'mh2_dict.tsv', sys.argv[2:], I+'mh2_trans')
print(len(d.MAP), Counter(d.SRC.values()))
J=I+'json/'
def names(o,acc):
  if isinstance(o,dict):
    for k,v in o.items():
      if (k in('japanese','j') or k.endswith('Japanese')) and isinstance(v,str): acc.append(v)
      else: names(v,acc)
  elif isinstance(o,list):
    for x in o: names(x,acc)
allmiss=[]
for f in ['weapons','armor','items','monsters','armor_skills','quests','maps','meals']:
  acc=[]; names(json.load(open(J+f+'.json')),acc); u=sorted(set(acc))
  hit=[x for x in u if d.get(x)]; src=Counter(d.SRC[d.key(x)] for x in hit)
  miss=[x for x in u if not d.get(x)]; allmiss+= [(f,x) for x in miss]
  print(f,len(u),len(hit),dict(src))
open(I+'miss_all.tsv','w').write('\n'.join(f+'\t'+x.replace('\n','\\n') for f,x in allmiss))
print('miss',len(allmiss))
