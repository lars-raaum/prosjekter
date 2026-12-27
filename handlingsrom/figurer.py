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

# 6: ventet fond i hver perspektivmelding, prosent av fastlands-BNP ved utgangen av året
B = {}
for r in les('pm_baner'): B.setdefault((r['melding'], r['bane']), {})[int(r['ar'])] = float(r['verdi'])
G = {r['melding']: float(r['bnp_vekst_ventet']) / 100 for r in les('pm_fondsavvik')}
U = {int(r['ar']): r for r in les('utfall')}; V = {a: float(r['fondsverdi_inngang']) for a, r in U.items() if r['fondsverdi_inngang']}; N = {int(r['ar']): float(r['bnp_fastland_mrd']) for r in les('bnp_fastland')}
bane = {m: B[m, 'fond'] for m in ('PM 2009', 'PM 2013')}
for m, real, fra in (('PM 2004', 4, 2010), ('PM 2017', 3, 2017), ('PM 2021', 3, 2022)):  # fond = uttak / uttaksprosent, flyttet fra inngangen til utgangen av året
    d = B[m, 'bruk']; bane[m] = {a - 1: d[a] / real * 100 * (1 + G[m]) for a in d if a >= fra}
H = 640; x = lambda a: 75 + (a - 2003) / 27 * 690; y = lambda v: 555 - v / 500 * 420
s = topp(H, 'Alle fem meldingene ventet et mye mindre oljefond', ['Fondet ved utgangen av året, prosent av BNP for Fastlands-Norge.', 'Grå linjer er banene i perspektivmeldingene (PM), lest av fra figurene.'])
for v in range(0, 501, 100): s += [f'<line x1="75" x2="765" y1="{y(v)}" y2="{y(v)}" stroke="{GRID}"/>', t(66, y(v) + 5, v, a='end')]
for a in range(2005, 2031, 5): s.append(t(x(a), 582, a, a='middle'))
linje = lambda d, c, w, e='': f'<polyline fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" {e} points="' + ' '.join(f'{x(a):.1f},{y(v):.1f}' for a, v in sorted(d.items())) + '"/>'
for m, d in bane.items():
    s += [linje(d, GR, 2.5), t(x(max(d)) + 10, y(d[max(d)]) + 5, m, SEK, z=16, w=600)]
F = {a - 1: 100 * V[a] / N[a - 1] for a in V if a - 1 in N and a - 1 >= 2003}
s += [linje(F, BL, 3.5), t(x(2023) - 6, y(F[2024]) + 12, 'Faktisk', INK, 'end', 17, 600), t(x(2025) + 10, y(F[2025]) + 5, f'{F[2025]:.0f}', INK, z=17, w=600),
      t(30, 622, 'Vår beregning. Kilder: Perspektivmeldingene 2004–2021, Nasjonalbudsjettet 2023 og 2027, SSB.', z=14), '</svg>']
open('figur-pm-fond.svg', 'w').write('\n'.join(s))

# 7: 3-prosentbanen i PM 2021, departementets oppdatering året etter og utfallet
H = 610; x = lambda a: 75 + (a - 2022) / 8 * 520; y = lambda v: 520 - (v - 8) / 6 * 350
s = topp(H, 'Høsten 2022 viste departementet en ny bane, men brukte det gamle tallet', ['Tre prosent av oljefondet, prosent av trend-BNP for Fastlands-Norge.', 'Aksen starter på 8.'])
s[2] = s[2].replace('font-size="25"', 'font-size="23"')
for v in range(8, 15): s += [f'<line x1="75" x2="595" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="{GRID}"/>', t(66, y(v) + 5, v, a='end')]
for a in range(2022, 2031, 2): s.append(t(x(a), 548, a, a='middle'))
F = {a: .03 * V[a] * float(U[a]['strukturelt_underskudd_pst_trend_bnp']) / float(U[a]['strukturelt_underskudd']) for a in range(2022, 2028)}
P = {k: B['PM 2021', k] for k in ('bruk', 'oppdatert_normal_gasspris', 'oppdatert_hoy_gasspris')}
s += [linje(P['bruk'], GR, 3), linje(P['oppdatert_normal_gasspris'], OR, 2.5, 'stroke-dasharray="6 5"'), linje(P['oppdatert_hoy_gasspris'], OR, 2.5), linje(F, BL, 3.5)]
s += [t(x(2026.5), y(F[2026]) - 8, 'Faktisk', INK, 'middle', 17, 600)]
for k, a, b in (('bruk', 'PM 2021', 'februar 2021'), ('oppdatert_normal_gasspris', 'Oppdatert', 'høsten 2022, normale gasspriser'), ('oppdatert_hoy_gasspris', 'Oppdatert', 'høsten 2022, høye gasspriser')):
    s += [t(x(2030) + 12, y(P[k][2030]) + 2, a, INK, z=16, w=600), t(x(2030) + 12, y(P[k][2030]) + 21, b, z=15)]
