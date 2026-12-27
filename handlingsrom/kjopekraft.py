"""Hva blir igjen av ventet inntektsvekst i 2060 hvis hele inndekningsbehovet dekkes med skatt på husholdningene?
Forutsetter at inntekten per innbygger følger ventet fastlands-BNP (eller landets realinntekt), og at husholdningenes
andel av fastlands-BNP er som i startåret. Skriver data/kjopekraft.csv."""
import csv, math
les = lambda f: list(csv.DictReader(open(f'data/{f}.csv')))
H = {int(r['ar']): float(r['disponibel_inntekt_mrd']) for r in les('ssb_husholdninger')}
B = {int(r['ar']): float(r['bnp_fastland_mrd']) for r in les('bnp_fastland')}
HULL = {'PM 2004': 8, 'PM 2009': 3.25, 'PM 2013': 6, 'PM 2017': 5.3, 'PM 2021': 5.6, 'PM 2024': 6.2}
with open('data/kjopekraft.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['melding', 'fra', 'hull_2060', 'hush_andel_pst', 'uten_skatt', 'med_skatt', 'uten_skatt_realinntekt', 'med_skatt_realinntekt', 'ar_vekst'])
    for r in les('pm_realinntekt'):
        a, m = int(r['fra']), r['melding']; h = 100 * H[a] / B[a]; k = 1 - HULL[m] / h; v, d = (1 + float(r[q]) / 100 for q in ('fastland', 'disp')); n = 2060 - a
        w.writerow([m, a, HULL[m], round(h, 1), round(v ** n, 2), round(v ** n * k, 2), round(d ** n, 2), round(d ** n * k, 2), round(-math.log(k) / math.log(v), 1)])
