import csv,json,collections,sys
r=list(csv.DictReader(open('studio/beepmelody/episodes/paris_metro_day_station_hour.csv')))
byh=collections.defaultdict(list)
for x in r:
    if x['hour']!='ND': byh[x['hour']].append((float(x['entries']),x['station']))
for h in byh: byh[h].sort(reverse=True)
H=lambda a:f"{a%24}H-{(a+1)%24}H"
plan=[[(5,3),(6,3)],[(7,18)],[(8,32)],[(9,4),(10,4),(11,3),(12,3),(13,3),(14,3),(15,4)],[(16,12)],[(17,18),(18,18)],[(19,2),(20,2),(21,2),(22,2),(23,2),(0,1)]]
ev=json.load(open(sys.argv[2] if len(sys.argv)>2 else 'base_ev.json'));secs=ev['secs']
lead=[e for e in ev['events'] if e['k'] in('lead','bell','mallet')]
lead.sort(key=lambda e:e['t'])
mode=sys.argv[1]
vals=[];labels=[];sections=[];pos=0
for s,grp in enumerate(plan):
    i0=len(vals)
    for h,n in grp:
        top=byh[H(h)][:n]
        notes=lead[pos:pos+n];pos+=n
        if mode=='asc': order=sorted(top)
        else:
            # rank of original pitch -> rank of value (ties by time)
            rk=sorted(range(n),key=lambda j:(notes[j]['m'],j))
            srt=sorted(top);order=[None]*n
            for k,j in enumerate(rk): order[j]=srt[k]
        for v,st in order: vals.append(v);labels.append(f"{st} {H(h)}")
    sections.append([i0,len(vals)])
assert pos==139==len(vals),(pos,len(vals))
json.dump({'values':vals,'labels':labels,'sections':sections},open(f'data_{mode}.json','w'),ensure_ascii=False)
print(mode,sections,min(vals),max(vals),labels[vals.index(max(vals))])