s += [t(30, 592, '2027 er anslag. Kilde: Nasjonalbudsjettet 2023 (figur 3.23) og 2027, Finansdepartementet. Faktisk er vår beregning.', z=14), '</svg>']
open('figur-pm2021.svg', 'w').write('\n'.join(s))

# 8: varslene om at rommet blir mindre, mot faktisk oljepengebruk
VA = {int(r['argang']): r['varsel'] for r in les('varsler')}
H = 660; x = lambda a: 70 + (a - 2001) / 26 * 730; y = lambda v: 575 - v / 14 * 400
s = topp(H, 'Varselet kom igjen og igjen, mens pengebruken steg', ['Oljepengebruk i budsjettåret, prosent av trend-BNP for Fastlands-Norge. Hvert punkt er', 'et budsjettår, farget etter hva nasjonalbudsjettet sa om rommet framover.'])
s += [f'<circle cx="38" cy="124" r="7" fill="{OR}"/>', t(52, 130, 'Lite eller mindre rom framover'), f'<circle cx="318" cy="124" r="6" fill="#fff" stroke="{OR}" stroke-width="3"/>', t(332, 130, 'Mildere: først etter hvert'), f'<circle cx="548" cy="124" r="6" fill="{GR}"/>', t(562, 130, 'Ikke noe slikt varsel for de nærmeste årene')]
for v in range(0, 15, 2): s += [f'<line x1="70" x2="800" y1="{y(v)}" y2="{y(v)}" stroke="{GRID}"/>', t(60, y(v) + 5, v, a='end')]
for a in range(2005, 2028, 5): s.append(t(x(a), 602, a, a='middle'))
s.append(f'<polyline fill="none" stroke="{SEK}" stroke-width="2" points="' + ' '.join(f'{x(q[0]):.1f},{y(q[1]):.1f}' for q in A) + '"/>')
for a, v, _ in A:
    k = VA.get(a); s.append(f'<circle cx="{x(a):.1f}" cy="{y(v):.1f}" r="{7 if k == "klart" else 6}" fill="{OR if k == "klart" else "#fff" if k else GR}" stroke="{OR if k == "mildere" else "#fff"}" stroke-width="{3 if k == "mildere" else 2}"/>')
D = {q[0]: q[1] for q in A}
for a, dx, yy, l in ((2004, -30, 395, ('NB 2004: «ikke rom for noen', 'vesentlig økning»')), (2011, -110, 292, ('NB 2011: «Hoveddelen av inn-', 'fasingen … ligger bak oss»')), (2018, -140, 200, ('NB 2018: «langt mindre enn', 'vi er blitt vant til»'))):
    s += [f'<line x1="{x(a):.1f}" x2="{x(a):.1f}" y1="{yy+28}" y2="{y(D[a])-11:.1f}" stroke="{GR}"/>'] + [t(x(a) + dx, yy + 20 * i, q, INK, z=16).replace('<text', '<text stroke="#fff" stroke-width="6" paint-order="stroke"') for i, q in enumerate(l)]
s += [t(30, 642, 'Ukraina-støtten er med. 2026 og 2027 er anslag. Kilde: Nasjonalbudsjettene 2001–2027. Vår klassifisering (data/varsler.csv).', z=14), '</svg>']
open('figur-varsler.svg', 'w').write('\n'.join(s))

