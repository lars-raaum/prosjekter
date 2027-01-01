"""Vekst og oljepris i Perspektivmeldingen 2024 mot andre anslag.

Leser data/vekst_per_innbygger_anslag.csv, data/bnp_per_innbygger_faktisk.csv (SSB 09189 og 05803, Eurostat nama_10_pc),
data/ageing_report_treff.csv, data/eu_2026_vekst_grunnlag.csv, data/oljepris_anslag.csv og data/pm24_referanse.csv.
Skriver figur-pm24-vekst.svg, data/pm24_vekst_olje_overslag.csv og data/ageing_report_treff_beregnet.csv. Kjør: python3 pm24_vekst_olje.py
Overslagene er grove og isolerte: alt annet enn det ene tallet holdes likt.
"""
import csv, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
les = lambda f: list(csv.DictReader(open(f)))
ut = []

# 1. Høyere produktivitet gjør fondsuttaket mindre målt mot økonomien
uttak = {int(r['ar']): float(r['uttak_pst']) for r in les('data/pm24_referanse.csv')}
for navn, p in (('EU-kommisjonen 2026', 1.1), ('OECD 2025, lav', 1.3), ('OECD 2025, høy', 1.4)):
    d = uttak[2060] * (((1 + 0.009) / (1 + p / 100)) ** 36 - 1)
    ut.append(('fondsuttak i 2060 ved produktivitet fra ' + navn, round(d, 1)))

# 2. Annen oljepris gir annen kontantstrøm, større eller mindre fond og annet uttak i 2060
BNP60 = (0.03 * 17900 / (uttak[2025] / 100)) * (1 + 0.0095) ** 35   # mrd. 2024-kroner. 0,7 pst. per innbygger og 0,25 pst. flere innbyggere
KR = 703 / 75                                                      # NB 2027, tabell 2.1: kroner per dollar
PROD = {2027: 238, 2035: 160, 2050: 90, 2060: 58}                  # mill. Sm3: NB 2027, Sokkeldirektoratet 2026 (Basis), PM 2024 (−75 pst. til 2060)
def lin(p, a):
    k = sorted(p)
    if a >= k[-1]: return p[k[-1]]
    for x, y in zip(k, k[1:]):
        if x <= a <= y: return p[x] + (p[y] - p[x]) * (a - x) / (y - x)
IEA = {r['kilde']: r for r in les('data/oljepris_anslag.csv')}
GRUNN = 70 * 1.027                                                 # 70 dollar i 2024-priser, om lag 72 i 2025-priser (amerikansk prisvekst 2,7 pst., avrundet)
for navn in ('IEA 2026 Current Policies (CPS)', 'IEA 2026 Stated Policies (STEPS)', 'IEA 2026 Net Zero (NZE)'):
    r = IEA[navn]; diff = {2027: 0, 2035: float(r['pris_2035']) - GRUNN, 2050: float(r['pris_2050']) - GRUNN}
    # 10 kroner høyere pris = 11,8 mrd. (NB 2027 s. 49, gassprisen følger med), skalert med produksjonen
    flyt = {a: lin(diff, a) * KR / 10 * 11.8 * lin(PROD, a) / PROD[2027] for a in range(2027, 2061)}
    hull = -sum(flyt.values()) * 0.03 / BNP60 * 100                # realavkastningen brukes, så innskuddene beholder verdien
    ut.append((navn + ': kontantstrøm i snitt per år, mrd.', round(sum(flyt.values()) / len(flyt))))
    ut.append((navn + ': endring i hullet i 2060', round(hull, 1)))
ut.append(('kontroll: −54 mrd. i året 2026–2060 gir endring i hullet', round(54 * 35 * 0.03 / BNP60 * 100, 1)))
with open('data/pm24_vekst_olje_overslag.csv', 'w') as f:
    w = csv.writer(f, lineterminator='\n'); w.writerow(['storrelse', 'verdi']); w.writerows(ut)
for r in ut: print(*r)

BL, OR, GR, INK, SEK, GRID = '#257de0', '#f47230', '#9a9a9a', '#191919', '#666666', '#e8e8e8'
t = lambda x, y, s, c=SEK, a='start', z=16, w=400: f'<text x="{x:.1f}" y="{y:.1f}" font-size="{z}" fill="{c}" text-anchor="{a}" font-weight="{w}">{s}</text>'
k = lambda v: f'{v:.1f}'.replace('.', ',')

