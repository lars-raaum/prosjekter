"""Anslått mot faktisk vekst i handlingsrommet, per årgang av nasjonalbudsjettet.

Kjør: python3 beregn.py   (bare standardbiblioteket)
Leser data/*.csv, skriver data/resultat*.csv, data/kontroll_brutto.csv og data/fondsverdi_treff.csv.

Årgang v sammenlignes med gjennomsnittlig årlig realvekst fra v til v+3, i v-kroner
(statsbudsjettets utgiftsdeflator). Vinduene stopper i 2019 for å holde pandemien utenfor.
Handlingsrom = skattevekst før skattelette + økt fondsbruk - vekst i folketrygden.
"""
import csv, os, statistics as st
os.chdir(os.path.dirname(os.path.abspath(__file__)))

def les(n):
    with open(f'data/{n}.csv') as f:
        return [{k: (float(v) if v.replace('.', '', 1).replace('-', '', 1).isdigit() else (v or None)) for k, v in r.items()} for r in csv.DictReader(f)]

utf = {int(r['ar']): r for r in les('utfall')}
kol = lambda k: {y: r[k] for y, r in utf.items() if r[k] is not None}
D, UND, SKATT, FT = map(kol, ('budsjettdeflator_2026', 'strukturelt_underskudd', 'strukturelle_skatter', 'folketrygd_ssb'))
G14, G16, LETTE, FOND = map(kol, ('folketrygd_gulbok2014_2014kr', 'folketrygd_gulbok2016_2016kr', 'netto_skattelette_forslag', 'fondsverdi_inngang'))

def vekst(s, a, b, basis):
    return (s[b] * D[basis] / D[b] - s[a] * D[basis] / D[a]) / (b - a)

def folketrygd(a, b):
    """Gul boks egen realvekst. Etter 2016 finnes bare snittvekst: 1,8 % per år 2013-2019 (Gul bok 2020 tab. 4.2)."""
    if a in G14 and b in G14 and b <= 2013: return (G14[b] - G14[a]) / (b - a) * D[a] / D[2014]
    if a in G16 and b in G16: return (G16[b] - G16[a]) / (b - a) * D[a] / D[2016]
    if a >= 2014: return FT[a] * .018

rad = []
for r in les('anslag'):
    v = int(r['argang'])
    a = 2001 if v == 2002 else v              # NB2002 gjelder 2001-2005, regnet i 2001-kroner
    b = 2005 if v == 2002 else min(v + 3, 2019)
    if b - a < 2: continue                    # ett år er for kort til å si noe
    f = lambda x: None if x is None else round(x, 1)
    s_a = None if r['skatt_mrd'] is None else r['skatt_mrd'] - r['merprisvekst_trukket_fra']
    s_u = vekst(SKATT, a, b, a) + sum(LETTE.get(y, 0) for y in range(a + 1, b + 1)) / (b - a) if v != 2002 else None
    u_a, u_u = r['fond_mrd'], vekst(UND, a, b, a)
    t_a, t_u = r['folketrygd_mrd'], folketrygd(a, b)
    alt = None not in (s_a, u_a, t_a, s_u, t_u)
    A = s_a + u_a - t_a if alt else None
    U = s_u + u_u - t_u if alt else None
    U2 = s_u + u_u - vekst(FT, a, b, a) if alt else None
    rad.append({'argang': v, 'vindu': f'{a}-{b}', 'skatt_anslag': f(s_a), 'skatt_utfall': f(s_u), 'fond_anslag': f(u_a), 'fond_utfall': f(u_u),
                'folketrygd_anslag': f(t_a), 'folketrygd_utfall': f(t_u), 'handlingsrom_anslag': f(A), 'handlingsrom_utfall': f(U),
                'handlingsrom_utfall_ssb_folketrygd': f(U2), 'avvik': f(U - A) if alt else None})

# 2017-2024: rå tall og tall uten koronatiltak og Ukraina-støtte. NB 2027s deflator, faste priser i budsjettåret.
D27, KOR, UKR, L20 = map(kol, ('budsjettdeflator_2027', 'koronatiltak', 'ukraina_bevilgning', 'netto_skattelette_2020_2027'))
RENS = {y: UND[y] - KOR.get(y, 0) - UKR.get(y, 0) for y in D27}
LET = {**LETTE, **L20}
# Gul boks snittrealvekst: 1,8 % 2013-2017 (Gul bok 2020 tab. 4.2), 2,5 % 2017-2021, 1,9 % 2021-2026, 1,6 % 2026-2027 (Gul bok 2027 tab. 4.2)
FTV = {y: .018 if y <= 2017 else .025 if y <= 2021 else .019 if y <= 2026 else .016 for y in range(2014, 2028)}
def vekst27(s, a, b, basis): return (s[b] / D27[b] - s[a] / D27[a]) * D27[basis] / (b - a)
def periode(a, b, basis=None):
    k = basis or a
    ft = FT[a] / D27[a] * D27[k]; n = ft
    for y in range(a + 1, b + 1): n *= 1 + FTV[y]
    u = {'skatt_brutto': vekst27(SKATT, a, b, k), 'fond': vekst27(UND, a, b, k), 'fond_rens': vekst27(RENS, a, b, k), 'folketrygd': (n - ft) / (b - a)}
    u['skatt'] = u['skatt_brutto'] + sum(LET.get(y, 0) / D27[y] * D27[k] for y in range(a + 1, b + 1)) / (b - a)
    return u
