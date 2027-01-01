"""Går velstandsvekst og sterkere velferd opp i 2060? Grovt overslag for tre ambisjoner for velferden.
Skriver data/pakke_2060.csv. Tallene er prosentenheter av fastlandsøkonomien, unntatt vekst og økning i husholdningenes realinntekt."""
import csv

HULL = {0.1: 6.2, 0.6: 13.8}          # PM 2024 s. 143 og 144: hullet ved 0,1 og 0,6 prosent årlig vekst i bemanning per bruker
hull = lambda s: HULL[0.1] + (HULL[0.6] - HULL[0.1]) * (s - 0.1) / 0.5   # rett linje mellom de to
ARBEID, INNKJOP, FOND = 5.1, 1.0, 2.2  # PM 2024 s. 147 og 150; data/pm24_avkastning35.csv
# Meldingens effektivisering gir 3,2, men 2,2 av det kommer av færre ansatte. De pengene kan ikke også betale for flere ansatte,
# så bare delen for innkjøp og investeringer (1,0) er med.
UTEN, MED = 1.0, 0.2                  # svar på spørsmål 2558: vekst i realinntekt uten skatteøkning, og når skatt dekker 13,8 (avrundet)
vekst = lambda skatt: UTEN - (UTEN - MED) * skatt / HULL[0.6]
with open('data/pakke_2060.csv', 'w') as f:
    w = csv.writer(f, lineterminator='\n')
    w.writerow(['bemanning_per_bruker', 'hull', 'andel_av_grepene', 'uttak_fond', 'rest_til_skatt', 'vekst_realinntekt', 'okning_til_2060_pst'])
    for s in (0.1, 0.4, 0.6):
        for andel in (0, 0.5, 1):
            for uttak, fond in ((3, 0), (3.5, FOND)):
                rest = max(0, hull(s) - andel * (ARBEID + INNKJOP) - fond)
                r = [s, round(hull(s), 1), andel, uttak, round(rest, 1), round(vekst(rest), 2), round(((1 + vekst(rest) / 100) ** 36 - 1) * 100)]
                w.writerow(r); print(*r)

# Hvor mange ansatte har vi råd til i 2060 per 100 i dag, for like mange brukere? Rett linje også under 0,1 prosent.
ansatte = lambda s: round(100 * (1 + s / 100) ** 36)
takt = lambda h: 0.1 + (h - HULL[0.1]) * 0.5 / (HULL[0.6] - HULL[0.1])  # bemanningstakten som gir et hull på h
with open('data/pakke_ansatte.csv', 'w') as f:
    w = csv.writer(f, lineterminator='\n')
    w.writerow(['tilfelle', 'vekst_i_bemanning_per_bruker', 'ansatte_2060'])
    for navn, s in (('Som 1993-2020', 0.6), ('Som 2010-2019', 0.4), ('Perspektivmeldingen 2024', 0.1),
                    ('Rad til uten skatt og fond, grepene lykkes halvveis', takt((ARBEID + INNKJOP) / 2)), ('Rad til uten skatt og fond, grepene lykkes helt', takt(ARBEID + INNKJOP))):
        w.writerow([navn, round(s, 2), ansatte(s)]); print(navn, round(s, 2), ansatte(s))
