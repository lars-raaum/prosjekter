"""Realinntekt per innbygger: anslag i perspektivmeldingene mot utfall. Skriver data/realinntekt.csv."""
import csv
les = lambda f: list(csv.DictReader(open(f'data/{f}.csv')))
S = {int(r['ar']): r for r in les('ssb_inntekt')}
bef = lambda a: (float(S[a]['folketall_1jan']) + float(S[a + 1]['folketall_1jan'])) / 2 if a + 1 in S else None
def snitt(kol, a, b):
    k = 1.0
    for i in range(a + 1, b + 1): k *= 1 + float(S[i][kol]) / 100
    return 100 * ((k * bef(a) / bef(b)) ** (1 / (b - a)) - 1)
with open('data/realinntekt.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['melding', 'fra', 'ventet_disp', 'utfall_disp_2019', 'utfall_disp_2024', 'ventet_fastland', 'utfall_fastland_2025', 'ventet_niva_2060_2015kr'])
    N = {int(r['ar']): float(r['disp_realinntekt_2015kr_mrd']) / float(r['innbyggere']) * 1e6 for r in les('pm24_inntekt')}
    for r in les('pm_realinntekt'):
        a = int(r['fra']); d = float(r['disp']); x = float(r['fastland']) if r['fastland'] else None
        w.writerow([r['melding'], a, d, round(snitt('disp_realinntekt_vekst', a, 2019), 2) if a < 2019 else '', round(snitt('disp_realinntekt_vekst', a, 2024), 2) if a < 2024 else '', x or '',
                    round(snitt('bnp_fastland_vekst', a, 2025), 2) if a < 2025 else '', round(N[a] * (1 + d / 100) ** (2060 - a))])
