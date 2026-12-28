"""Forventet realavkastning på Oljefondet med Sverdrup-utvalgets byggeklosser (NOU 2022: 12, kap. 10 og vedlegg 5).

Forventet avkastning = realrente + risikopremie, vektet 70 % aksjer og 30 % obligasjoner (70/30 stat/selskap).
Aksjer er snittet av utvalgets sju modeller, regnet om fra premie til samlet realavkastning.
Dette er en etterligning med omtrentlige inndata, ikke utvalgets egen kjøring.
Skriver data/avkastning.csv. Kjør: python3 avkastning.py
"""
import csv, os
VEKT = dict(aksjer=.70, stat=.30*.70, selskap=.30*.30)
FOND = 22400  # mrd. kroner ved inngangen til 2027, NB 2027

def aksjer(rf, dp, ep, cape, konsensus=2.2):
    """rf = realrente, dp = utbytte/pris, ep = fortjeneste/pris, cape = syklisk justert pris/fortjeneste. Prosent."""
    m = [dp + rf,            # 1 utbytte, vekst = realrenten (eneste modell der renten slår inn)
         ep,                 # 2 fortjeneste/pris
         100 / cape,         # 3 syklisk justert fortjeneste/pris
         dp + 1.5,           # 4 utbytte + 1,5 prosent vekst
         .5 * ep + 1.5,      # 5 halve fortjenesten + 1,5 prosent vekst
         dp + konsensus,     # 6 som 4 med ventet vekst
         .5 * ep + konsensus]# 7 som 5 med ventet vekst
    return sum(m) / len(m)

def fond(a, s, k): return VEKT['aksjer']*a + VEKT['stat']*s + VEKT['selskap']*k

def forlop(rf, dp, ep, cape, kreditt, termin=0.):
    a, s, k = aksjer(rf, dp, ep, cape), rf + termin, rf + kreditt
    return a, s, k, fond(a, s, k)

if __name__ == '__main__':
    rader = []
    def ut(navn, a, s, k, f):
        rader.append([navn] + [f'{x:.2f}' for x in (a, s, k, f)]); print(f'{navn:58s} aksjer {a:4.2f} stat {s:5.2f} selskap {k:4.2f} fond {f:4.2f}')
    # Kontroll: verdiene avlest i figur 10.8, andre kvartal 2022. Skal gi «rundt 3».
    ut('2022, avlest i utvalgets figur 10.8', 3.8, 0.0, 2.0, fond(3.8, 0.0, 2.0))
    # Vektet realrente i dag: USA 2,87 (des. 2026). Andre land: avlest ved utgangen av 2025 (Ekspertrådet, fig. 2.17),
    # justert litt opp etter høyere nominelle renter i 2026. Landvektene er våre antakelser.
    rf = .5*2.87 + .3*1.2 + .1*0.5 + .1*2.1
    print(f'vektet realrente {rf:.2f}')
    ut('Des. 2026, midtanslag', *forlop(rf, 1.66, 100/19.52, 28.5, .96))
    ut('Des. 2026, lavt (som USA-prising, realrente 1,7)', *forlop(1.7, 1.45, 100/20.5, 33, .96))
    ut('Des. 2026, høyt (realrente 2,5, terminpremie 0,6)', *forlop(2.5, 1.8, 100/18.5, 27, 1.1, .6))
    b = forlop(rf, 1.66, 100/19.52, 28.5, .96)[3]; h = forlop(rf+1, 1.66, 100/19.52, 28.5, .96)[3]
    print(f'ett prosentpoeng høyere realrente, samme prising: +{h-b:.2f}')
    # Departementets egen oppskrift fra 2017: obligasjoner 0,5-1,0 (midt 0,75) og aksjepremie 3, 70 % aksjer.
    def dep(o, p=3.): return o + VEKT['aksjer']*p
    o = .7*rf + .3*(rf + .96)
    rader.append(['Departementets oppskrift 2017', f'{3.75:.2f}', '', '', f'{dep(.75):.2f}'])
    rader.append(['Samme oppskrift med dagens obligasjonsrente', f'{o+3:.2f}', '', '', f'{dep(o):.2f}'])
    print(f'departementet 2017: {dep(.75):.2f}; med dagens obligasjonsavkastning {o:.2f}: {dep(o):.2f}')
    a = aksjer(rf, 1.66, 100/19.52, 28.5); print(f'aksjepremie i midtanslaget over obligasjonene: {a-o:.2f}, over realrenten: {a-rf:.2f}')
    print(f'samme oppskrift med den lavere premien: {dep(o, a-o):.2f}')
    for p in (.25, .5, 1): print(f'{p} prosentpoeng = {FOND*p/100:.0f} mrd. i året, {FOND*p/100/8:.0f} per år over åtte år')
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'avkastning.csv'), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['beregning','aksjer','statsobligasjoner','selskapsobligasjoner','fondet']); w.writerows(rader)
