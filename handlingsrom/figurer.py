"""Lager figurene (.svg) fra data/. Kjør beregn.py og fondsavvik.py først."""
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

# 3: 2017-2024
R = list(csv.DictReader(open('data/resultat_2017_2024.csv')))
H = 232 + 52 * len(R) + 84; X = lambda v: 215 + (v + 20) / 80 * 630
s = topp(H, 'Rommet vokste mer enn anslått også etter 2019', ['Årlig vekst i handlingsrommet i målt periode, mrd. kroner i startårets priser.', 'Skattevekst før regelendringer + økt fondsbruk − vekst i folketrygden.'])
s += [f'<circle cx="38" cy="130" r="7" fill="{GR}"/>', t(52, 136, 'Anslått'), f'<circle cx="138" cy="130" r="7" fill="{BL}"/>', t(152, 136, 'Faktisk uten koronatiltak 2020–2021 og Ukraina-støtte'),
      f'<circle cx="38" cy="160" r="6" fill="#fff" stroke="{BL}" stroke-width="2"/>', t(52, 166, 'Faktisk, alt medregnet')]
b = 197 + 52 * len(R)
for v in range(-20, 61, 20):
    s += [f'<line x1="{X(v)}" x2="{X(v)}" y1="185" y2="{b}" stroke="{SEK if v == 0 else GRID}"/>', t(X(v), b + 22, str(v).replace('-', '−'), a='middle')]
for i, r in enumerate(R):
    yy = 211 + 52 * i; a, u, w = (float(r[k]) for k in ('handlingsrom_anslag', 'handlingsrom_utfall_uten_korona_ukraina', 'handlingsrom_utfall')); n = lambda v: f'{v + (1e-6 if v > 0 else -1e-6):.0f}'.replace('-', '−')
    s += [t(30, yy + 6, r['kilde'], INK, z=18, w=600), t(205, yy + 6, r['vindu'].replace('-', '–'), a='end', z=15),
          f'<line x1="{X(min(a, u, w))}" x2="{X(max(a, u, w))}" y1="{yy}" y2="{yy}" stroke="{GRID}" stroke-width="2"/>', f'<line x1="{X(a)}" x2="{X(u)}" y1="{yy}" y2="{yy}" stroke="{GR}" stroke-width="3"/>',
          f'<circle cx="{X(a)}" cy="{yy}" r="8" fill="{GR}" stroke="#fff" stroke-width="2"/>', f'<circle cx="{X(w)}" cy="{yy}" r="6" fill="#fff" stroke="{BL}" stroke-width="2"/>', f'<circle cx="{X(u)}" cy="{yy}" r="8" fill="{BL}" stroke="#fff" stroke-width="2"/>']
    s += [t(X(a), yy + 25, n(a), a='middle'), t(X(u), yy - 13, n(u), INK, 'middle', w=600)]
s += [t(30, b + 50, 'PM 2017 er målt over ti år, med skatt og folketrygd fra NB 2017. 2026–2027 er anslag. 2020–2023 er usikre.', z=14),
      t(30, b + 70, 'Kilde: Finansdepartementet, egne beregninger.', z=14), '</svg>']
open('figur-2017-2024.svg', 'w').write('\n'.join(s))

# 4: perspektivmeldingene, prosent av fastlands-BNP
A = [(int(r['ar']), float(r['strukturelt_underskudd_pst_trend_bnp']), float(r['strukturelt_underskudd_pst_trend_bnp']) * (1 - float(r['ukraina_bevilgning'] or 0) / float(r['strukturelt_underskudd']))) for r in les('utfall')]
H = 640; x = lambda a: 70 + (a - 2001) / 29 * 680; y = lambda v: 555 - v / 14 * 420
s = topp(H, 'Bare PM 2009 lå nær den faktiske oljepengebruken', ['Strukturelt underskudd i prosent av trend-BNP for Fastlands-Norge. Grå linjer går rett fra', 'startnivået til slutt- eller toppnivået som meldingen oppgir.'])
for v in range(0, 15, 2): s += [f'<line x1="70" x2="750" y1="{y(v)}" y2="{y(v)}" stroke="{GRID}"/>', t(60, y(v) + 5, v, a='end')]
for a in range(2005, 2031, 5): s.append(t(x(a), 582, a, a='middle'))
for r in les('perspektivmeldinger'):
    a, b, c, d = int(r['startaar']), float(r['start_pst']), int(r['sluttaar']), float(r['slutt_pst'])
    s += [f'<line x1="{x(a)}" y1="{y(b)}" x2="{x(c)}" y2="{y(d)}" stroke="{GR}" stroke-width="2.5"/>', f'<circle cx="{x(c)}" cy="{y(d)}" r="5" fill="{GR}"/>',
          t(x(c) + 12, y(d) + {'PM 2013': 0, 'PM 2017': 10, 'PM 2009': 8}.get(r['kilde'], 6), r['kilde'], SEK, z=16, w=600)]
