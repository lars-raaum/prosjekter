"""Offentlig og privat helse mot husholdningenes forbruk, og hva høyere standard på offentlige tjenester koster i kjøpekraft.
Henter SSB-tabellene 10812, 09189 og 06913 og skriver data/helse.csv og data/helse_kjopekraft.csv."""
import csv, itertools, json, urllib.request as u


def hent(tabell, valg):
    q = [{'code': k, 'selection': {'filter': 'item', 'values': v}} for k, v in valg.items()]
    b = json.dumps({'query': q, 'response': {'format': 'json-stat2'}}).encode()
    d = json.load(u.urlopen(u.Request(f'https://data.ssb.no/api/v0/no/table/{tabell}', b, {'Content-Type': 'application/json'}), timeout=60))
    kat = [list(d['dimension'][i]['category']['index']) for i in d['id']]
    return dict(zip(itertools.product(*kat), d['value']))


AR = range(1997, 2024)
S = [str(a) for a in AR]
KILDE = {'alt': 'HF.1-HF.4', 'offentlig': 'HF.1', 'husholdninger': 'HF.3'}
h = hent('10812', {'FinansKilde2': list(KILDE.values()), 'ContentsCode': ['Belop'], 'Tid': S})
k = hent('09189', {'Makrost': ['koh.nr61_'], 'ContentsCode': ['Priser', 'Faste'], 'Tid': S})
f = hent('06913', {'Region': ['0'], 'ContentsCode': ['Folkemengde'], 'Tid': S + ['2024']})
rader = []
for a in S:
    folk = (f['0', 'Folkemengde', a] + f['0', 'Folkemengde', str(int(a) + 1)]) / 2
    kons = k['koh.nr61_', 'Priser', a]
    pris = kons / k['koh.nr61_', 'Faste', a]  # prisindeks for husholdningenes forbruk
    b = {n: h[c, 'Belop', a] for n, c in KILDE.items()}
    kr = lambda x: round(x * 1e6 / pris / folk)
    rader.append([a, b['alt'], b['offentlig'], b['husholdninger'], round(100 * (1 - b['offentlig'] / b['alt']), 1), kr(b['offentlig']), kr(b['husholdninger']), kr(kons)])
with open('data/helse.csv', 'w', newline='') as fil:
    w = csv.writer(fil)
    w.writerow(['ar', 'helse_mill', 'offentlig_mill', 'husholdninger_mill', 'privat_andel_pst', 'offentlig_per_innb_faste', 'husholdninger_per_innb_faste', 'forbruk_per_innb_faste'])
    w.writerows(rader)

# Samme regnestykke som kjopekraft.py, men med hullet meldingene oppgir hvis standarden vokser som før
HOYT = {'PM 2021': (5.6, 10.4), 'PM 2024': (6.2, 13.8)}
with open('data/helse_kjopekraft.csv', 'w', newline='') as fil:
    w = csv.writer(fil)
    w.writerow(['melding', 'hull_referanse', 'hull_historisk_standard', 'kjopekraft_uten_skatt', 'med_skatt_referanse', 'med_skatt_historisk_standard'])
    andeler = {r['melding']: float(r['hush_andel_pst']) for r in csv.DictReader(open('data/kjopekraft.csv'))}
    for r in csv.DictReader(open('data/pm_realinntekt.csv')):
        if r['melding'] in HOYT:
            lav, hoy = HOYT[r['melding']]
            v, andel = (1 + float(r['fastland']) / 100) ** (2060 - int(r['fra'])), andeler[r['melding']]
            w.writerow([r['melding'], lav, hoy, round(v, 2), *(round(v * (1 - x / andel), 2) for x in (lav, hoy))])
