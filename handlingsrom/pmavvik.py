"""Deler avviket mellom ventet og faktisk oljefond i perspektivmeldingene, i prosent av BNP for Fastlands-Norge ved utgangen av 2025.

Leser data/: pm_baner (lest av fra vektorkoordinatene i meldingenes figurer), fondsstrommer, nbim_fondet, bnp_fastland, kpi, prisvekst_ute, utfall.
Skriver data/pm_fondsavvik.csv, data/pm_forutsetninger.csv og data/pm2024_status.csv.

Ventet forløp: innbetaling, realavkastning og uttaksregel fra meldingen, men med faktisk prisvekst. Meldingene regner i faste kroner, så uventet prisvekst skal ikke telle som bom.
Avkastning ventes å være realavkastningen + faktisk prisvekst ute (NBIM). Kronen ventes å svekke seg med forskjellen mellom prisveksten hjemme (KPI) og ute, altså uendret realkurs.
BNP-veksten (reelt) er den som får forløpet til å treffe meldingens egen fondsbane i 2025. Med 2 prosent prisvekst gir den 4,5 prosent for PM 2009, som meldingen selv oppgir.
Hver årsak byttes fra ventet til faktisk i alle rekkefølger, og snittet brukes (Shapley). Da avhenger ikke svaret av rekkefølgen.
BNP-leddet omfatter uventet realvekst, at prisen på BNP økte mer enn KPI, og senere revisjoner av nivået.
"""
import csv, itertools, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
les = lambda n: list(csv.DictReader(open(f'data/{n}.csv')))
B = {}
for r in les('pm_baner'): B.setdefault((r['melding'], r['bane']), {})[int(r['ar'])] = float(r['verdi'])
V = {int(r['ar']): float(r['fondsverdi_inngang']) for r in les('utfall') if r['fondsverdi_inngang']}
REG = {int(r['ar']): (float(r['kontantstrom_mrd']), float(r['overforing_mrd']), float(r['oljepris_kr'])) for r in les('fondsstrommer') if r['type'] == 'regnskap'}
N = {int(r['ar']): float(r['bnp_fastland_mrd']) for r in les('bnp_fastland')}
KPI = {int(r['ar']): float(r['kpi_2015_100']) for r in les('kpi')}
NB = {int(r['ar']): r for r in les('nbim_fondet')}
HJEMME = {y: KPI[y] / KPI[y - 1] - 1 for y in KPI if y - 1 in KPI}
UTE = {y: float(r['prisvekst_pst']) / 100 for r in les('prisvekst_ute') for y in range(int(r['fra']), int(r['til']) + 1)}  # snitt utledet av NBIMs årsrapport 2025, tabell 5
MAL = .02  # inflasjonsmålet er 2 prosent, 2,5 før 2018; brukes bare til å regne om nominelle tall meldingene selv oppgir
T = 2025
LEDD = ('innbetaling', 'avkastning', 'krone', 'uttak', 'bnp', 'start')
# melding: siste år før banen, ventet fond da (mrd.), fastlands-BNP slik det ble målt da, realavkastning
M = {'PM 2004': (2004, 1053.1, 1312.0, .04), 'PM 2009': (2008, 1.1984 * 1829.9, 1829.9, .04),
     'PM 2013': (2012, 3793.1, 2202.6, .04), 'PM 2017': (2016, 225.9 / .03, 2731.0, .03), 'PM 2021': (2021, 10400.0, 3185.0, .03)}  # PM 2021: BNP utledet av 312 mrd. = 9,4 prosent i 2022
FASTE = {'PM 2017': ('bruk_mrd_2017kr', 2017), 'PM 2021': ('bruk_mrd_2021kr', 2021)}  # baner i faste kroner

FAKTA = {}
for y in range(2005, T + 1):
    K, U, _ = REG[y]; bas = V[y] + (K - U) / 2
    d = {k: float(NB[y][k]) - float(NB[y - 1][k]) for k in ('avkastning_akk', 'krone_akk')}
    FAKTA[y] = dict(K=K, u=U / V[y], R=d['avkastning_akk'] / bas, C=d['krone_akk'] / bas, rest=V[y + 1] - V[y] - (K - U) - sum(d.values()))

def forlop(m, g, faktisk=(), hjemme=HJEMME, ute=UTE):
    """Fond ved utgangen av 2025 og BNP i 2025. 'faktisk' er leddene som byttes ut med det som skjedde."""
    s, F, N0, real = M[m]; b = N0; nivaa = 1
    if 'start' in faktisk: F = V[s + 1]
    for y in range(s + 1, T + 1):
        b *= (1 + g) * (1 + hjemme[y]); f = FAKTA[y]
        R = (1 + real) * (1 + ute[y]) - 1; C = (1 + real) * (1 + hjemme[y]) - 1 - R
        if m in FASTE:  # banen er i faste kroner og uttaket lik realavkastningen, så innbetalingen er økningen i fondet
            navn, basis = FASTE[m]; nivaa *= 1 + hjemme[y] if y > basis else 1; k = (B[m, navn][y + 1] - B[m, navn][y]) / real * nivaa
        else: k = B[m, 'innbetaling'][y] / 100 * b
        if 'innbetaling' in faktisk: k = f['K']
        u = f['u'] if 'uttak' in faktisk else real
        if m == 'PM 2004' and y < 2010 and 'uttak' not in faktisk: u = B[m, 'bruk'][y] / 100 * b / F  # over 4 prosent til banen nås
        netto = k - u * F
        r = (f['R'] if 'avkastning' in faktisk else R) + (f['C'] if 'krone' in faktisk else C)
        F += netto + r * (F + netto / 2) + (f['rest'] if 'start' in faktisk else 0)
    return F, N[T] if 'bnp' in faktisk else b