# 9: inndekningsbehovet i hver perspektivmelding, avlest
B = {}
for r in les('inndekningsbehov'): B.setdefault(r['kilde'], []).append((int(r['ar']), float(r['pst_fastlands_bnp_avlest'])))
H = 660; x = lambda a: 75 + (a - 2007) / 53 * 600; y = lambda v: 145 + (9 - v) / 16 * 430
s = topp(H, 'Hullet i 2060 ble mer enn halvert i 2009, men vokste igjen', ['Udekket finansieringsbehov i offentlige finanser, prosent av fastlands-BNP. Over null må skattene opp', 'eller utgiftene ned. Under null er det rom. Målt mot startåret i hver melding.'])
for v in range(-6, 10, 3): s += [f'<line x1="75" x2="675" y1="{y(v)}" y2="{y(v)}" stroke="{SEK if v == 0 else GRID}"/>', t(65, y(v) + 5, str(v).replace('-', '−'), a='end')]
for a in range(2010, 2061, 10): s.append(t(x(a), y(-7) + 24, a, a='middle'))
for k, f in (('PM 2013', BL), ('PM 2021', BL), ('PM 2024', BL), ('PM 2004', GR), ('PM 2009', OR)):
    s += [f'<polyline fill="none" stroke="{f}" stroke-width="{3.5 if f == OR else 2.5}" stroke-linejoin="round" points="' + ' '.join(f'{x(a):.1f},{y(v):.1f}' for a, v in B[k]) + '"/>', f'<circle cx="{x(2060)}" cy="{y(B[k][-1][1]):.1f}" r="5" fill="{f}" stroke="#fff" stroke-width="2"/>']
for k, q in ((B['PM 2004'][-1][1], ('PM 2004', 'Før pensjonsreformen')), (5.75, ('PM 2013, 2021 og 2024', 'Reformen er med')), (B['PM 2009'][-1][1], ('PM 2009', 'Reformen legges inn'))):
    s += [t(690, y(k) + 3, q[0], INK, z=17, w=600), t(690, y(k) + 23, q[1], z=15)]
s += [t(30, 642, 'Lest av fra figurene i meldingene. PM 2017 viser ikke banen. Kilde: Perspektivmeldingene 2004, 2009, 2013, 2021 og 2024.', z=14), '</svg>']
open('figur-inndekningsbehov.svg', 'w').write('\n'.join(s))

# Oljepengebruken siden varslene: løpende og faste priser mot vedtatt budsjett for 2027
U = {int(r['ar']): r for r in les('utfall')}
VEDT = float(U[2027]['strukturelt_underskudd']) + 7.416  # budsjettavtalen, Innst. 2 S (2026–2027), PDF-side 17
N = {a: float(r['strukturelt_underskudd']) for a, r in U.items() if a >= 2001}
R_ = {a: v / float(U[a]['budsjettdeflator_2027']) for a, v in N.items()}
N[2027] = R_[2027] = VEDT
H = 690; x = lambda a: 80 + (a - 2001) / 26 * 730; y = lambda v: 590 - v / 650 * 460
s = topp(H, 'Oljepengebruken er reelt nesten fire ganger så stor som i 2011', ['Strukturelt oljekorrigert underskudd, mrd. kroner. 2027 er vedtatt budsjett.', 'Punktene er årene der nasjonalbudsjettet varslet klart at rommet var lite eller ble mindre.'])
for v in range(0, 601, 100):
    s += [f'<line x1="80" x2="810" y1="{y(v)}" y2="{y(v)}" stroke="{GRID}"/>', t(70, y(v) + 5, v, a='end')]
for a in (2001, 2005, 2010, 2015, 2020, 2025): s.append(t(x(a), 616, a, a='middle'))
for D, c in ((N, OR), (R_, BL)):
    s.append(f'<polyline fill="none" stroke="{c}" stroke-width="3" stroke-linejoin="round" points="' + ' '.join(f'{x(a):.1f},{y(v):.1f}' for a, v in sorted(D.items())) + '"/>')
for r in les('varsler'):
    a = int(r['argang'])
    if r['varsel'] == 'klart' and a < 2026: s.append(f'<circle cx="{x(a):.1f}" cy="{y(R_[a]):.1f}" r="6" fill="{BL}" stroke="#fff" stroke-width="2"/>')
