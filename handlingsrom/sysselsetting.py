"""Har arbeid dekket hullet? Sysselsetting, timeverk per innbygger og uføretrygd mot det meldingene la til grunn.
Henter SSB-tabellene 13618, 09174, 06913 og 11714 og skriver data/sysselsetting.csv og data/timeverk_mot_melding.csv."""
import csv, itertools, json, urllib.request as u
def hent(tabell, valg):
    q = [{'code': k, 'selection': {'filter': 'item', 'values': v}} for k, v in valg.items()]
    b = json.dumps({'query': q, 'response': {'format': 'json-stat2'}}).encode()
    d = json.load(u.urlopen(u.Request(f'https://data.ssb.no/api/v0/no/table/{tabell}', b, {'Content-Type': 'application/json'}), timeout=60))
    kat = [list(d['dimension'][i]['category']['index']) for i in d['id']]
    return dict(zip(itertools.product(*kat), d['value']))
AR = range(2003, 2026); S = [str(a) for a in AR]
G = ['15-74', '20-64', '15-24', '25-54', '55-74']
n = hent('13618', {'ArbStyrkStatus': ['1'], 'Kjonn': ['0'], 'Alder': G, 'ContentsCode': ['Prosent', 'Personer'], 'Tid': [a for a in S if a >= '2009']})
h = hent('09174', {'NACE': ['nr23_6'], 'ContentsCode': ['Timeverk', 'Sysselsatte'], 'Tid': S})
p = hent('06913', {'Region': ['0'], 'ContentsCode': ['Folkemengde'], 'Tid': S + ['2026']})
uf = hent('11714', {'Kjonn': ['0'], 'Alder': ['18-67'], 'UtdNivaa': ['TOT'], 'ContentsCode': ['UforetygdPers', 'UforetrygdPros'], 'Tid': [a for a in S if a >= '2015']})
T = {}
with open('data/sysselsetting.csv', 'w', newline='') as fil:
    w = csv.writer(fil)
    w.writerow(['ar', 'timeverk_per_innbygger', 'timeverk_per_sysselsatt'] + ['sysselsatte_pst_' + g.replace('-', '_') for g in G] + ['uforetrygdede', 'uforetrygdede_pst'])
    for a in S:
        folk = (p['0', 'Folkemengde', a] + p['0', 'Folkemengde', str(int(a) + 1)]) / 2
        T[int(a)] = h['nr23_6', 'Timeverk', a] * 1e6 / folk
        r = [a, round(T[int(a)], 1), round(h['nr23_6', 'Timeverk', a] * 1e3 / h['nr23_6', 'Sysselsatte', a])] + [n.get(('1', '0', g, 'Prosent', a), '') for g in G] + [uf.get(('0', '18-67', 'TOT', k, a), '') for k in ('UforetygdPers', 'UforetrygdPros')]
        w.writerow(r); print(*r, sep='\t')
# Ventet årlig endring i timeverk per innbygger fram til 2060, fra vekstregnskapet i hver melding (PDF-side)
M = [(2004, 2003, -0.19, 88), (2009, 2007, -0.3, 132), (2013, 2012, -0.2, 43), (2017, 2016, -0.2, 121), (2021, 2020, -0.2, 74), (2024, 2024, -0.2, 100)]
with open('data/timeverk_mot_melding.csv', 'w', newline='') as fil:
    w = csv.writer(fil); w.writerow(['melding', 'startar', 'ventet_pst_per_ar_til_2060', 'faktisk_pst_per_ar_til_2025', 'endring_samlet_pst', 'pdfside'])
    for m, a, v, s in M:
        if a >= 2024: continue
        a0 = 2019 if m == 2021 else a  # 2020 er pandemiår
        r = [m, a0, v, round(((T[2025] / T[a0]) ** (1 / (2025 - a0)) - 1) * 100, 2), round((T[2025] / T[a0] - 1) * 100, 1), s]
        w.writerow(r); print(*r, sep='\t')
# Aldringen: 2009-andelene i tre aldersgrupper på befolkningen i 2025
B = {(g, a): n['1', '0', g, 'Personer', a] / n['1', '0', g, 'Prosent', a] for g in G[2:] for a in ('2009', '2025')}
print('15–74 år i 2025 med andelene fra 2009:', round(sum(n['1', '0', g, 'Prosent', '2009'] * B[g, '2025'] for g in G[2:]) / sum(B[g, '2025'] for g in G[2:]), 1))
