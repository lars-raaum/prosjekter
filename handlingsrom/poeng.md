# Tolv poeng om handlingsrommet

## Slik er dette laget

- **Lars** ba om separate, faktabaserte poeng i stedet for én fortelling. **KI (Claude)** valgte ut og skrev poengene fra det kontrollerte materialet. Hovedpåstandene i poeng 6 og 7 er Lars sine, og KI har prøvd dem mot kildene. Poeng 11 bygger på Lars sin påstand om at produktiviteten i det offentlige er nøkkelen. Poeng 12 bygger på Lars sitt premiss om at folk må få bedre råd og velferden følge med.
- Hvert poeng kan leses og brukes alene. Rekkefølgen i 1–9 er *vår vurdering* av hvor godt de står seg.
- **Uavhengig faktasjekk (28. desember 2026):** En kontrollør (KI) som ikke hadde skrevet teksten, sjekket rundt 80 påstander mot kildene. 59 var bekreftet, 16 upresise, 1 feil og 4 ikke kontrollert. Feilen og de upresise er rettet. Den ene feilen gjaldt poeng 2, der 47 og 29 milliarder er rettet til 39 og 25. Rettelsene er ikke sjekket på nytt. Ikke kontrollert: tallene for skattelettelser i 2024–2026 i poeng 2 og deler av tallgrunnlaget for årsakene i poeng 1.
- **Uavhengig faktasjekk av poeng 6, 7, 10, 11 og 12 (1. januar 2027):** To kontrollører (KI) sjekket 119 påstander. 75 var bekreftet, 31 upresise, 5 feil og 8 ikke åpnet. Feilene og de viktigste upresise er rettet, men rettelsene er ikke sjekket på nytt. Den største feilen var en dobbelttelling i poeng 12, der 99 og 109 er rettet til 96 og 103. Seks av de åtte gjelder svar på budsjettspørsmål i poeng 10. De ble lest i fulltekst 26. desember 2026, og utdragene i [data/budsjettsporsmal.csv](data/budsjettsporsmal.csv) stemmer med teksten. De to siste er dagens rentetall i poeng 7, som fortsatt må kontrolleres. Hver påstand står i [data/faktasjekk_poeng_6_12.csv](data/faktasjekk_poeng_6_12.csv), slik teksten var før rettelsene.
- «Rommet» er veksten per år i skatt og oljepenger når folketrygden er betalt. Der også utgifter til en eldre befolkning eller forsvar er trukket fra, står det.

## 1. De fem første meldingene undervurderte alle Oljefondet

| Melding | Fondet i 2025 |
|---|---|
| 2004 | 173 |
| 2009 | 248 |
| 2013 | 220 |
| 2017 | 280 |
| 2021 | 329 |
| **Faktisk** | **479** |

*Prosent av fastlandsøkonomien (vår beregning, [data/pm_fondsavvik.csv](data/pm_fondsavvik.csv)).*

Den største enkeltårsaken var olje- og gassinntekter i 2004, 2017 og 2021, og børsen i 2009 og 2013. I 2017 og 2021 betydde børs, krone og for lavt startpunkt til sammen omtrent like mye som olje og gass.

**Forbehold:** Periodene overlapper, så det er ikke fem uavhengige bom. Tallene for 2004, 2017 og 2021 er regnet ut fra meldingenes bane for oljepengebruk, med en usikkerhet på rundt 5. Utslaget avhenger av sluttåret. Meldingen fra 2024 er for ny til å måles.

## 2. Rommet skulle vokse med 4 milliarder i året. Så langt er det 39