# 3. Hvor godt har EU-kommisjonens tidligere anslag truffet? BNP per innbygger, snitt per år fra startåret til 2025
F = {int(r['ar']): r for r in les('data/bnp_per_innbygger_faktisk.csv')}
fast = lambda a: float(F[a]['fastland_mill_kr_faste']) / ((int(F[a]['folkemengde_1jan']) + int(F[a + 1]['folkemengde_1jan'])) / 2)
eu = lambda a: float(F[a]['eu27_euro_faste'])
vekst = lambda f, a, b: ((f(b) / f(a)) ** (1 / (b - a)) - 1) * 100
treff = []
for r in les('data/ageing_report_treff.csv'):
    bane = {int(x.split(':')[0]): float(x.split(':')[1]) for x in r['banepunkter'].split(';')}; a = int(r['startaar'])
    treff.append((r['rapport'], r['omrade'], f'{a}-2025', round(sum(lin(bane, y) for y in range(a + 1, 2026)) / (2025 - a), 1), round(vekst(eu if r['omrade'] == 'EU' else fast, a, 2025), 1)))
with open('data/ageing_report_treff_beregnet.csv', 'w') as f:
    w = csv.writer(f, lineterminator='\n'); w.writerow(['rapport', 'omrade', 'periode', 'anslag_snitt', 'faktisk_snitt']); w.writerows(treff)
for r in treff: print(*r)
for n, f in (('Fastlands-Norge', fast), ('EU', eu)): print(n, {(a, b): round(vekst(f, a, b), 2) for a, b in ((1997, 2007), (2007, 2019), (2007, 2025), (2015, 2025))})
for p in (0.7, 1.0, 1.1, 1.3): print('samlet vekst 2024–2060 ved', p, round(((1 + p / 100) ** 36 - 1) * 100))

import math
for o in ('Norge', 'EU'):  # EU-kommisjonens anslag: BNP-vekst minus vekst i folketallet, samme definisjon som i rapportens tabell I.3.6
    g = [(int(r['aar']), float(r['bnp_vekst']) - math.log(float(r['folketall_slutt']) / float(r['folketall_start'])) / int(r['aar']) * 100) for r in les('data/eu_2026_vekst_grunnlag.csv') if r['omrade'] == o]
    print('EU-kommisjonen 2026,', o, [round(x, 1) for _, x in g], 'snitt', round(sum(a * x for a, x in g) / 35, 1))

R = [('Faktisk: Norge 2007–2025', *(round(vekst(fast, 2007, 2025), 1),) * 2, GR), ('Faktisk: EU 2007–2025', *(round(vekst(eu, 2007, 2025), 1),) * 2, GR)]
NAVN = {'Norge': 'for Norge', 'EU': 'for EU', 'OECD-landene': 'for OECD-landene'}
for r in les('data/vekst_per_innbygger_anslag.csv'):
    R.append((r['kilde'] if 'Perspektiv' in r['kilde'] else 'OECD-landene uten produktivitetsløft' if 'uten' in r['kilde'] else r['kilde'] + ' ' + NAVN[r['omrade']], float(r['snitt_lav']), float(r['snitt_hoy']), OR if 'Perspektiv' in r['kilde'] else BL))
X = lambda v: 340 + v * 300; y = 132; H = 132 + 42 * len(R) + 92 + 22 * 1
s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 {H}" width="900" height="{H}" font-family="Inter, Arial, sans-serif">', f'<rect width="900" height="{H}" fill="#fff"/>',
     t(30, 42, 'Meldingens vekstanslag ligger lavt', INK, z=25, w=600), t(30, 72, 'BNP per innbygger, gjennomsnittlig vekst fram til 2060. Prosent per år. Norge uten olje.', z=17)]
for x, n, c in ((30, 'Faktisk', GR), (150, 'Perspektivmeldingen', OR), (360, 'Internasjonale anslag', BL)): s += [f'<rect x="{x}" y="92" width="16" height="16" rx="3" fill="{c}"/>', t(x + 24, 105, n)]
for n, a, b, c in R:
    tx = k(a) if a == b else f'{k(a)}–{k(b)}'
    s += [t(328, y + 20, n, INK, 'end', w=600 if n == 'Perspektivmeldingen 2024' else 400), f'<rect x="{X(0)}" y="{y}" width="{X(b)-X(0):.1f}" height="28" rx="3" fill="{c}"><title>{n}: {tx}</title></rect>', t(X(b) + 8, y + 20, tx, INK, w=600)]
    y += 42
s += [f'<line x1="{X(0)}" x2="{X(0)}" y1="126" y2="{y}" stroke="{SEK}"/>',
      t(30, y + 26, 'EU-kommisjonen: vår beregning av BNP minus folketall. OECD: spennet i seks scenarier.', z=14),
      t(30, y + 48, '«Uten produktivitetsløft»: produktiviteten vokser som i 2006–2019.', z=14),
      t(30, y + 70, 'Kilder: Finansdepartementet, EU-kommisjonen (Ageing Report 2027), OECD (2025), SSB og Eurostat.', z=14), '</svg>']
open('figur-pm24-vekst.svg', 'w').write('\n'.join(s))
