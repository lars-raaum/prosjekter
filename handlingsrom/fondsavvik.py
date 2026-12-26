"""Deler avviket mellom anslått og faktisk fondsverdi i startverdi, oljepenger inn, uttak, avkastning og kronekurs.

Leser data/fondsverdi_anslag.csv, utfall.csv, fondsstrommer.csv og nbim_fondet.csv. Skriver data/fondsavvik.csv.

Anslaget har ikke egne tall for alle ledd. Slik er de skilt:
- Budsjettåret: innbetaling og uttak står i dokumentet. Resten av anslått vekst er ventet avkastning, og gir årgangens avkastningsprosent.
- Årene etter: samme avkastningsprosent, og uttak lik 4 prosent av anslått fond (3 prosent fra NB 2018), som er departementets
  beregningstekniske forutsetning. Ventet innbetaling er det som da gjenstår. Innskudd og uttak kommer jevnt gjennom året.
- Kronekursen er ventet uendret, så hele kronevirkningen er avvik.
"""
import csv, os, statistics as st
os.chdir(os.path.dirname(os.path.abspath(__file__)))
les = lambda n: list(csv.DictReader(open(f'data/{n}.csv')))
V = {int(r['ar']): float(r['fondsverdi_inngang']) for r in les('utfall') if r['fondsverdi_inngang']}
A = {}
for r in les('fondsverdi_anslag'): A.setdefault(int(r['argang']), {})[int(r['ar'])] = float(r['anslag_mrd_lopende'])
REG = {int(r['ar']): (float(r['kontantstrom_mrd']), float(r['overforing_mrd'])) for r in les('fondsstrommer') if r['type'] == 'regnskap'}
BUD = {int(r['ar']): (float(r['kontantstrom_mrd']), float(r['overforing_mrd'])) for r in les('fondsstrommer') if r['type'] == 'budsjett'}
N = {int(r['ar']): r for r in les('nbim_fondet')}
end = lambda k, y: float(N[y][k]) - float(N[y - 1][k])
LEDD = ('start', 'olje_inn', 'uttak', 'avkastning', 'krone', 'annet')

def ventet(v, slutt):
    """Ventet innbetaling, uttak og avkastning, summert over årene v..slutt-1, og årgangens avkastningsprosent."""
    a = A[v]; k, u = BUD[v]; n = k - u
    r = (a[v + 1] - a[v] - n) / (a[v] + n / 2)
    inn, ut, avk = k, u, a[v + 1] - a[v] - n
    for t in range(v + 1, slutt):
        n = (a[t + 1] - a[t] * (1 + r)) / (1 + r / 2); w = (0.03 if v >= 2018 else 0.04) * a[t]
        inn += n + w; ut += w; avk += a[t + 1] - a[t] - n
    return inn, ut, avk, r

def del_opp(v, h):
    s = v + h
    if s not in A[v] or s not in V: return None
    inn, ut, avk, r = ventet(v, s); ar = range(v, s)
    d = {'start': V[v] - A[v][v], 'olje_inn': sum(REG[t][0] for t in ar) - inn, 'uttak': -(sum(REG[t][1] for t in ar) - ut),
         'avkastning': sum(end('avkastning_akk', t) for t in ar) - avk, 'krone': sum(end('krone_akk', t) for t in ar)}
    d['annet'] = V[s] - A[v][s] - sum(d.values())
    return {'argang': v, 'ar_fram': h, 'slutt': s, 'anslag': A[v][s], 'faktisk': V[s], 'avvik': V[s] - A[v][s], **d, 'ventet_avkastning_pst': 100 * r,
            'faktisk_avkastning_pst': 100 * (st.geometric_mean([1 + float(N[t]['avkastning_pst_valutakurv']) / 100 for t in ar]) - 1)}

ut = [d for h in (3, 5, 9) for v in sorted(A) if (d := del_opp(v, h))]
with open('data/fondsavvik.csv', 'w') as f:
    w = csv.DictWriter(f, ut[0], lineterminator='\n'); w.writeheader()
    w.writerows({k: round(x, 1) if isinstance(x, float) else x for k, x in d.items()} for d in ut)
if __name__ == '__main__':
    print('argang ar_fram | avvik i pst av anslag |', ' '.join(LEDD), '| ventet og faktisk avkastning')
    for d in ut: print(d['argang'], d['ar_fram'], '|', round(100 * d['avvik'] / d['anslag']), '|', *(round(100 * d[k] / d['anslag'], 1) for k in LEDD), '|', round(d['ventet_avkastning_pst'], 1), round(d['faktisk_avkastning_pst'], 1))
    for h in (3, 5, 9):
        for navn, m in (('alle', range(2000, 2030)), ('2004-2009', range(2004, 2010)), ('2010-2015', range(2010, 2016)), ('2016-2021', range(2016, 2022))):
            q = [d for d in ut if d['ar_fram'] == h and d['argang'] in m]
            if q: print(h, navn, len(q), 'snitt pst av anslag', {k: round(st.mean(100 * d[k] / d['anslag'] for d in q), 1) for k in ('avvik',) + LEDD}, 'størst ledd (krone)', sum(max(LEDD, key=lambda k: abs(d[k])) == 'krone' for d in q), 'medianer', {k: round(st.median(100 * d[k] / d['anslag'] for d in q), 1) for k in LEDD})
