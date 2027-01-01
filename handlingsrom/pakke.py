"""Går velstandsvekst og sterkere velferd opp i 2060? Grovt overslag for tre ambisjoner for velferden.
Skriver data/pakke_2060.csv. Tallene er prosentenheter av fastlandsøkonomien, unntatt vekst og økning i husholdningenes realinntekt."""
import csv

HULL = {0.1: 6.2, 0.6: 13.8}          # PM 2024 s. 143 og 144: hullet ved 0,1 og 0,6 prosent årlig vekst i bemanning per bruker
hull = lambda s: HULL[0.1] + (HULL[0.6] - HULL[0.1]) * (s - 0.1) / 0.5   # rett linje mellom de to
ARBEID, EFFEKT, FOND = 5.1, 3.2, 2.2  # PM 2024 s. 147 og 150; data/pm24_avkastning35.csv
UTEN, MED = 1.0, 0.2                  # svar på spørsmål 2558: vekst i realinntekt uten skatteøkning, og når skatt dekker 13,8 (avrundet)
vekst = lambda skatt: UTEN - (UTEN - MED) * skatt / HULL[0.6]
with open('data/pakke_2060.csv', 'w') as f:
    w = csv.writer(f, lineterminator='\n')
    w.writerow(['bemanning_per_bruker', 'hull', 'andel_av_grepene', 'uttak_fond', 'rest_til_skatt', 'vekst_realinntekt', 'okning_til_2060_pst'])
    for s in (0.1, 0.4, 0.6):
        for andel in (0, 0.5, 1):
            for uttak, fond in ((3, 0), (3.5, FOND)):
                rest = max(0, hull(s) - andel * (ARBEID + EFFEKT) - fond)
                r = [s, round(hull(s), 1), andel, uttak, round(rest, 1), round(vekst(rest), 2), round(((1 + vekst(rest) / 100) ** 36 - 1) * 100)]
                w.writerow(r); print(*r)