pl = lambda k, ekstra: f'<polyline fill="none" stroke="{BL}" stroke-linejoin="round" {ekstra} points="' + ' '.join(f'{x(q[0]):.1f},{y(q[k]):.1f}' for q in A if k == 1 or q[0] >= 2021) + '"/>'
s += [pl(2, 'stroke-width="2.5" stroke-dasharray="6 5"'), pl(1, 'stroke-width="3.5"'), t(x(2027) + 10, y(12.6) + 5, 'Faktisk', INK, z=17, w=600), t(x(2027) + 10, y(10.9) + 5, 'Uten Ukraina-støtte', INK, z=16),
      t(30, 622, '2026 og 2027 er anslag. Kilde: Perspektivmeldingene 2004–2017 og Nasjonalbudsjettet 2027.', z=14), '</svg>']
open('figur-perspektivmeldinger.svg', 'w').write('\n'.join(s))

# 5: hvorfor fondet avvek fra anslaget
R = [r for r in les('fondsavvik') if r['ar_fram'] == '3']; g = lambda r, *k: sum(100 * float(r[q]) for q in k) / float(r['anslag'])
H = 790; s = topp(H, 'Først bommet anslaget på oljepengene, så på børs og krone', ['Avvik mellom faktisk og anslått fondsverdi tre år fram, delt på årsak.', 'Prosent av anslaget. Hver stolpe er ett nasjonalbudsjett, NB 2004–NB 2021.'])
for i, (navn, k) in enumerate((('Netto innskudd', ('olje_inn', 'uttak')), ('Avkastning', ('avkastning',)), ('Kronekurs', ('krone',)), ('Startverdi og rest', ('start', 'annet')))):
    x0, y0 = 75 + 425 * (i % 2), 160 + 300 * (i // 2); Y = lambda v: y0 + 35 + (40 - v) / 80 * 200
    s.append(t(x0 - 45, y0 + 8, navn, INK, z=19, w=600))
    for v in (-40, -20, 0, 20, 40): s += [f'<line x1="{x0}" x2="{x0+360}" y1="{Y(v)}" y2="{Y(v)}" stroke="{SEK if v == 0 else GRID}"/>', t(x0 - 8, Y(v) + 5, str(v).replace('-', '−'), a='end', z=14)]
    q = [(int(r['argang']), g(r, *k)) for r in R]; st = max(q, key=lambda z: abs(z[1]))
    for a, v in q:
        X = x0 + 4 + (a - 2004) * 20
        s.append(f'<rect x="{X}" width="14" y="{min(Y(v), Y(0)):.1f}" height="{abs(Y(v)-Y(0)):.1f}" rx="2" fill="{BL}"/>')
        if a % 5 == 0: s.append(t(X + 7, y0 + 258, a, a='middle', z=14))
        if (a, v) == st: s.append(t(X + 7, Y(v) + (-7 if v > 0 else 19), f'{v:+.0f}'.replace('-', '−'), INK, 'middle', 15, 600).replace('<text', '<text stroke="#fff" stroke-width="5" paint-order="stroke"'))
s += [t(30, 772, 'Vår beregning. Kilder: Nasjonalbudsjettene 2004–2027 (Finansdepartementet) og Norges Bank Investment Management.', z=14), '</svg>']
open('figur-fondsavvik.svg', 'w').write('\n'.join(s))