def ventet_andel(m, g):
    real = M[m][3]
    return B[m, 'fond'][T] if (m, 'fond') in B else B[m, 'bruk'][T + 1] / real * (1 + g) * (1 + MAL)

def del_opp(m, hjemme=HJEMME, ute=UTE):
    lo, hi = -.04, .13
    for _ in range(60):
        g = (lo + hi) / 2; F, b = forlop(m, g, (), hjemme, ute)
        lo, hi = (g, hi) if 100 * F / b > ventet_andel(m, g) else (lo, g)
    kjent = {}
    def verdi(p):
        p = frozenset(p)
        if p not in kjent: F, b = forlop(m, g, p, hjemme, ute); kjent[p] = 100 * F / b
        return kjent[p]
    P = list(itertools.permutations(LEDD))
    bid = {l: sum(verdi(p[:p.index(l) + 1]) - verdi(p[:p.index(l)]) for p in P) / len(P) for l in LEDD}
    assert abs(verdi(LEDD) - 100 * V[T + 1] / N[T]) < .01
    s, _, N0, _ = M[m]
    return {'melding': m, 'ventet': verdi(()), **bid, 'faktisk': verdi(LEDD), 'fond_ventet_mrd_2025kr': forlop(m, g, (), hjemme, ute)[0], 'fond_faktisk_mrd': V[T + 1],
            'bnp_realvekst_ventet': 100 * g, 'bnp_realvekst_faktisk': 100 * ((N[T] / N0 * KPI[s] / KPI[T]) ** (1 / (T - s)) - 1), 'bnp_vekst_ventet': 100 * ((1 + g) * (1 + MAL) - 1),
            'innbetalt_ventet_pst_bnp': None if m in FASTE else sum(B[m, 'innbetaling'][y] for y in range(s + 1, T + 1)) / (T - s),
            'innbetalt_faktisk_pst_bnp': sum(100 * REG[y][0] / N[y] for y in range(s + 1, T + 1)) / (T - s)}

OLJE = {'PM 2004': (2005, lambda y: 180), 'PM 2009': (2009, lambda y: 400), 'PM 2013': (2013, lambda y: 525), 'PM 2017': (2017, lambda y: 480 + 30 * min(y - 2017, 8) / 8)}
FRA = {'PM 2004': 2008, 'PM 2009': 2010, 'PM 2013': 2014, 'PM 2017': 2017}
def forutsetning(m):
    s, _, _, real = M[m]; basis, pris = OLJE[m]; ar = range(FRA[m], T + 1); geo = 1
    for y in range(s + 1, T + 1): geo *= (1 + float(NB[y]['avkastning_pst_valutakurv']) / 100) / (1 + UTE[y])
    return {'melding': m, 'oljepris_kroner_av': basis, 'fra': FRA[m], 'oljepris_ventet': sum(map(pris, ar)) / len(ar), 'oljepris_faktisk': sum(REG[y][2] * KPI[basis] / KPI[y] for y in ar) / len(ar),
            'oljepris_faktisk_uten_2021_23': sum(REG[y][2] * KPI[basis] / KPI[y] for y in ar if y not in (2021, 2022, 2023)) / (len(ar) - 3),
            'realavkastning_ventet': 100 * real, 'realavkastning_faktisk': 100 * (geo ** (1 / (T - s)) - 1),
            'uttak_ventet': 100 * real, 'uttak_faktisk_2025': 100 * FAKTA[T]['u']}

def status_2024():
    """Fondet ved inngangen til året i PM 2024 (17 900 mrd. i 2025, siden banen i figur 7.5 / 3 prosent) mot faktisk. Trend-BNP er dagens."""
    U = {int(r['ar']): r for r in les('utfall')}; b = B['PM 2024', 'bruk']; ut = []
    for y in (2025, 2026, 2027):
        s, u = float(U[y]['strukturelt_underskudd']), float(U[y]['ukraina_bevilgning']); tr = lambda a: float(U[a]['strukturelt_underskudd']) / float(U[a]['strukturelt_underskudd_pst_trend_bnp']) * 100
        v = 17900 * b[y] / b[2025] * tr(y) / tr(2025)
        ut.append({'ar': y, 'fond_ventet_mrd': v, 'fond_faktisk_mrd': V[y], 'faktisk_over_ventet_pst': 100 * (V[y] / v - 1), 'fond_ventet_pst_trend_bnp': b[y] / .03, 'fond_faktisk_pst_trend_bnp': 100 * V[y] / tr(y),
                   'bruk_ventet_3pst': b[y], 'bruk_ventet_etter_buffer': b[y] * .9, 'bruk_faktisk': 100 * s / tr(y), 'bruk_faktisk_uten_ukraina': 100 * (s - u) / tr(y)})
    return ut

def skriv(navn, rader):
    with open(f'data/{navn}.csv', 'w') as f:
        w = csv.DictWriter(f, rader[0], lineterminator='\n'); w.writeheader(); w.writerows({k: round(v, 1) if isinstance(v, float) else v for k, v in r.items()} for r in rader)
if __name__ == '__main__':
    A = [del_opp(m) for m in M]; F = [forutsetning(m) for m in OLJE]
    skriv('pm_fondsavvik', A); skriv('pm_forutsetninger', F); skriv('pm2024_status', status_2024())
    for r in A + F: print({k: round(v, 1) if isinstance(v, float) else v for k, v in r.items()})
