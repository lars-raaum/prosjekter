"""Hvor mye oljepengebruken har økt siden hvert varsel, målt til vedtatt budsjett for 2027.
Leser data/utfall.csv og data/varsler.csv og skriver data/oljepengebruk_siden_varsel.csv.
Vedtatt 2027 = regjeringens forslag (NB 2027, tab. 5.15) + 7 416 mill. i budsjettavtalen (Innst. 2 S (2026–2027), PDF-side 17)."""
import csv
U = {int(r['ar']): r for r in csv.DictReader(open('data/utfall.csv'))}
V = list(csv.DictReader(open('data/varsler.csv')))
f = lambda a, k: float(U[a][k] or 0)
VEDTATT = f(2027, 'strukturelt_underskudd') + 7.416
UKR = f(2027, 'ukraina_bevilgning')
rad = []
for v in V:
    a = int(v['argang'])
    n, d = f(a, 'strukturelt_underskudd'), f(a, 'budsjettdeflator_2027')
    r = n / d
    spes = (f(a, 'koronatiltak') + f(a, 'ukraina_bevilgning')) / d
    rad.append([a, v['varsel'], round(n, 1), round(VEDTATT - n, 1), round(VEDTATT / n, 1), round(r, 1), round(VEDTATT - r, 1), round(VEDTATT / r, 1),
                round(r - spes, 1), round(VEDTATT - UKR, 1), round((VEDTATT - UKR) / (r - spes), 1), U[a]['strukturelt_underskudd_pst_trend_bnp']])
with open('data/oljepengebruk_siden_varsel.csv', 'w', newline='') as fil:
    w = csv.writer(fil)
    w.writerow('argang,varsel,bruk_lopende,okning_lopende,ganger_lopende,bruk_faste2027,okning_faste2027,ganger_faste2027,bruk_faste_uten_korona_ukraina,vedtatt2027_uten_ukraina,ganger_faste_uten_korona_ukraina,pst_trend_bnp'.split(','))
    w.writerows(rad)
print(f'Vedtatt 2027: {VEDTATT:.1f} mrd. Uten Ukraina: {VEDTATT-UKR:.1f}. Andel av trend-BNP: {12.6*VEDTATT/f(2027,"strukturelt_underskudd"):.2f}')
for r in rad: print(*r, sep='\t')
