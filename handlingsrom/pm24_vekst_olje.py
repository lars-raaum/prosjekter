"""Vekst og oljepris i Perspektivmeldingen 2024 mot andre anslag.

Leser data/pm24_vekst_sammenligning.csv, data/oljepris_anslag.csv og data/pm24_referanse.csv.
Skriver figur-pm24-produktivitet.svg og data/pm24_vekst_olje_overslag.csv. Kjør: python3 pm24_vekst_olje.py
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
R = les('data/pm24_vekst_sammenligning.csv'); X = lambda v: 300 + v * 210; y = 132
FARGE = {'historie': GR, 'melding': OR, 'anslag': BL}
H = 132 + 42 * len(R) + 92
s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 {H}" width="900" height="{H}" font-family="Inter, Arial, sans-serif">', f'<rect width="900" height="{H}" fill="#fff"/>',
     t(30, 42, 'Meldingen tror på lavere vekst enn EU og OECD', INK, z=25, w=600), t(30, 72, 'Produktivitetsvekst i fastlandsøkonomien. Prosent per år.', z=17)]
for x, n, c in ((30, 'Faktisk', GR), (150, 'Perspektivmeldingen', OR), (360, 'Internasjonale anslag for Norge', BL)):
    s += [f'<rect x="{x}" y="92" width="16" height="16" rx="3" fill="{c}"/>', t(x + 24, 105, n)]
for r in R:
    a, b = float(r['produktivitet_lav']), float(r['produktivitet_hoy']); tx = k(a) if a == b else f'{k(a)}–{k(b)}'
    s += [t(288, y + 20, r['kilde'], INK, 'end', w=600 if r['kilde'].endswith('2024') and r['type'] == 'melding' else 400),
          f'<rect x="{X(0)}" y="{y}" width="{X(b)-X(0):.1f}" height="28" rx="3" fill="{FARGE[r["type"]]}"><title>{r["kilde"]}: {tx}</title></rect>', t(X(b) + 8, y + 20, tx, INK, w=600)]
    y += 42
s += [f'<line x1="{X(0)}" x2="{X(0)}" y1="126" y2="{y}" stroke="{SEK}"/>',
      t(30, y + 26, 'EU-kommisjonens anslag går til 2070 og 2080. OECD måler per sysselsatt, de andre per time. OECD: seks scenarier.', z=14),
      t(30, y + 48, 'Kilder: Perspektivmeldingen 2024, Nasjonalbudsjettet 2027, EU-kommisjonen (Ageing Report) og OECD (Economic Outlook 117).', z=14), '</svg>']
open('figur-pm24-produktivitet.svg', 'w').write('\n'.join(s))
