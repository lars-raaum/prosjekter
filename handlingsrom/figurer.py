"""Lager figur-fond.svg og figur-handlingsrom.svg fra data/. Kjør beregn.py først."""
import csv, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
les = lambda n: list(csv.DictReader(open(f'data/{n}.csv')))
BL, OR, GR, INK, SEK, GRID = '#257de0', '#f47230', '#b9b9b9', '#191919', '#666666', '#e8e8e8'
W = 900
def topp(H, tittel, under):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Inter, Arial, sans-serif">',
            f'<rect width="{W}" height="{H}" fill="#fff"/>', f'<text x="30" y="42" font-size="25" font-weight="600" fill="{INK}">{tittel}</text>',
            *[f'<text x="30" y="{72+i*24}" font-size="17" fill="{SEK}">{u}</text>' for i, u in enumerate(under)]]
t = lambda x, y, s, c=SEK, a='start', z=16, w=400: f'<text x="{x:.1f}" y="{y:.1f}" font-size="{z}" fill="{c}" text-anchor="{a}" font-weight="{w}">{s}</text>'

# 1: fondsverdi
H = 620; x = lambda a: 95 + (a - 2004) / 23 * 720; y = lambda v: 545 - v / 23000 * 420
s = topp(H, 'Fondet ble som regel større enn anslått', ['Verdi ved inngangen til året, mrd. løpende kroner. Hver grå linje er', 'framskrivingen i ett nasjonalbudsjett (NB 2004–NB 2021, inntil sju år fram).'])
for v in range(0, 25000, 5000):
    s += [f'<line x1="95" x2="815" y1="{y(v)}" y2="{y(v)}" stroke="{GRID}"/>', t(86, y(v) + 5, f'{v:,}'.replace(',', ' '), a='end')]
for a in range(2005, 2028, 5): s.append(t(x(a), 572, a, a='middle'))
P = {}
for r in les('fondsverdi_anslag'): P.setdefault(int(r['argang']), []).append((int(r['ar']), float(r['anslag_mrd_lopende'])))
for v, p in P.items():
    p = [q for q in p if q[0] <= v + 7]
    if len(p) > 1: s.append(f'<polyline fill="none" stroke="{GR}" stroke-width="2" points="' + ' '.join(f'{x(a):.1f},{y(b):.1f}' for a, b in p) + '"/>')
F = [(int(r['ar']), float(r['fondsverdi_inngang'])) for r in les('utfall') if int(r['ar']) >= 2004]
s.append(f'<polyline fill="none" stroke="{BL}" stroke-width="3.5" stroke-linejoin="round" points="' + ' '.join(f'{x(a):.1f},{y(b):.1f}' for a, b in F) + '"/>')
s += [t(x(2023.6), y(18800), 'Faktisk', INK, 'end', 18, 600), t(x(2025.2), y(9300), 'Anslag', SEK, 'start', 18, 600),
      t(30, 604, '2027 er anslag. Kilde: Nasjonalbudsjettene 2004–2027, Finansdepartementet.', z=14), '</svg>']
open('figur-fond.svg', 'w').write('\n'.join(s))

# 2: handlingsrom
R = [r for r in les('resultat') if r['handlingsrom_anslag']]
H = 205 + 52 * len(R) + 60; X = lambda v: 210 + (v + 5) / 40 * 630
s = topp(H, 'Etter finanskrisen ble rommet langt større enn anslått', ['Årlig vekst i handlingsrommet de tre neste årene, mrd. kroner i budsjettårets priser.', 'Skattevekst før skattelette + økt fondsbruk − vekst i folketrygden.'])
s += [f'<circle cx="222" cy="128" r="7" fill="{GR}"/>', t(236, 134, 'Anslått'), f'<circle cx="322" cy="128" r="7" fill="{BL}"/>', t(336, 134, 'Faktisk (vår beregning)')]
b = 170 + 52 * len(R)
for v in range(-5, 36, 5):
    s += [f'<line x1="{X(v)}" x2="{X(v)}" y1="155" y2="{b}" stroke="{SEK if v == 0 else GRID}"/>', t(X(v), b + 22, str(v).replace('-', '−'), a='middle')]
for i, r in enumerate(R):
    yy = 182 + 52 * i; a, u = float(r['handlingsrom_anslag']), float(r['handlingsrom_utfall']); n = lambda v: f'{v + (1e-6 if v > 0 else -1e-6):.0f}'.replace('-0', '0').replace('-', '−')
    s += [t(30, yy + 6, f"NB {r['argang']}" + (' *' if r['argang'] == '2017' else ''), INK, z=18, w=600), t(200, yy + 6, r['vindu'].replace('-', '–'), a='end', z=15),
          f'<line x1="{X(a)}" x2="{X(u)}" y1="{yy}" y2="{yy}" stroke="{GR}" stroke-width="3"/>',
          f'<circle cx="{X(a)}" cy="{yy}" r="8" fill="{GR}" stroke="#fff" stroke-width="2"/><circle cx="{X(u)}" cy="{yy}" r="8" fill="{BL}" stroke="#fff" stroke-width="2"/>']
    h = u >= a
    s += [t(X(a) + (-14 if h else 14), yy + 6, n(a), a='end' if h else 'start'), t(X(u) + (14 if h else -14), yy + 6, n(u), INK, 'start' if h else 'end', w=600)]
s += [t(30, b + 52, '* To år, og avviket forsvinner med en annen prisomregning av folketrygden. NB 2012, 2015 og 2016 mangler fondsanslag.', z=14), '</svg>']
open('figur-handlingsrom.svg', 'w').write('\n'.join(s))