Meldingen fra 2021 ventet 4 milliarder i året fram til 2030 ([Finansdepartementet 2021, PM 2021, s. 185](https://www.regjeringen.no/contentassets/91bdfca9231d45408e8107a703fee790/no/pdfs/stm202020210014000dddpdfs.pdf#page=185)). Med utgiftene til en eldre befolkning trukket fra var det null. For 2023–2026 ligger det an til rundt 39 milliarder i året i samme kroner, og 25 uten støtten til Ukraina (vår beregning, [data/utfall.csv](data/utfall.csv)). Vokser ikke rommet mer etter 2026, blir snittet for hele perioden likevel rundt 20, eller 12 uten Ukraina.

**Forbehold:** Krigen og gassprisene kunne ingen forutse. 39 kan sammenlignes med 4, ikke med null. Det gjelder fire av åtte år, og 2026 er et anslag.

## 3. Varselet om mindre rom har stått i hvert budsjett siden 2017

Minst 19 av 27 nasjonalbudsjetter fra 2001 til 2027 sier at rommet er lite eller blir mindre. De siste elleve gjør det alle sammen (vår gjennomgang, [data/varsler.csv](data/varsler.csv)). Høsten 2010 lå hoveddelen av innfasingen av oljepenger «bak oss» ([Finansdepartementet 2010, NB 2011, s. 10](https://kudos.dfo.no/dokument/464c04c0-c68d-46c1-a369-24538a2fb117/filer/442e72cf-a61a-4cb5-8d6b-e2b026f20df6.pdf#page=10)). Bruken har siden økt fra 4,2 prosent av fastlandsøkonomien i 2011 til 12,7 prosent i 2026 ([Finansdepartementet 2026, NB 2027, s. 179](https://kudos.dfo.no/dokument/a2ec6469-27ca-4e9a-8be3-66620699936c/filer/a2ec646a-70ed-4fb2-a464-766929a981b2.pdf#page=179)).

![Varslene mot faktisk oljepengebruk](figur-varsler.png)

**Forbehold:** Noen varsler traff på kort sikt, blant annet i årene etter 2004. Budsjettet for 2025 varsler mindre rom på 2030-tallet, men sier også at det er plass til noe mer oljepenger de nærmeste årene ([Finansdepartementet 2024, NB 2025, s. 52](https://kudos.dfo.no/dokument/46b76f8b-327a-448c-a201-aae58d43f210/filer/3949cae3-4d9f-41aa-a12d-68bdb2d2634e.pdf#page=52)). Tallet for 2026 er et anslag.

## 4. Nulltallet ble brukt i en tolvårig transportplan

Transportplanen fra mars 2024 viser til at rommet for andre formål «ble beregnet til null» ([Samferdselsdepartementet 2024, Meld. St. 14 (2023–2024), PDF-side 18](https://www.regjeringen.no/contentassets/aaee20cf5a9e468ea97fd51638c42407/no/pdfs/stm202320240014000dddpdfs.pdf#page=18)). Da var tallet tre år gammelt. Under fem måneder senere kom en ny melding. Etter eldreregningen, men før forsvar, som i 2021, var null blitt til 19 milliarder i året for 2025–2029 og 11 for hele 2025–2033. Da var også en ny krisebuffer trukket fra ([Finansdepartementet 2024, PM 2024, s. 140](https://www.regjeringen.no/contentassets/7400c9d08a5543b8912fbf700f3344fd/no/pdfs/stm202320240031000dddpdfs.pdf#page=140)). Helsepersonellkommisjonen bygde på samme kilde og skrev at nye satsinger krever «tilsvarende kutt i andre poster» ([Helsepersonellkommisjonen 2023, NOU 2023: 4, PDF-side 50](https://www.regjeringen.no/contentassets/337fef958f2148bebd326f0749a1213d/no/pdfs/nou202320230004000dddpdfs.pdf#page=50)).

**Forbehold:** Med den nye forsvarsplanen trukket fra er tallene 11 og 3, og rommet krymper med 4 milliarder i året i 2030–2033. Vi kan ikke vise at noe ble kuttet på grunn av nulltallet. Transportplanen fikk omtrent samme ramme som før ([Samferdselsdepartementet 2024, Meld. St. 14 (2023–2024), PDF-side 12](https://www.regjeringen.no/contentassets/aaee20cf5a9e468ea97fd51638c42407/no/pdfs/stm202320240014000dddpdfs.pdf#page=12)).

## 5. Ti prosent mer eller mindre i fondet flytter rommet med 20 milliarder i året

Høsten 2026 melder departementet at det mangler 8 milliarder i året for 2028–2030, etter eldreregningen og forsvaret ([Finansdepartementet 2026, NB 2027, s. 33](https://kudos.dfo.no/dokument/a2ec6469-27ca-4e9a-8be3-66620699936c/filer/a2ec646a-70ed-4fb2-a464-766929a981b2.pdf#page=33)). Blir fondet 10 prosent større enn ventet, er minus 8 blitt til rundt pluss 12. Blir det 10 prosent mindre, er det minus 28 (vår beregning). Fondet kan svinge med opp mot 10 prosent i to av tre år ([Finansdepartementet 2021, PM 2021, s. 181](https://www.regjeringen.no/contentassets/91bdfca9231d45408e8107a703fee790/no/pdfs/stm202020210014000dddpdfs.pdf#page=181)).

**Forbehold:** Regnestykket krever at endringen i fondet varer, og at den fases inn i løpet av de tre årene. Det gir 60 milliarder mer eller mindre i 2030, ikke 20 nye hvert år for alltid. Og det går begge veier. Usikkerheten er et argument for å vise et spenn, ikke for å bruke mer.

## 6. Krisebufferen har ikke vært nødvendig ennå. Den må begrunnes som forsikring

Regelen er 3 prosent, men departementet sikter mot 2,7 i normale tider ([Finansdepartementet 2023, NB 2024, s. 61](https://kudos.dfo.no/dokument/c2bdf38d-cb42-4abc-9efa-d8f3f604e6e8/filer/6e9ada0c-c20d-4dae-b9b9-f83e951daf91.pdf#page=61)). Forskjellen er 67 milliarder i året med dagens fond (vår beregning). Den skal hindre at vi bruker for mye over tid. Det har vi ikke gjort. Uttaket var i snitt 3,5 prosent i 2001–2017, da regelen var 4, og 2,8 i 2018–2025, da den var 3 (vår beregning, [data/utfall.csv](data/utfall.csv)). Pandemien er med. SSB-økonomen Olav Slettebø, som skriver på egne vegne, sier det samme: «Det har ikke vært noe merforbruk av fondsmidler over tid» ([Slettebø 2025, Samfunnsøkonomen nr. 5](https://www.samfunnsokonomen.no/nyheter/5200-milliarder-opp-i-royk/)).

Det beste argumentet er forsikring mot at fondet faller. Den er ikke prøvd ennå. Fondet tapte 24 prosent av kjøpekraften i 2008 ([data/realavkastning.csv](data/realavkastning.csv)), men vokste likevel i kroner. Olje- og gassinntekter på 20 prosent av fondet og svakere krone dekket tapet. I 2025 var inntektene bare 3 prosent av fondet, og 1–2 prosent var igjen etter uttaket (vår beregning fra [Finansdepartementet 2026, NB 2027, s. 177](https://kudos.dfo.no/dokument/a2ec6469-27ca-4e9a-8be3-66620699936c/filer/a2ec646a-70ed-4fb2-a464-766929a981b2.pdf#page=177) og [data/fondsstrommer.csv](data/fondsstrommer.csv)). Departementet skriver selv at politikken ikke har måttet tilpasse seg «et stort fondsfall» ([Finansdepartementet 2025, arbeidsnotat 2025/2, PDF-side 14](https://www.regjeringen.no/contentassets/4555aa40fc5247de9473e99a5452fdfd/arbeidsnotat_2025_2.pdf#page=14)).

**Men bufferen er ikke regnet ut som en forsikring.** Bare rundt en tredel av den skyldes at det er vanskelig å kutte når fondet faller ([Finansdepartementet 2025, arbeidsnotat 2025/2, PDF-side 19](https://www.regjeringen.no/contentassets/4555aa40fc5247de9473e99a5452fdfd/arbeidsnotat_2025_2.pdf#page=19)). Den dekker et fall på 10 prosent: 2,7 kroner er 3 prosent av 90. Faller fondet 20 prosent, må uttaket fortsatt ned 67 milliarder i året, mot 134 uten buffer. Da er hele bufferen brukt opp (vår beregning).

**Forbehold:** Uttaket var over regelen i 2002–2005, 2020 og 2021. At en forsikring ikke er brukt, viser heller ikke at den er unødvendig. Slettebø bygger på samme tall som oss, så det er ikke en uavhengig bekreftelse.

## 7. Metoden som satte handlingsregelen ned, peker nå oppover

I 2017 la departementet sammen to tall: hva obligasjoner ventes å gi, og hva aksjer ventes å gi i tillegg ([Finansdepartementet 2017, Meld. St. 26 (2016–2017), s. 42](https://www.regjeringen.no/contentassets/114c28f5daba461e95ed0f2ec42ebb47/no/pdfs/stm201620170026000dddpdfs.pdf#page=42)). Samme regnestykke med dagens renter gir mer:

| Prosent | 2017 | Nå (vår beregning) |
|---|---|---|
| Obligasjoner | 0,5–1,0 | 1,1–2,3 |
| Tillegg for aksjer: 3 × 70 prosent av fondet | 2,1 | 2,1 |
| **Fondet** | **2,6–3,1** | **3,2–4,4** |

*Departementet rundet av til «om lag 3» i 2017. Leddene er departementets, summen er vår beregning ([Finansdepartementet 2017, Meld. St. 26 (2016–2017), s. 43](https://www.regjeringen.no/contentassets/114c28f5daba461e95ed0f2ec42ebb47/no/pdfs/stm201620170026000dddpdfs.pdf#page=43)). Det laveste nå er den langsiktige realrenten som følger av den amerikanske sentralbankens anslag ([St. Louis Fed 2026](https://www.stlouisfed.org/on-the-economy/2026/may/comparing-fomc-estimate-r-star-alternative-estimates)). Det høyeste er markedsrentene, se [svar-notater.md, punkt 13](svar-notater.md).*

Den viktigste grunnen til nedjusteringen var at rentene hadde falt markert over flere år ([Sverdrup-utvalget 2022, NOU 2022: 12, PDF-side 211](https://www.regjeringen.no/contentassets/64bb4d38fdfb4d3c99e7a35b234f2fa2/no/pdfs/nou202220220012000dddpdfs.pdf#page=211)) ([Finansdepartementet 2017, PM 2017, s. 212](https://kudos.dfo.no/dokument/134b2895-febc-464f-9e43-9f84d6328393/filer/cae115e8-a67c-4e97-8a92-c686330f83ce.pdf#page=212)). Siden har realrentene steget kraftig, i flere land med opp mot 3 prosentenheter fra bunnen ([Ekspertrådet 2026, s. 30](https://kudos.dfo.no/dokument/61ad1de4-a1ab-44f4-9f57-d4ede2416c13/filer/f0fcb71a-e693-4886-869c-7497c57da28a.pdf#page=30)). I departementets modell fra 2025 er obligasjonene likevel satt til 0,8 prosent ([Finansdepartementet 2025, arbeidsnotat 2025/2, PDF-side 29](https://www.regjeringen.no/contentassets/4555aa40fc5247de9473e99a5452fdfd/arbeidsnotat_2025_2.pdf#page=29)), og 3 prosent står i budsjettet for 2027 ([Finansdepartementet 2026, NB 2027, s. 42](https://kudos.dfo.no/dokument/a2ec6469-27ca-4e9a-8be3-66620699936c/filer/a2ec646a-70ed-4fb2-a464-766929a981b2.pdf#page=42)). Et halvt prosentpoeng er 112 milliarder i året (vår beregning).

**Forbehold:** Retningen er sikrere enn tallet. Det laveste tallet gir bare litt over 3, og det bygger på en kort amerikansk styringsrente. Oppgangen hviler derfor mest på markedsrentene. Departementet skrev i 2017 at anslaget ikke skal justeres løpende etter markedet ([Finansdepartementet 2017, Meld. St. 26 (2016–2017), s. 42](https://www.regjeringen.no/contentassets/114c28f5daba461e95ed0f2ec42ebb47/no/pdfs/stm201620170026000dddpdfs.pdf#page=42)). Aksjene er dyre, og tillegget kan være lavere enn 3. Sverdrup-utvalgets modell tar hensyn til det og gir omtrent 3,5, med et spenn på 3,2–4,0 (vår foreløpige beregning med metoden i [NOU 2022: 12](https://www.regjeringen.no/contentassets/64bb4d38fdfb4d3c99e7a35b234f2fa2/no/pdfs/nou202220220012000dddpdfs.pdf)). Dagens rentetall er hentet fra søketreff og må kontrolleres.

## 8. Forsvaret trekkes nå fra før rommet regnes ut, og Ukraina-støtten holdes fast

I 2021 var forsvarsplanen en av flere ambisjoner som måtte få plass ([Finansdepartementet 2021, PM 2021, s. 186](https://www.regjeringen.no/contentassets/91bdfca9231d45408e8107a703fee790/no/pdfs/stm202020210014000dddpdfs.pdf#page=186)). I 2024 var den «innarbeidet i referanseforløpet» ([Finansdepartementet 2024, PM 2024, s. 140](https://www.regjeringen.no/contentassets/7400c9d08a5543b8912fbf700f3344fd/no/pdfs/stm202320240031000dddpdfs.pdf#page=140)). Høsten 2026 er den trukket fra før departementet kommer til minus 8 ([Finansdepartementet 2026, NB 2027, s. 33](https://kudos.dfo.no/dokument/a2ec6469-27ca-4e9a-8be3-66620699936c/filer/a2ec646a-70ed-4fb2-a464-766929a981b2.pdf#page=33)). Støtten til Ukraina er «teknisk» ført videre med 85 milliarder i året ut 2030 ([Finansdepartementet 2026, Prop. 1 S Statsbudsjettet 2027, s. 71](https://www.regjeringen.no/contentassets/a3f3b731f8fe42408c1eedb031003a98/no/pdfs/prp202620270001guldddpdfs.pdf#page=71)). Året før regnet departementet med 35 milliarder, og da var rommet 3–7 milliarder i året. Det er særlig denne endringen som ga minus 8 ([Finansdepartementet 2026, NB 2027, s. 46](https://kudos.dfo.no/dokument/a2ec6469-27ca-4e9a-8be3-66620699936c/filer/a2ec646a-70ed-4fb2-a464-766929a981b2.pdf#page=46)).

**Forbehold:** Begge deler kan være riktige valg, og alt står åpent i dokumentene. Poenget er at de ikke lenger veies mot andre formål i regnestykket.

## 9. Forutsetningen om velferden slår hardest ut i meldingens egne beregninger

Bemanningen per bruker i offentlige tjenester er forutsatt å vokse med 0,1 prosent i året. Fra 1993 til 2020 vokste den med 0,6, og fra 2010 til 2019 med 0,4 ([Finansdepartementet 2024, PM 2024, s. 173](https://www.regjeringen.no/contentassets/7400c9d08a5543b8912fbf700f3344fd/no/pdfs/stm202320240031000dddpdfs.pdf#page=173)). Med takten fra 1993–2020 blir hullet i 2060 på 13,8 prosent av fastlandsøkonomien ([Finansdepartementet 2024, PM 2024, s. 144](https://www.regjeringen.no/contentassets/7400c9d08a5543b8912fbf700f3344fd/no/pdfs/stm202320240031000dddpdfs.pdf#page=144)), ikke 6,2 ([Finansdepartementet 2024, PM 2024, s. 143](https://www.regjeringen.no/contentassets/7400c9d08a5543b8912fbf700f3344fd/no/pdfs/stm202320240031000dddpdfs.pdf#page=143)). Et 30 prosent mindre oljefond øker hullet med 2,7 prosentpoeng ([Finansdepartementet 2024, PM 2024, s. 145](https://www.regjeringen.no/contentassets/7400c9d08a5543b8912fbf700f3344fd/no/pdfs/stm202320240031000dddpdfs.pdf#page=145)).

Meldingen kaller selv utviklingen «et markert brudd med utviklingen de siste 40 årene», i kapittelet om ulikhet ([Finansdepartementet 2024, PM 2024, s. 133](https://www.regjeringen.no/contentassets/7400c9d08a5543b8912fbf700f3344fd/no/pdfs/stm202320240031000dddpdfs.pdf#page=133)). Husholdningenes inntekter kan vokse med rundt 43 prosent per innbygger til 2060 uten økt skatt. Dekker skatten hullet på 6,2, blir det rundt 24. Skal velferden også vokse i gammel takt, blir det rundt 7 (vår beregning fra [Finansministeren 2024, svar på spørsmål 2558](https://www.stortinget.no/no/Saker-og-publikasjoner/Sporsmal/Skriftlige-sporsmal-og-svar/Skriftlig-sporsmal/?qnid=95647)). Valget står altså mellom privat og felles velstand.

**Forbehold:** 0,1 er en forutsetning, ikke et vedtak. Alternativene i meldingen er ulikt store, og ikke alle forutsetninger er prøvd. Hullet på 6,2 er senere justert til 5,8 ([Finansdepartementet 2026, NB 2027, s. 46](https://kudos.dfo.no/dokument/a2ec6469-27ca-4e9a-8be3-66620699936c/filer/a2ec646a-70ed-4fb2-a464-766929a981b2.pdf#page=46)). Tjenestene kan også bli bedre med mer effektiv drift. Alle forutsetningene er vurdert i [pm24-forutsetninger.md](pm24-forutsetninger.md).

## 10. I 2014–2021 gikk en tredel av rommet før folketrygden til det oljepengene skulle brukes til

I 2001 ville Stortinget at pengene skulle gå til infrastruktur, kunnskap og skattelettelser som gir vekst ([Finansdepartementet 2020, NB 2021, s. 57](https://kudos.dfo.no/dokument/acc500ab-ebb2-41bd-b957-6f17fa25de2e/filer/bc2d3b3a-af22-4c41-9362-c0e26f82d105.pdf#page=57)). Høsten 2020 stilte Arbeiderpartiet åtte budsjettspørsmål om rommet i 2014–2021. Før folketrygden er trukket fra, var det på om lag 280 milliarder kroner til sammen, eller 35 i året ([Finansministeren 2020, svar på spørsmål 1167](https://www.regjeringen.no/no/statsbudsjett/2021/statsbudsjettet-2021-svar-pa-budsjettsporsmal/id2765700/?expand=2781683)). Slik ble det brukt:

| Formål | Andel | Mrd. kroner |
|---|---|---|
| Folketrygden | 25 % | 70 |
| Kommunene | 21 % | 59 |
| Kunnskap | 11,6 % | 32 |
| Samferdsel | 11,5 % | 32 |
| Skattelettelser | vel 10 % | 29,5 |

*Andelene er fra [Finansdepartementet 2020, NB 2021, s. 57](https://kudos.dfo.no/dokument/acc500ab-ebb2-41bd-b957-6f17fa25de2e/filer/bc2d3b3a-af22-4c41-9362-c0e26f82d105.pdf#page=57) og skattebeløpet fra ([Finansministeren 2020, svar på spørsmål 1173](https://www.regjeringen.no/no/statsbudsjett/2021/statsbudsjettet-2021-svar-pa-budsjettsporsmal/id2765700/?expand=2775004)). De andre beløpene er vår beregning, i 2021-kroner.*

Kunnskap, samferdsel og skattelettelser tok altså rundt 33 prosent. Kommunene fikk 21 prosent, mot 38 i 2006–2013 ([Finansministeren 2020, svar på spørsmål 1169](https://www.regjeringen.no/no/statsbudsjett/2021/statsbudsjettet-2021-svar-pa-budsjettsporsmal/id2765700/?expand=2777688)). Kunnskap og samferdsel økte i samme periode fra 8 og 10 prosent til knapt 12 hver ([Finansdepartementet 2021, NB 2022, s. 62](https://kudos.dfo.no/dokument/84b7e4cd-4a2c-40cf-a948-78a0baa15492/filer/252f5201-56e9-44c8-82d3-88cbe5bac16e.pdf#page=62)).

Regnestykket ble sist oppdatert høsten 2021, for 2014–2022. Da var folketrygdens andel 26 prosent og kommunenes 17, mens kunnskap, samferdsel og skattelettelser fortsatt fikk rundt en tredel ([Finansdepartementet 2021, NB 2022, s. 62](https://kudos.dfo.no/dokument/84b7e4cd-4a2c-40cf-a948-78a0baa15492/filer/252f5201-56e9-44c8-82d3-88cbe5bac16e.pdf#page=62)) ([Finansdepartementet 2021, NB 2022, s. 64](https://kudos.dfo.no/dokument/84b7e4cd-4a2c-40cf-a948-78a0baa15492/filer/252f5201-56e9-44c8-82d3-88cbe5bac16e.pdf#page=64)). Høyre har spurt til hvert statsbudsjett siden, og departementet viser til beregningen fra høsten 2021, senest for 2027 ([Finansministeren 2026, svar på spørsmål 13](https://www.regjeringen.no/no/statsbudsjett/2027/svar-pa-budsjettsporsmal/id3173018/?expand=3187438)). Av rommet i 2023–2026 har støtten til Ukraina tatt rundt 29 prosent og folketrygden rundt en femdel. Skattene er samlet omtrent uendret eller satt litt opp, avhengig av regnemåten (vår beregning, [data/utfall.csv](data/utfall.csv), der 2026 er et anslag, og svar 13 over).

**Forbehold:** Postene overlapper, for kommunenes kunnskap og samferdsel er med to steder. Kommunene kan derfor ikke legges sammen med kunnskap og samferdsel. Minst 20 prosent er ikke fordelt på formål. Formålene er vidt definert, og departementet har ikke vurdert om pengene faktisk ga vekst ([Finansdepartementet 2020, NB 2021, s. 59](https://kudos.dfo.no/dokument/acc500ab-ebb2-41bd-b957-6f17fa25de2e/filer/bc2d3b3a-af22-4c41-9362-c0e26f82d105.pdf#page=59)).

## 11. En del av effektiviseringen i det offentlige kan halvere hullet. Meldingens hovedbane bruker alt på bedre tjenester

Hovedbanen i meldingen fra 2024 regner med at produktiviteten i det offentlige øker 0,6 prosent i året ([Finansdepartementet 2024, PM 2024, s. 150](https://www.regjeringen.no/contentassets/7400c9d08a5543b8912fbf700f3344fd/no/pdfs/stm202320240031000dddpdfs.pdf#page=150)). Hele gevinsten går til høyere standard på tjenestene. Ingenting går til å fylle hullet i 2060 ([Finansdepartementet 2024, PM 2024, s. 150](https://www.regjeringen.no/contentassets/7400c9d08a5543b8912fbf700f3344fd/no/pdfs/stm202320240031000dddpdfs.pdf#page=150)). 2021-meldingen gjorde det samme, og skrev at den «i noen grad» kunne overvurdere ressursene som må til for å føre tjenestene videre ([Finansdepartementet 2021, PM 2021, s. 190](https://www.regjeringen.no/contentassets/91bdfca9231d45408e8107a703fee790/no/pdfs/stm202020210014000dddpdfs.pdf#page=190)).

Vokser ressursbruken ¼ prosentenhet mindre i året enn i hovedbanen, krymper hullet fra 6,2 til rundt 3 prosent av fastlandsøkonomien:

| Hva som vokser mindre | Mindre hull i 2060 |
|---|---|
| Ansatte | 2,2 |
| Innkjøp og investeringer | 1,0 |
| **Til sammen** | **3,2** |

*Prosentenheter av fastlandsøkonomien ([Finansdepartementet 2024, PM 2024, s. 150](https://www.regjeringen.no/contentassets/7400c9d08a5543b8912fbf700f3344fd/no/pdfs/stm202320240031000dddpdfs.pdf#page=150)).*

Høyere produktivitet i privat sektor hjelper langt mindre. Skatteinntektene øker, men det gjør også lønningene i det offentlige og trygdene ([Finansdepartementet 2024, PM 2024, s. 149](https://www.regjeringen.no/contentassets/7400c9d08a5543b8912fbf700f3344fd/no/pdfs/stm202320240031000dddpdfs.pdf#page=149)).

*Vår vurdering:* Det avgjørende er hva gevinsten brukes til. Den kan gi bedre tjenester, et mindre hull eller litt av begge. Det er et politisk valg.

**Forbehold:**

- **Arbeid betyr minst like mye.** Meldingens sju grep for høyere sysselsetting gir til sammen 5,1, noe mindre når de overlapper ([Finansdepartementet 2024, PM 2024, s. 147](https://www.regjeringen.no/contentassets/7400c9d08a5543b8912fbf700f3344fd/no/pdfs/stm202320240031000dddpdfs.pdf#page=147)).
- **Det koster noe.** Hovedbanen øker bemanningen per bruker med bare 0,1 prosent i året. Med ¼ mindre blir den lavere enn i dag. Tjenestene blir bedre i et lavere tempo, med mindre produktiviteten øker mer enn 0,6.
- **Det har ikke skjedd før.** Historisk har gevinstene gått til bedre tjenester, ikke lavere kostnader ([Finansdepartementet 2024, PM 2024, s. 105](https://www.regjeringen.no/contentassets/7400c9d08a5543b8912fbf700f3344fd/no/pdfs/stm202320240031000dddpdfs.pdf#page=105)).
- **0,6 er en forutsetning.** Det finnes ikke gode mål på hva det offentlige produserer ([Finansdepartementet 2024, PM 2024, s. 83](https://www.regjeringen.no/contentassets/7400c9d08a5543b8912fbf700f3344fd/no/pdfs/stm202320240031000dddpdfs.pdf#page=83)). Kuttes det uten at produktiviteten øker, blir tjenestene dårligere.
- **Meldingen er åpen om valget.** Forutsetningen og de 3,2 prosentenhetene står i sammendraget ([Finansdepartementet 2024, PM 2024, s. 14](https://www.regjeringen.no/contentassets/7400c9d08a5543b8912fbf700f3344fd/no/pdfs/stm202320240031000dddpdfs.pdf#page=14)) ([Finansdepartementet 2024, PM 2024, s. 18](https://www.regjeringen.no/contentassets/7400c9d08a5543b8912fbf700f3344fd/no/pdfs/stm202320240031000dddpdfs.pdf#page=18)). Der står det ikke at produktiviteten er satt til 0,6.

Mekanismen er forklart i [pm24-vekst-og-olje.md](pm24-vekst-og-olje.md).

## 12. Nei til høyere skatt er også et velferdsvalg

Folks realinntekt kan vokse med rundt 40 prosent per innbygger fra 2024 til 2060 hvis hullet dekkes uten høyere skatt (vår beregning fra [Finansministeren 2024, svar på spørsmål 2558](https://www.stortinget.no/no/Saker-og-publikasjoner/Sporsmal/Skriftlige-sporsmal-og-svar/Skriftlig-sporsmal/?qnid=95647)). Hvor mye skal velferden vokse imens?

Tenk deg at 100 ansatte i dag gir en gruppe innbyggere skole, helse, omsorg og andre tjenester. Hvor mange skal det være for en like stor gruppe med samme alder i 2060?

| Valg | Ansatte i 2060 | Det betyr |
|---|---|---|
| Som i 1993–2020 | 124 | Bemanningen øker i samme takt som før |
| Som i 2010–2019 | 115 | Bemanningen øker, men roligere |
| Perspektivmeldingen 2024 | 104 | «Et markert brudd» med de siste 40 årene ([Finansdepartementet 2024, PM 2024, s. 133](https://www.regjeringen.no/contentassets/7400c9d08a5543b8912fbf700f3344fd/no/pdfs/stm202320240031000dddpdfs.pdf#page=133)) |

*Vår beregning. Kilden måler timeverk i det offentlige, justert for folketall og alder ([Finansdepartementet 2024, PM 2024, s. 173](https://www.regjeringen.no/contentassets/7400c9d08a5543b8912fbf700f3344fd/no/pdfs/stm202320240031000dddpdfs.pdf#page=173)).*

Flere i arbeid og mindre innkjøp hjelper, men rekker ikke til å bygge ut som før. Uten høyere skatt eller mer fra fondet er det penger til:

- **rundt 96 ansatte** hvis meldingens grep lykkes halvveis
- **rundt 103** hvis de lykkes helt, omtrent som i meldingen

*Grovt overslag, vår beregning ([pakke.py](pakke.py), [data/pakke_ansatte.csv](data/pakke_ansatte.csv)). Grepene er flere i arbeid (5,1) ([Finansdepartementet 2024, PM 2024, s. 147](https://www.regjeringen.no/contentassets/7400c9d08a5543b8912fbf700f3344fd/no/pdfs/stm202320240031000dddpdfs.pdf#page=147)) og mindre vekst i innkjøp og investeringer (1,0) ([Finansdepartementet 2024, PM 2024, s. 150](https://www.regjeringen.no/contentassets/7400c9d08a5543b8912fbf700f3344fd/no/pdfs/stm202320240031000dddpdfs.pdf#page=150)). Å spare på ansatte er ikke med, for de pengene kan ikke også betale for flere ansatte.*

Behovet forsvinner ikke om fellesskapet sier nei. Når folk blir rikere, ønsker de mer helse og omsorg ([Finansdepartementet 2024, PM 2024, s. 92](https://www.regjeringen.no/contentassets/7400c9d08a5543b8912fbf700f3344fd/no/pdfs/stm202320240031000dddpdfs.pdf#page=92)). SSB-forskere skriver at private tilbud mest sannsynlig vokser hvis det offentlige tilbudet blir vesentlig mindre enn med dagens politikk ([SSB 2023, Rapporter 2023/3, PDF-side 83](https://www.ssb.no/arbeid-og-lonn/sysselsetting/artikler/arbeidsinnsats-i-offentlig-helse-og-omsorg-fremskrivninger-og-historikk/_/attachment/inline/1be624e3-60a4-40d1-8cf3-431b4ef7d43c:acc9617f7d756c7410e2495cc77136f6cc310df6/RAPP2023-03.pdf#page=83)).

*Vår vurdering:* Mye av valget står mellom å betale sammen og å betale hver for seg. Betaler vi sammen, vokser lommeboka klart saktere: rundt 25 prosent i stedet for 40 hvis skatten dekker hele hullet på 6,2. Betaler vi hver for seg, betyr lommeboka mer for hvem som får hjelp, og private og offentlige tilbud konkurrerer om de samme fagfolkene.

**Forbehold:**

- **Det trengs folk, ikke bare penger.** Hovedbanen krever rundt 200 000 flere i det offentlige, mens hele økonomien får rundt 75 000 ([Finansdepartementet 2024, PM 2024, s. 103](https://www.regjeringen.no/contentassets/7400c9d08a5543b8912fbf700f3344fd/no/pdfs/stm202320240031000dddpdfs.pdf#page=103)). 115 og 124 krever enda flere.
- **Færre ansatte er ikke det samme som dårligere tjenester.** Hovedbanen regner også med 0,6 prosent høyere produktivitet i året. Tjenestene kan bli bedre også med 96 ansatte, men saktere enn før.
- **96 og 103 er usikre.** De bygger på en rett linje mellom meldingens to hull, 6,2 og 13,8, og på 3 prosent uttak fra fondet. Arbeidsgrepene overlapper, så 5,1 er trolig litt høyt. Hullet er senere justert til 5,8, som løfter tallene med rundt 1.
- **Andelen husholdningene betaler av helseutgiftene, har ikke økt.** Den private andelen falt fra 17,0 prosent i 2004 til 13,8 i 2023 ([SSB 2026, tabell 10812](https://www.ssb.no/statbank/table/10812)).
- **Høyere skatt på arbeid kan gjøre at folk jobber mindre** ([Finansdepartementet 2024, PM 2024, s. 116](https://www.regjeringen.no/contentassets/7400c9d08a5543b8912fbf700f3344fd/no/pdfs/stm202320240031000dddpdfs.pdf#page=116)). Det er ikke regnet med.

Overslaget for skatt, fond og inntekt står i [svar-notater.md, punkt 14](svar-notater.md).

## Holdt utenfor

- **Meldingens makt over debatten** (Overton-vinduet, langtidsprogrammene, «enighetsmaskinen»): interessant, men mer tolkning enn fakta.
- **At bommene har svekket politisk styring:** kan ikke vises med tallene.
- **Arbeid og strømstøtte som egne poeng:** svakere eller mindre enn de tolv.
- **Arbeiderpartiets skifte fra 2021 til 2025:** holder, men er en politisk sak for seg.

Belegget står i [historie-ramateriale.md](historie-ramateriale.md) og [svar-notater.md](svar-notater.md). Fortellingen er lagt til side i [historie-utkast.md](historie-utkast.md).
