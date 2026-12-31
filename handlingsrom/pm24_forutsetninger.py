"""Forutsetningene bak inndekningsbehovet i 2060 i Perspektivmeldingen 2024.

Leser data/pm24_sammensetning_2060.csv (hva hullet består av) og data/pm24_folsomhet_2060.csv (hullet når én forutsetning endres).
Skriver figur-pm24-sammensetning.svg og figur-pm24-forutsetninger.svg. Kjør: python3 pm24_forutsetninger.py
"""
import csv, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
HULL = 6.2
S = [(r['post'], float(r['pst_enheter'])) for r in csv.DictReader(open('data/pm24_sammensetning_2060.csv'))]
E = [(r['endret_forutsetning'], float(r['hull_2060']), r['grunnlag']) for r in csv.DictReader(open('data/pm24_folsomhet_2060.csv'))]
print('sum av postene', round(sum(v for _, v in S), 1), 'mot', HULL, '| alder netto', round(sum(v for _, v in S[:3]), 1))

BL, OR, GR, INK, SEK, GRID = '#257de0', '#f47230', '#9a9a9a', '#191919', '#666666', '#e8e8e8'
t = lambda x, y, s, c=SEK, a='start', z=16, w=400: f'<text x="{x:.1f}" y="{y:.1f}" font-size="{z}" fill="{c}" text-anchor="{a}" font-weight="{w}">{s}</text>'
k = lambda v, f=False: (('+' if v > 0 and f else '') + f'{v:.1f}').replace('.', ',').replace('-', '−')
def topp(H, tittel, under): return [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 {H}" width="900" height="{H}" font-family="Inter, Arial, sans-serif">', f'<rect width="900" height="{H}" fill="#fff"/>', t(30, 42, tittel, INK, z=25, w=600), t(30, 72, under, z=17)]
def nokkel(s, y, a, b): s += [f'<rect x="30" y="{y-13}" width="16" height="16" rx="3" fill="{OR}"/>', t(54, y, a), f'<rect x="300" y="{y-13}" width="16" height="16" rx="3" fill="{BL}"/>', t(324, y, b)]

# 1: hva hullet består av, som trapp
X = lambda v: 300 + v * 58; y = 130; sum_ = 0
s = topp(620, 'Friske eldre i jobb veier opp det meste av eldrebølgen', 'Hva hullet i 2060 består av. Prosent av fastlandsøkonomien.')
nokkel(s, 104, 'Gjør hullet større', 'Gjør hullet mindre')
s.append(f'<line x1="{X(0)}" x2="{X(0)}" y1="122" y2="582" stroke="{SEK}"/>')
for navn, v in S:
    a, b = sorted((sum_, sum_ + v)); ny = sum_ + v
    s += [t(X(0) - 14, y + 22, navn, INK, 'end'), f'<rect x="{X(a):.1f}" y="{y}" width="{X(b)-X(a):.1f}" height="32" rx="3" fill="{OR if v > 0 else BL}"><title>{navn}: {k(v, True)}</title></rect>',
          t(X(b) + 8, y + 22, k(v, True), INK, z=16, w=600), f'<line x1="{X(ny):.1f}" x2="{X(ny):.1f}" y1="{y+32}" y2="{y+46}" stroke="{GR}"/>']
    sum_ = ny; y += 46
s += [t(X(0) - 14, y + 22, 'Hullet i 2060', INK, 'end', w=600), f'<rect x="{X(0)}" y="{y}" width="{HULL*58:.1f}" height="32" rx="3" fill="{INK}"/>', t(X(HULL) + 8, y + 22, k(HULL), INK, z=16, w=600),
      t(30, 607, 'Kilde: Finansdepartementet, Perspektivmeldingen 2024, figur 7.11 (avlest) og tabell 7.2. Summen avviker 0,1 på grunn av avrunding.', z=14), '</svg>']
open('figur-pm24-sammensetning.svg', 'w').write('\n'.join(s))

# 2: hullet når én forutsetning endres
X = lambda v: 390 + v * 32; y = 162
s = topp(162 + 36 * len(E) + 96, 'Bemanningen flytter hullet mest', 'Hullet i 2060 når én forutsetning endres. Prosent av fastlandsøkonomien.')
nokkel(s, 104, 'Hullet blir større', 'Hullet blir mindre')
bunn = y + 36 * len(E)
s += [t(X(HULL), 144, 'Meldingen: 6,2', INK, 'middle', w=600)]
for navn, v, g in E:
    a, b = sorted((HULL, v)); stjerne = '' if g == 'melding' else '*'
    s += [t(X(0) - 10, y + 18, navn + stjerne, INK, 'end'), f'<rect x="{X(a):.1f}" y="{y}" width="{X(b)-X(a):.1f}" height="25" rx="3" fill="{OR if v > HULL else BL}"><title>{navn}: {k(v)}</title></rect>',
          t(X(v) + (8 if v > HULL else -8), y + 18, k(v), INK, 'start' if v > HULL else 'end', w=600)]
    y += 36
s += [f'<line x1="{X(HULL):.1f}" x2="{X(HULL):.1f}" y1="152" y2="{bunn}" stroke="{INK}" stroke-width="2"/>',
      t(30, bunn + 28, '* Vår beregning eller avlesning. Endringene overlapper og kan ikke legges sammen.', z=14),
      t(30, bunn + 50, 'De andre bygger på meldingens egne tall, noen lagt til eller trukket fra 6,2.', z=14),
      t(30, bunn + 72, 'Kilde: Finansdepartementet, Perspektivmeldingen 2024, kapittel 7.', z=14), '</svg>']
open('figur-pm24-forutsetninger.svg', 'w').write('\n'.join(s))
