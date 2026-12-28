"""Faktisk realavkastning på Oljefondet mot handlingsregelens forventning (4 prosent til 2017, 3 prosent fra 2018).

Leser data/realavkastning.csv: Norges Banks netto realavkastning per år, i fondets valutakurv, og uttaket fra data/utfall.csv.
Skriver figur-realavkastning.svg (år for år) og figur-realavkastning-samlet.svg (100 kroner fra 2001).
Kjør: python3 realavkastning.py
"""
import csv, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
R = {int(r['ar']): float(r['realavkastning_netto_pst']) for r in csv.DictReader(open('data/realavkastning.csv')) if r['regel_pst']}
# Uttak: strukturelt oljekorrigert underskudd i prosent av fondet ved inngangen til året (NB 2027, s. 179)
U = {int(r['ar']): 100 * float(r['strukturelt_underskudd']) / float(r['fondsverdi_inngang']) for r in csv.DictReader(open('data/utfall.csv'))}
REG = lambda a: 4 if a < 2018 else 3
A = sorted(R)
def snitt(a, b):
    p = 1
    for y in range(a, b + 1): p *= 1 + R[y] / 100
    return 100 * (p ** (1 / (b - a + 1)) - 1)
if __name__ == '__main__':
    for a, b in ((2002, 2025), (2002, 2016), (2002, 2017), (2018, 2025)): print(a, b, f'{snitt(a, b):.2f}', 'uttak', f'{sum(U[y] for y in range(a, b + 1)) / (b - a + 1):.2f}')
    print('år over regelen', sum(R[a] > REG(a) for a in A), 'av', len(A), '| tapsår', [a for a in A if R[a] < 0])

BL, GR, INK, SEK, GRID = '#257de0', '#9a9a9a', '#191919', '#666666', '#e8e8e8'
t = lambda x, y, s, c=SEK, a='start', z=16, w=400: f'<text x="{x:.1f}" y="{y:.1f}" font-size="{z}" fill="{c}" text-anchor="{a}" font-weight="{w}">{s}</text>'
n = lambda v: f'{v:.0f}'.replace('-', '−')
def topp(H, tittel, under): return [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 {H}" width="900" height="{H}" font-family="Inter, Arial, sans-serif">', f'<rect width="900" height="{H}" fill="#fff"/>', t(30, 42, tittel, INK, z=25, w=600), t(30, 72, under, z=17)]

# 1: år for år, med faktisk uttak i eget felt under (samme tidsakse, egen skala)
X = lambda a: 80 + (a - 2002) * 32; Y = lambda v: 355 - v * 8; Z = lambda v: 820 - v * 32
OR = '#f47230'
s = topp(890, 'Fondet har gitt mer enn ventet, og vi har brukt mindre', 'Prosent av fondet per år.')
s += [f'<line x1="30" x2="58" y1="100" y2="100" stroke="{INK}" stroke-width="3"/>', t(68, 106, 'Handlingsregelen: 4 prosent til 2017, så 3'),
      t(30, 146, 'Realavkastning', INK, z=18, w=600), t(30, 612, 'Faktisk uttak', INK, z=18, w=600)]
for v in range(-20, 21, 10): s += [f'<line x1="70" x2="850" y1="{Y(v)}" y2="{Y(v)}" stroke="{SEK if v == 0 else GRID}"/>', t(60, Y(v) + 5, n(v), a='end')]
for v in range(0, 5, 2): s += [f'<line x1="70" x2="850" y1="{Z(v)}" y2="{Z(v)}" stroke="{SEK if v == 0 else GRID}"/>', t(60, Z(v) + 5, n(v), a='end')]
for a in A:
    s.append(f'<rect x="{X(a)}" y="{Y(max(R[a], 0)):.1f}" width="24" height="{abs(R[a]) * 8:.1f}" rx="2" fill="{BL}"><title>{a}: {R[a]:.1f} prosent</title></rect>')
    s.append(f'<rect x="{X(a)}" y="{Z(U[a]):.1f}" width="24" height="{U[a] * 32:.1f}" rx="2" fill="{OR}"><title>{a}: {U[a]:.1f} prosent</title></rect>')
    if a in (2008, 2009, 2019, 2022): s.append(t(X(a) + 12, Y(R[a]) + (20 if R[a] < 0 else -8), n(R[a]), INK, 'middle', 16, 600))
    if a in (2003, 2020, 2025): s.append(t(X(a) + 12, Z(U[a]) + (22 if a == 2025 else -8), f'{U[a]:.1f}'.replace('.', ','), INK, 'middle', 16, 600))
    if a % 5 == 0 or a == 2002: s.append(t(X(a) + 12, 846, a, a='middle'))
for Q in (Y, Z):
    P = f'{X(2002)-4},{Q(4)} {X(2018)-4},{Q(4)} {X(2018)-4},{Q(3)} 844,{Q(3)}'
    s += [f'<polyline fill="none" stroke="#fff" stroke-width="6" points="{P}"/>', f'<polyline fill="none" stroke="{INK}" stroke-width="3" points="{P}"/>']
s += [t(30, 878, 'Kilde: Norges Bank Investment Management, årsrapportene 2006–2025, og Finansdepartementet, Nasjonalbudsjettet 2027.', z=14), '</svg>']
open('figur-realavkastning.svg', 'w').write('\n'.join(s))

# 2: samlet
F, G = [(2001, 100.)], [(2001, 100.)]
for a in A: F.append((a, F[-1][1] * (1 + R[a] / 100))); G.append((a, G[-1][1] * (1 + REG(a) / 100)))
if __name__ == '__main__':
    print('samlet', round(F[-1][1]), 'mot', round(G[-1][1]), f'{100*(F[-1][1]/G[-1][1]-1):.0f} prosent over')
    print('under regelen ved utgangen av', [a for (a, f), (_, g) in zip(F, G) if f < g])
X = lambda a: 80 + (a - 2001) / 24 * 690; Y = lambda v: 470 - (v - 50) * 1.3
s = topp(550, 'Gevinsten kom etter at forventningen ble satt ned', '100 kroner ved utgangen av 2001, i fast kjøpekraft. Uten innskudd og uttak.')
for v in range(50, 301, 50): s += [f'<line x1="80" x2="770" y1="{Y(v)}" y2="{Y(v)}" stroke="{GRID}"/>', t(70, Y(v) + 5, v, a='end')]
for a in (2001, 2005, 2010, 2015, 2020, 2025): s.append(t(X(a), 497, a, a='middle'))
s.append(f'<line x1="{X(2017)}" x2="{X(2017)}" y1="{Y(300)}" y2="{Y(50)}" stroke="{GR}" stroke-dasharray="4 4"/>'); s.append(t(X(2017) - 8, Y(300) + 18, 'Ned fra 4 til 3 prosent', a='end', z=15))
for P, c, navn in ((G, GR, 'Forventet'), (F, BL, 'Faktisk')):
    s.append(f'<polyline fill="none" stroke="{c}" stroke-width="3.5" stroke-linejoin="round" points="' + ' '.join(f'{X(a):.1f},{Y(v):.1f}' for a, v in P) + '"/>')
    s += [t(X(2025) + 10, Y(P[-1][1]) + 1, navn, INK, z=17, w=600), t(X(2025) + 10, Y(P[-1][1]) + 21, n(P[-1][1]), INK, z=17)]
s += [t(30, 535, 'Kilde: Norges Bank Investment Management, årsrapportene 2006–2025. Vår beregning.', z=14), '</svg>']
open('figur-realavkastning-samlet.svg', 'w').write('\n'.join(s))
