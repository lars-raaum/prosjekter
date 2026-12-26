"""Anslått mot faktisk vekst i handlingsrommet, per årgang av nasjonalbudsjettet.

Kjør: python3 beregn.py   (bare standardbiblioteket)
Leser data/*.csv, skriver data/resultat.csv og data/fondsverdi_treff.csv.

Årgang v sammenlignes med gjennomsnittlig årlig realvekst fra v til v+3, i v-kroner
(statsbudsjettets utgiftsdeflator). Vinduene stopper i 2019 for å holde pandemien utenfor.
Handlingsrom = skattevekst før skattelette + økt fondsbruk - vekst i folketrygden.
"""
import csv, os, statistics as st
os.chdir(os.path.dirname(os.path.abspath(__file__)))

def les(n):
    with open(f'data/{n}.csv') as f:
        return [{k: (float(v) if v.replace('.', '', 1).replace('-', '', 1).isdigit() else (v or None)) for k, v in r.items()} for r in csv.DictReader(f)]

utf = {int(r['ar']): r for r in les('utfall')}
kol = lambda k: {y: r[k] for y, r in utf.items() if r[k] is not None}
D, UND, SKATT, FT = map(kol, ('budsjettdeflator_2026', 'strukturelt_underskudd', 'strukturelle_skatter', 'folketrygd_ssb'))
G14, G16, LETTE, FOND = map(kol, ('folketrygd_gulbok2014_2014kr', 'folketrygd_gulbok2016_2016kr', 'netto_skattelette_forslag', 'fondsverdi_inngang'))

def vekst(s, a, b, basis):
    return (s[b] * D[basis] / D[b] - s[a] * D[basis] / D[a]) / (b - a)

def folketrygd(a, b):
    """Gul boks egen realvekst. Etter 2016 finnes bare snittvekst: 1,8 % per år 2013-2019 (Gul bok 2020 tab. 4.2)."""
    if a in G14 and b in G14 and b <= 2013: return (G14[b] - G14[a]) / (b - a) * D[a] / D[2014]
    if a in G16 and b in G16: return (G16[b] - G16[a]) / (b - a) * D[a] / D[2016]
    if a >= 2014: return FT[a] * .018

rad = []
for r in les('anslag'):
    v = int(r['argang'])
    a = 2001 if v == 2002 else v              # NB2002 gjelder 2001-2005, regnet i 2001-kroner
    b = 2005 if v == 2002 else min(v + 3, 2019)
    if b - a < 2: continue                    # ett år er for kort til å si noe
    f = lambda x: None if x is None else round(x, 1)
    s_a = None if r['skatt_mrd'] is None else r['skatt_mrd'] - r['merprisvekst_trukket_fra']
    s_u = vekst(SKATT, a, b, a) + sum(LETTE.get(y, 0) for y in range(a + 1, b + 1)) / (b - a) if v != 2002 else None
    u_a, u_u = r['fond_mrd'], vekst(UND, a, b, a)
    t_a, t_u = r['folketrygd_mrd'], folketrygd(a, b)
    alt = None not in (s_a, u_a, t_a, s_u, t_u)
    A = s_a + u_a - t_a if alt else None
    U = s_u + u_u - t_u if alt else None
    U2 = s_u + u_u - vekst(FT, a, b, a) if alt else None
    rad.append({'argang': v, 'vindu': f'{a}-{b}', 'skatt_anslag': f(s_a), 'skatt_utfall': f(s_u), 'fond_anslag': f(u_a), 'fond_utfall': f(u_u),
                'folketrygd_anslag': f(t_a), 'folketrygd_utfall': f(t_u), 'handlingsrom_anslag': f(A), 'handlingsrom_utfall': f(U),
                'handlingsrom_utfall_ssb_folketrygd': f(U2), 'avvik': f(U - A) if alt else None})

def skriv(n, rader):
    with open(f'data/{n}.csv', 'w', newline='') as fil:
        w = csv.DictWriter(fil, rader[0]); w.writeheader(); w.writerows(rader)
skriv('resultat', rad)

fo = {}
for r in les('fondsverdi_anslag'): fo.setdefault(int(r['argang']), {})[int(r['ar'])] = r['anslag_mrd_lopende']
treff = [{'argang': y, **{f'avvik_pst_{h}_ar': round(100 * (p[y + h] / FOND[y + h] - 1)) if y + h in p and y + h in FOND else None for h in (1, 3, 5)}} for y, p in sorted(fo.items())]
skriv('fondsverdi_treff', treff)

if __name__ == '__main__':
    k = [k for k in rad[0]]
    print(' | '.join(k))
    for r in rad: print(' | '.join('-' if r[x] is None else str(r[x]) for x in k))
    for h in (1, 3, 5):
        e = [t[f'avvik_pst_{h}_ar'] for t in treff if t[f'avvik_pst_{h}_ar'] is not None]
        print(f'Fondsverdi {h} år fram: {len(e)} årganger, {sum(x < 0 for x in e)} for lave, median {st.median(e):.0f} %')
