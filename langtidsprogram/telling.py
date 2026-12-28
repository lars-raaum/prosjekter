# Teller "regjeringen vil" i langtidsprogrammene via Nasjonalbibliotekets åpne DH-lab (api.nb.no/dhlab).
# Finner færre treff enn telling i pdf: 424 mot 524 for 2001. Sammenlign derfor bare tall fra samme kilde.
import json,urllib.request,concurrent.futures as cf
ids=['30a900e8ac768ac701ac403f64b47eb3','a7002d2cf23467e89189e6b2b34b05f6','a0c2308e14f873931395993115490c34','8445b42e28db2280a8d7961c9e4cf20c','b664d3d88058e219c4470b2d0aa87be6','db7057d1ab56b55d0e6ebc8dc5e202dd','119831201fcc823443ee340ea285ecd6','66db0f5ee749418d88e1eefa17fb73cf','4d2559d68edffcae8e6b5395c85b0b92','bafea5b4469f9e8b62e81bed342cebec','8dd9127425d1850ca015fac55c1b2c04']
def p(ep,d): return json.load(urllib.request.urlopen(urllib.request.Request('https://api.nb.no/dhlab/'+ep,data=json.dumps(d).encode(),headers={'Content-Type':'application/json'}),timeout=50))
def f(i):
    try:
        m=json.load(urllib.request.urlopen('https://api.nb.no/catalog/v1/items/'+i,timeout=20))['metadata']; u=m['identifiers']['urn']
        u=u if u.startswith('URN') else 'URN:NBN:'+u
        n={q:len(p('conc',{'urns':[u],'query':f'"{q}"','window':8,'limit':5000}).get('docid',{})) for q in ('regjeringen vil','regjeringen går inn for')}
        fr=p('frequencies',{'urns':[u],'words':['og'],'cutoff':0}); tot=fr[0][3] if fr else None
        return m['title'][:70],m['originInfo'].get('issued'),m.get('physicalDescription',{}).get('extent'),tot,n,round(1e4*n['regjeringen vil']/tot,1) if tot else None,u
    except Exception as e: return i,str(e)[:150]
with cf.ThreadPoolExecutor(6) as ex:
    for r in ex.map(f,ids): print(*r,sep=' | ')