rad2 = []
for r in les('anslag_2017_2024'):
    v = int(r['argang']); b = int(r['sluttaar']); p = D27[v] / D27[int(r['prisaar'])]; u = periode(v, b)
    lav = lambda k: (r[k + '_lav'] + r[k + '_hoy']) / 2 * (p if r['prisaar'] != v else 1)
    ftr = r['folketrygd_mrd'] * p
    A = lav('skatt') + lav('fond') - ftr
    dA = r['demografi_mrd'] * p if r['demografi_mrd'] else None
    dU = 5 * D27[v] / D27[2024]   # demografi: 5 mrd. 2024-kroner per år (PM 2024 tab. 7.1, 2011-2019, "om lag tilsvarende" til 2033)
    ro = lambda x: round(x, 1)
    rad2.append({'argang': v, 'kilde': r['kilde'], 'vindu': f'{v}-{b}', 'skatt_anslag': ro(lav('skatt')), 'skatt_utfall': ro(u['skatt']), 'skatt_utfall_ujustert': ro(u['skatt_brutto']),
                 'fond_anslag': ro(lav('fond')), 'fond_utfall': ro(u['fond']), 'fond_utfall_uten_korona_ukraina': ro(u['fond_rens']),
                 'folketrygd_anslag': ro(ftr), 'folketrygd_utfall': ro(u['folketrygd']), 'handlingsrom_anslag': ro(A),
                 'handlingsrom_utfall': ro(u['skatt'] + u['fond'] - u['folketrygd']), 'handlingsrom_utfall_uten_korona_ukraina': ro(u['skatt'] + u['fond_rens'] - u['folketrygd']),
                 'demografi_anslag': '' if dA is None else ro(dA), 'demografi_utfall': ro(dU), 'etter_demografi_anslag': '' if dA is None else ro(A - dA),
                 'etter_demografi_utfall': ro(u['skatt'] + u['fond'] - u['folketrygd'] - dU), 'etter_demografi_utfall_uten_korona_ukraina': ro(u['skatt'] + u['fond_rens'] - u['folketrygd'] - dU)})

# Kontroll mot departementets egne bruttotall (skatt før lettelser + fondsbruk, ingenting trukket fra), fra svar på budsjettspørsmål.
# Perioden 2014-2017 er veksten fra 2013 til 2017. Se data/budsjettsporsmal.csv for ordlyd og lenker.
BRUTTO = [(2002, 2005, 2017, 28, 'knapt 28', '476 (2017)'), (2006, 2013, 2017, 25, 'knapt 25', '476 (2017)'), (2014, 2016, 2016, 38, 'i underkant av 115 samlet', '1 (revidert 2016)'),
          (2014, 2017, 2017, 39, 'om lag 39', '476 (2017)'), (2014, 2018, 2018, 35, 'om lag 35', '110 (2018)'), (2014, 2021, 2021, 35, 'rundt 35, korrigert for pandemien i 2020', '1167 (2021)')]
rad4 = []
for fra, til, pris, dep, ordlyd, spm in BRUTTO:
    a, n = fra - 1, til - fra + 1
    s = vekst27(SKATT, a, til, pris) + sum(LET.get(y, 0) / D27[y] * D27[pris] for y in range(fra, til + 1)) / n
    fo, fr = vekst27(UND, a, til, pris), vekst27(RENS, a, til, pris)
    rad4.append({'periode': f'{fra}-{til}', 'prisaar': pris, 'departementet': dep, 'ordlyd': ordlyd, 'sporsmal': spm, 'skatt': round(s, 1), 'fond': round(fo, 1), 'fond_uten_korona': round(fr, 1),
                 'brutto': round(s + fo, 1), 'brutto_uten_korona': round(s + fr, 1), 'avvik_uten_korona': round(s + fr - dep, 1)})

# Perspektivmeldingene: oljepengebruk i prosent av trend-BNP for Fastlands-Norge
PST = kol('strukturelt_underskudd_pst_trend_bnp')
rad3 = []
for r in les('perspektivmeldinger'):
    m, a = int(r['maalt_aar']), int(r['startaar'])
    rad3.append({'kilde': r['kilde'], 'anslag_start': r['start_pst'], 'anslag_slutt': r['slutt_pst'], 'anslag_sluttaar': int(r['sluttaar']), 'faktisk_start': PST[a], 'maalt_aar': m,
                 'faktisk': PST[m], 'faktisk_uten_ukraina': round(PST[m] * (1 - UKR[m] / UND[m]), 1), 'uttak_pst_av_fondet': round(100 * UND[m] / FOND[m], 1), 'fond_ganger_bnp': round(FOND[m] * PST[m] / 100 / UND[m], 1)})

