"""Perspektivmeldingen 2024 og Nasjonalbudsjettet 2027 med 3,5 i stedet for 3 prosent forventet realavkastning.

Når fondet både tjener og bruker 0,5 prosentpoeng mer, blir realverdien av fondet den samme som i referansebanen.
Uttaket blir derfor referansebanens uttak ganger 3,5/3. Bufferen på 0,3 prosent holdes uendret.
Økningen fases inn likt hvert år. Leser data/pm24_referanse.csv (avlest fra figur 7.5 og 7.15), skriver
data/pm24_avkastning35.csv og figur-pm24-avkastning35.svg. Kjør: python3 pm24_avkastning35.py
"""
import csv, math, os
H = os.path.dirname(os.path.abspath(__file__)); D = lambda f: os.path.join(H, 'data', f)
EKSTRA = .5 / 3
def fase(ar, start, n): return min(max((ar - start + 1) / n, 0), 1)

ref = {int(r['ar']): (float(r['uttak_pst']), float(r['hull_pst'])) for r in csv.DictReader(open(D('pm24_referanse.csv')))}
rader = []
for ar, (u, h) in ref.items():
    e = u * EKSTRA * fase(ar, 2025, 9)
    rader.append([ar, u, round(u + e, 2), h, round(h - e, 2)])
with open(D('pm24_avkastning35.csv'), 'w', newline='') as f:
    w = csv.writer(f, lineterminator='\n'); w.writerow(['ar','uttak_3','uttak_35','hull_3','hull_35']); w.writerows(rader)
R = {r[0]: r for r in rader}
for ar in (2025, 2030, 2033, 2040, 2050, 2060): print(R[ar])
snu = lambda k: next(a for a in sorted(R) if a > 2030 and R[a][k] > 0)
print('hullet åpner seg:', snu(3), 'mot', snu(4))

# Rommet i PM 2024, tabell 7.1, mrd. 2024-kroner i året. Uttak i 2024 rundt 415 mrd., vekst 31 (2025-2029) og 20 (2025-2033).
for base in (405, 415, 425):
    x29 = (base + 5*31) * EKSTRA * 5/9; x33 = (base + 9*20) * EKSTRA
    print(f'uttak 2024 {base}: ekstra per år 2025-29 {x29/5:.1f}, 2030-33 {(x33-x29)/4:.1f}, 2025-33 {x33/9:.1f}; samlet i 2033 {x33:.0f}')

# Oppdatert med NB 2027: uttak 608,4 mrd. (2,7 prosent), vekst 7 mrd. i året, rom -8 mrd. i året 2028-2030.
f30 = (608.4 + 3*7) / .027; x30 = f30 * .005
print(f'fond 2030 {f30:.0f}, ekstra uttak ved full bruk {x30:.0f}')
for n in (3, 5, 8): print(f'innfaset over {n} år: +{x30/n:.0f} i året, rom {-8 + x30/n:.0f}, samlet i 2030 {3*(-8 + x30/n):.0f}')
# Hullet i 2060 i NB 2027 er 5,8. Fondets andel i 2060 antas som i PM 2024.
print(f'NB 2027: 5,8 -> {5.8 - ref[2060][0]*EKSTRA:.1f}')

# Hvis vi bruker 3,5 og fondet bare gir 3 (innfaset over åtte år fra 2028)
F = 1.
for ar in range(2028, 2061): F *= 1 - .005 * fase(ar, 2028, 8)
print(f'fondet i 2060 blir {100*(1-F):.0f} prosent mindre, uttaket {3.5*F:.2f} prosent av referansefondet')
F = 1.
for ar in range(2028, 2061): F *= 1.005
print(f'motsatt (bruker 3, tjener 3,5): fondet {100*(F-1):.0f} prosent større i 2060')
print(f'varig fondsfall som spiser hele gevinsten: {100*(1-3/3.5):.0f} prosent')

# Figur i samme stil som figurer.py
BL, GR, INK, SEK, GRID = '#257de0', '#9a9a9a', '#191919', '#666666', '#e8e8e8'
t = lambda x, y, s, c=SEK, a='start', z=16, w=400: f'<text x="{x:.1f}" y="{y:.1f}" font-size="{z}" fill="{c}" text-anchor="{a}" font-weight="{w}">{s}</text>'
k = lambda v: f'{v:.1f}'.replace('.', ',').replace('-', '−')
s = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 500" width="900" height="500" font-family="Inter, Arial, sans-serif">', '<rect width="900" height="500" fill="#fff"/>',
     t(30, 42, 'Med 3,5 prosent blir hullet en tredel mindre', INK, z=25, w=600), t(30, 72, 'Prosent av fastlandsøkonomien, 2025–2060.', z=17),
     f'<circle cx="37" cy="100" r="7" fill="{GR}"/>', t(51, 106, 'Perspektivmeldingen 2024 (3 prosent)'), f'<circle cx="372" cy="100" r="7" fill="{BL}"/>', t(386, 106, '3,5 prosent (vår beregning)')]
A = sorted(R)
for x0, i, navn, lo, hi, trinn in ((60, 1, 'Bruk av fondet', 0, 18, 6), (500, 3, 'Hullet i budsjettet', -4, 8, 4)):
    X = lambda a: x0 + (a - 2025) / 35 * 310; Y = lambda v: 420 - (v - lo) / (hi - lo) * 240
    s.append(t(x0 - 30, 150, navn, INK, z=18, w=600))
    for v in range(lo, hi + 1, trinn): s += [f'<line x1="{x0}" x2="{x0+310}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="{SEK if v == 0 else GRID}"/>', t(x0 - 9, Y(v) + 5, str(v).replace('-', '−'), a='end')]
    for a in (2030, 2040, 2050, 2060): s.append(t(X(a), 446, a, a='middle'))
    for j, c in ((i, GR), (i + 1, BL)):
        s.append(f'<polyline fill="none" stroke="{c}" stroke-width="3.5" stroke-linejoin="round" points="' + ' '.join(f'{X(a):.1f},{Y(R[a][j]):.1f}' for a in A) + '"/>')
        s.append(t(X(2060) + 9, Y(R[2060][j]) + 5, k(6.2 if j == 3 else R[2060][j]), INK, z=18, w=600))
s += [t(30, 484, 'Økningen fases inn 2025–2033. Kilde: Perspektivmeldingen 2024, figur 7.5 og 7.15, avlest av oss.', z=14), '</svg>']
open(os.path.join(H, 'figur-pm24-avkastning35.svg'), 'w').write('\n'.join(s))
