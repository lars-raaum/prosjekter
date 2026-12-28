import sys,os,re,json,urllib.request,concurrent.futures as cf,xml.etree.ElementTree as ET,time
OUT=(sys.argv[2] if len(sys.argv)>2 else 'corpus')+'/alto/'; os.makedirs(OUT,exist_ok=True)  # bruk: python3 hent_tekst.py STARTÅR MAPPE
def get(u,n=4):
    for k in range(n):
        try: return urllib.request.urlopen(u,timeout=30).read()
        except Exception as e:
            if k==n-1: raise
            time.sleep(1+k)
def side(xml):
    r=ET.fromstring(xml); L=[]
    for tl in r.iter():
        if tl.tag.split('}')[-1]!='TextLine': continue
        w=[]
        for s in tl:
            if s.tag.split('}')[-1]!='String': continue
            t=s.get('SUBS_TYPE')
            if t=='HypPart2': continue
            w.append(s.get('SUBS_CONTENT') if t=='HypPart1' and s.get('SUBS_CONTENT') else s.get('CONTENT') or '')
        L.append(' '.join(w))
    return '\n'.join(L)
def dok(navn,urn,a=None,b=None):
    f=OUT+navn+'.json'
    if os.path.exists(f): return navn,'finnes'
    l=json.loads(get(f'https://api.nb.no/catalog/v1/metadata/{urn}/altos'))['_links']['alto']
    ids=[x['href'].split('_')[-1] for x in l]; ids=[i for i in ids if i.isdigit() and (a is None or a<=int(i)<=b)]
    with cf.ThreadPoolExecutor(8) as ex: P=list(ex.map(lambda i:side(get(f'https://api.nb.no/catalog/v1/metadata/{urn}/altos/{urn}_{i}')),ids))
    json.dump({'urn':urn,'sider':dict(zip(ids,P))},open(f,'w')); return navn,len(ids)
D={'1954':('digistorting_1953_part2_vol-c',255,866),'1958':('digistorting_1957_part2_vol-c',649,750),'1962':('digibok_2013091706114',),'1966':('digibok_2012071308096',),'1970':('digibok_2016042848020',),'1974':('digistorting_1972-73_part3_vol-d',7,475),'1978':('digibok_2016110448047',),'1982':('digibok_2015032508106',),'1986':('digibok_2013080806055',),'1990':('digibok_2017112148071',),'1994':('digibok_2013040308029',),'1998':('digibok_2009113000030',),'1998F':('digibok_2011020408091',),'2002':('digibok_2015041008137',)}
k=sys.argv[1]; v=D[k]; t=time.time()
try: print(*dok(k,'URN:NBN:no-nb_'+v[0],*v[1:]),round(time.time()-t),'s')
except Exception as e: print(k,'FEIL',e)