def skriv(n, rader):
    with open(f'data/{n}.csv', 'w', newline='') as fil:
        w = csv.DictWriter(fil, rader[0]); w.writeheader(); w.writerows(rader)
skriv('resultat', rad)
skriv('resultat_2017_2024', rad2)
skriv('resultat_perspektivmeldinger', rad3)
skriv('kontroll_brutto', rad4)

fo = {}
for r in les('fondsverdi_anslag'): fo.setdefault(int(r['argang']), {})[int(r['ar'])] = r['anslag_mrd_lopende']
treff = [{'argang': y, **{f'avvik_pst_{h}_ar': round(100 * (p[y + h] / FOND[y + h] - 1)) if y + h in p and y + h in FOND else None for h in (1, 3, 5)}} for y, p in sorted(fo.items())]
skriv('fondsverdi_treff', treff)

if __name__ == '__main__':
    k = [k for k in rad[0]]
    print(' | '.join(k))
    for r in rad: print(' | '.join('-' if r[x] is None else str(r[x]) for x in k))
    for h in (1, 3, 5):
        e = [t[f'avvik_pst_{h}_ar'] for t in treff if t[f'avvik_pst_{h}_ar'] is not None]
        print(f'Fondsverdi {h} år fram: {len(e)} årganger, {sum(x < 0 for x in e)} for lave, median {st.median(e):.0f} %')
    print()
    for r in rad2: print(' | '.join(str(x) for x in r.values()))
    print('\nKontroll mot departementets bruttotall:')
    for r in rad4: print(' | '.join(str(x) for x in r.values()))
    n22 = next(r for r in rad2 if r['kilde'] == 'NB 2022'); d = 10 - n22['folketrygd_anslag']   # NB 2022: "litt over 10 mrd. 2022-kroner" per år 2023-2030
    print('\nNB 2022 med folketrygd 10 i stedet for', n22['folketrygd_anslag'], {k: round(n22[k] - d, 1) + 0.0 for k in ('handlingsrom_anslag', 'etter_demografi_anslag')},
          'avvik uten korona/Ukraina', round(n22['handlingsrom_utfall_uten_korona_ukraina'] - n22['handlingsrom_anslag'], 1), '->', round(n22['handlingsrom_utfall_uten_korona_ukraina'] - n22['handlingsrom_anslag'] + d, 1))
    print('\nBro over pandemien, 2019-2027 i 2019-kroner:', {k: round(x, 1) for k, x in periode(2019, 2027).items()})
    print('Samme i 2027-kroner:', {k: round(x, 1) for k, x in periode(2019, 2027, 2027).items()})
    # Departementet regner veksten inn i det første året (2011-2019 = fra 2010 til 2019, jf. 12 mrd. i PM 2021 s. 185). 2023-2026 er da vekst fra 2022.
    u = periode(2022, 2026, 2021); uk = vekst27({y: UKR.get(y, 0) for y in D27}, 2022, 2026, 2021); rom = u['skatt'] + u['fond'] - u['folketrygd']
    print('PM 2021: anslag 4 mrd. 2021-kroner. Målt 2022-2026:', round(rom, 1), 'uten Ukraina:', round(rom - uk, 1), '| snitt 2023-2030 uten mer vekst etter 2026:', round(rom / 2, 1), round((rom - uk) / 2, 1))
    print('PM 2024s sammenligning, 2011-2019:', round(vekst(UND, 2011, 2019, 2024), 1))
    print()
    for r in rad3: print(' | '.join(str(x) for x in r.values()))
    u = periode(2013, 2025); dem = 5 * D27[2013] / D27[2024]   # demografi 5 mrd. 2024-kroner per år (PM 2024 tab. 7.1)
    print('PM 2013: anslag 5 mrd. Målt 2013-2025 etter demografi:', round(u['skatt'] + u['fond'] - u['folketrygd'] - dem, 1), 'uten Ukraina:', round(u['skatt'] + u['fond_rens'] - u['folketrygd'] - dem, 1),
          '| PM 2024s tall for 2011-2019 (22 - 5 mrd. 2024-kroner):', round(17 * D27[2013] / D27[2024], 1))
    # Hva rommet ble brukt til etter 2022: brutto rom (skatt før regelendringer + fond), 2021-kroner, samlet 2023-2026
    u = periode(2022, 2026, 2021); br = 4 * (u['skatt'] + u['fond'])
    print('Bruk av brutto rom 2023-2026, mrd. 2021-kroner:', round(br), {k: (round(4 * v), f'{400 * v / br:.0f} %') for k, v in {'folketrygd': u['folketrygd'], 'Ukraina': uk, 'skattelette': u['skatt'] - u['skatt_brutto']}.items()})
