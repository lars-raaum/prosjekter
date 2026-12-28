# Teller vendinger i langtidsprogram og perspektivmeldinger med samme metode for alle.
# Bruk: python3 telling2.py MAPPE   (MAPPE har alto/<startår>.json fra hent_tekst.py og pm/<år>.pdf)
# Ord delt over to linjer settes sammen. Løpende topptekst er ikke fjernet.
import sys,re,json,csv,subprocess,os
M=sys.argv[1]
# side-område for hoveddokumentet der bindet også inneholder annet
OMR={'1974':(15,461)}
V={'regjeringen vil':r'regjeringen vil\b','regjeringen + foreslår':r'regjeringen (?:foreslår|vil foreslå)\b','regjeringen + går inn for':r'regjeringen (?:går|vil gå) inn for\b',
 'regjeringen + legger opp til/vekt på':r'regjeringen (?:har lagt|legger|vil legge)(?: stor| særlig| avgjørende)? (?:opp til|vekt på)','regjeringen + tar sikte på':r'regjeringen (?:tar|vil ta) sikte på',
 'regjeringen + mener/ønsker/anser':r'regjeringen (?:mener|ønsker|anser)\b','det/en tar sikte på':r'\b(?:det|en) (?:tas|tar|er tatt|har tatt|vil ta|vil bli tatt) (?:\w+ )?sikte på','regjeringen, alle treff':r'\bregjeringen'}
def norm(t):
    t=t.replace('\u00ad\n','').replace('\u00ad',''); t=re.sub(r'(\w)-\n\s*(?=[a-zæøå])',r'\1',t); return re.sub(r'\s+',' ',t).lower().replace('regjeringa ','regjeringen ')
R=[]
def rad(navn,sider,tekst,kilde):
    t=norm(tekst); ord_=len(re.findall(r'[a-zæøå]{2,}',t)); r={'dokument':navn,'pdf_eller_skannede_sider':sider,'ord':ord_,'kilde':kilde}
    for k,p in V.items(): r[k]=len(re.findall(p,t))
    r['regjeringen vil per 10 000 ord']=round(1e4*r['regjeringen vil']/ord_,1); r['regjeringen per 10 000 ord']=round(1e4*r['regjeringen, alle treff']/ord_,1); R.append(r)
for f in sorted(os.listdir(M+'/alto')):
    k=f[:-5]; d=json.load(open(f'{M}/alto/{f}'))['sider']; a,b=OMR.get(k,(0,9999)); s={i:t for i,t in d.items() if a<=int(i)<=b}
    rad('LTP '+k,len(s),'\n'.join(s.values()),'NB, sidetekst')
for f in sorted(os.listdir(M+'/pm')) if os.path.isdir(M+'/pm') else []:
    if f.endswith('.pdf'):
        t=subprocess.run(['pdftotext',f'{M}/pm/{f}','-'],capture_output=True,text=True).stdout; rad(f[:-4],t.count('\f'),t,'pdf')
w=csv.DictWriter(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'telling2.csv'),'w',newline=''),fieldnames=list(R[0])); w.writeheader(); w.writerows(R)
for r in R: print(' | '.join(str(v) for v in r.values()))