s += [f'<circle cx="{x(2027):.1f}" cy="{y(VEDT):.1f}" r="7" fill="{INK}" stroke="#fff" stroke-width="2"/>', t(x(2027) + 12, y(VEDT) + 6, '616', INK, z=18, w=600),
      t(x(2016) - 14, y(R_[2016]) - 14, 'Faste 2027-priser', INK, 'end', 18, 600), t(x(2015) + 4, y(N[2015]) + 34, 'Løpende priser', INK, 'start', 18, 600),
      t(x(2011) + 8, y(R_[2011]) - 78, 'NB 2011: Hoveddelen av', INK, 'end', 15), t(x(2011) + 8, y(R_[2011]) - 60, 'innfasingen «ligger bak oss»', INK, 'end', 15), f'<line x1="{x(2011):.1f}" x2="{x(2011):.1f}" y1="{y(R_[2011]) - 53:.1f}" y2="{y(R_[2011]) - 9:.1f}" stroke="{SEK}"/>',
      t(x(2011), y(R_[2011]) + 24, f'{R_[2011]:.0f}', INK, 'middle', 15, 600), t(x(2011) + 4, y(N[2011]) + 24, f'{N[2011]:.0f}', INK, 'middle', 15, 600),
      t(x(2020.5), y(R_[2020]) - 14, 'Korona', a='middle', z=15), t(x(2025) - 10, y(R_[2025]) - 6, 'Økt Ukraina-støtte', a='end', z=15),
      t(30, 650, 'Vedtatt 2027 er regjeringens forslag pluss 7,4 mrd. i budsjettavtalen. 84 mrd. er Ukraina-støtte (forslaget).', z=14),
      t(30, 672, 'Kilde: NB 2027, tabell 5.15, og Innst. 2 S (2026–2027). Vår beregning.', z=14), '</svg>']
open('figur-oljepengebruk.svg', 'w').write('\n'.join(s))

# Sysselsettingen: målet og utviklingen, 20–64 år
D = {int(r['ar']): float(r['sysselsatte_pst_20_64']) for r in les('sysselsetting') if r['sysselsatte_pst_20_64']}
H = 560; x = lambda a: 80 + (a - 2009) / 26 * 730; y = lambda v: 460 - (v - 78) / 5.5 * 330
s = topp(H, 'Målet er 82 prosent i jobb. Andelen går feil vei', ['Sysselsatte i alderen 20–64 år, prosent av befolkningen. Aksen starter på 78.'])
for v in range(78, 84):
    s += [f'<line x1="80" x2="810" y1="{y(v)}" y2="{y(v)}" stroke="{GRID}"/>', t(70, y(v) + 5, v, a='end')]
for a in (2009, 2015, 2020, 2025, 2030, 2035): s.append(t(x(a), 488, a, a='middle'))
s += [f'<polyline fill="none" stroke="{BL}" stroke-width="3" stroke-linejoin="round" points="' + ' '.join(f'{x(a):.1f},{y(v):.1f}' for a, v in sorted(D.items())) + '"/>',
      f'<polyline fill="none" stroke="{SEK}" stroke-width="2" stroke-dasharray="6 5" points="' + ' '.join(f'{x(a):.1f},{y(v):.1f}' for a, v in ((2023, D[2023]), (2030, 82), (2035, 83))) + '"/>']
for a, v, l, dx, dy, an in ((2009, D[2009], '80,9', 0, -14, 'start'), (2025, D[2025], '79,5', 0, 26, 'middle'), (2030, 82, 'Mål 2030: 82', 10, 26, 'start'), (2035, 83, 'Mål 2035: 83', 0, -16, 'end')):
    s += [f'<circle cx="{x(a):.1f}" cy="{y(v):.1f}" r="6" fill="{BL if a < 2026 else "#fff"}" stroke="{"#fff" if a < 2026 else SEK}" stroke-width="2"/>', t(x(a) + dx, y(v) + dy, l, INK, an, 16, 600)]
s += [t(x(2027.2), y(81.2) + 26, 'Målet i PM 2024', z=15), t(30, 524, 'Tallene før 2021 er justert for bruddet i undersøkelsen. Kilde: SSB, tabell 13618, og Perspektivmeldingen 2024, s. 19.', z=14), '</svg>']
open('figur-sysselsetting.svg', 'w').write('\n'.join(s))
