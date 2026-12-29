# UC4Z – hjelper det at to veier unngår en felles flaskehals?

I UC4Z klarte trafikken to sykluser oftere med adskilte veier enn med felles mellomnode. Første prøve ga 917 mot 655 av 18 752 forløp per variant. Gjentakelsen ga 998 mot 684 av 20 032. Fordelen ved to sykluser besto kravene i begge prøver. Ved tre sykluser var det 88 mot 69 i første prøve og 82 mot 78 i gjentakelsen. Fordelen ved tre sykluser er uavklart i begge prøver.

[Illustrert forklaring](UC4Z_illustrated.html) · [Fire sider som PDF](UC4Z_illustrated.pdf) · [Utvalg](UC4Z_sampling.md) · [Protokoll](UC4Z_protocol.md)

Det tilsvarer omtrent 14 og 16 ekstra vellykkede forløp per tusen starter. Den relative økningen er 40 og 46 %. Langt de fleste forsøk stopper fortsatt før andre tur.

## Slik skiller vi de to grafene

I UC4Y hjalp en ekstra vei gjennom to sykluser. Der kunne de to veiene gå gjennom samme node. Nå krever vi i begge varianter at ingen enkeltforbindelse kan bryte kontakten mellom endene U og X, og at to kutt kan gjøre det. Begge har samme unike korteste vei U–W–X. Det finnes også en vei uten noen av de to forbindelsene på denne korte veien.

* **Felles mellomnode.** Alle veier må gjennom W. Selv om ingen enkeltkant er uunnværlig, er W en flaskehals.
* **Adskilte veier.** Minst én vei går helt utenom W. Den og den korte veien har bare endepunktene felles.

Vi kontrollerte dette i hver startgraf med konkrete veier og mulige kutt. Å holde W utenfor søket er en observasjon på en kopi. Vi sletter aldri W for å fremkalle resultatet. Dermed er det åpent om denne forskjellen faktisk betyr noe når grafen brytes ned av sine egne hopp.

### Hvor parene kommer fra

Vi startet to prøver på 16 384 nye verdener hver. Halvparten begynte med 32 noder og åtte endringsenheter, resten med 64 og seksten. Hvert starttre ble trukket uniformt. Etter et spontant hopp X→V der forbindelsen ble stående, undersøkte vi hvilke lovlige ankomster som kunne gi et par. Ved første mulighet trakk vi ett par blant kvalifiserte valg. Begge fortsetter fra samme tilstand med samme enhet på V. Den går til samme U og flytter én forbindelse fra V til U. Bare valget av medflyttet nabo varierer. Enheten kutter så U–V på vei tilbake til V.

Etter kuttet har hver node samme grad i begge kopier, alle enheter står på samme steder og hver enhet har like mange lovlige valg av hver type. Det kan være forskjellige naboer å velge blant. Vi prøver mulige ankomster, også når den frie dynamikken kunne valgt et annet hopp. Forsøket måler derfor utfallet av de to valgene der begge er mulige. Det måler ikke hvor ofte de oppstår av seg selv. Verken navn på noder, romlige posisjoner i figuren eller opplysninger om veiene inngår i den frie dynamikken.

### Når en syklus teller

Det første tapet er kuttet U–V. Deretter må én og samme enhet besøke begge ender, i valgfri rekkefølge, innen 48 vellykkede endringer i den valgte komponenten og dens senere fragmenter. Andre enheter kan bevege seg underveis. Etter første og andre tur skal forbindelsen som ble brukt inn til målet, forsvinne. Hvis ankomsthoppet selv fjernet den ved kutt eller kollaps, er tapet allerede skjedd. Ellers gjør samme enhet umiddelbart et lovlig kutthopp tilbake. Så nullstilles besøkene. Det påførte hoppet teller aldri som ny kryssing. En annen enhet kan ta neste tur.

Direkte U–X, bortfall av et endepunkt, isolasjon, brutt kontakt før ankomst eller utløpt vindu stopper rekken. En tur som selv bryter kontakten ved ankomst teller én gang. Tidligere tap kan repareres. Vi følger 64 par per verden med felles tilfeldighetsstrøm i hvert par og ny strøm for hver fase. Alle forløp står i nevneren, også dem som aldri kom frem. De som klarte tre, inngår i tallet for minst to.

## To sykluser ga et gjentakbart utslag

Av de to seriene kvalifiserte henholdsvis 293 og 313 verdener. Vi beholdt dem som to adskilte undersøkelser. Tallene i parentes er prosent av alle 18 752 eller 20 032 forløp i den aktuelle varianten.

| Prøve og mål | Adskilte | Felles | Forskjell i prosentpoeng [97,5 %] | Verdener + / lik / − | Tosidig p | Avgjørelse |
|---|---:|---:|---:|---:|---:|---|
| Første, to | 917 (4,890 %) | 655 (3,493 %) | +1,397 [0,907 til 1,893] | 163 / 60 / 70 | 1,01 × 10⁻⁹ | Fordel |
| Gjentakelse, to | 998 (4,982 %) | 684 (3,415 %) | +1,567 [1,118 til 2,032] | 174 / 56 / 83 | 1,41 × 10⁻⁸ | Fordel |
| Første, tre | 88 (0,469 %) | 69 (0,368 %) | +0,101 [−0,032 til 0,240] | 52 / 201 / 40 | 0,251 | Uavklart |
| Gjentakelse, tre | 82 (0,409 %) | 78 (0,389 %) | +0,020 [−0,110 til 0,150] | 47 / 217 / 49 | 0,919 | Uavklart |

Hver verden får lik vekt. Vi trakk hele verdener parvis 20 000 ganger innen startstørrelse og blokk. For hvert mål krevde vi at intervallet utelukket null, at begge blokker pekte samme vei og at en tosidig eksakt fortegnstest uten uavgjorte verdener ga p ≤ 0,025. Alle kravene måtte holde i begge prøvene. De to blokkene for to sykluser ga henholdsvis +1,82 og +0,95 prosentpoeng i første prøve, +1,00 og +2,07 i gjentakelsen. Ved tre sykluser ga mer enn to tredjedeler av verdenene likt resultat i hver prøve. I gjentakelsen pekte blokkene i hver sin retning. Vi har heller ikke påvist likhet.

## Når skiller trafikken lag?

| Hendelse | Første adskilt | Første felles | Ny adskilt | Ny felles |
|---|---:|---:|---:|---:|
| Første tur | 5 221 | 4 432 | 5 623 | 4 655 |
| Kontakt etter tapet ved første ankomst | 4 934 | 4 074 | 5 341 | 4 256 |
| Andre tur | 917 | 655 | 998 | 684 |
| Kontakt etter tapet ved andre ankomst | 750 | 543 | 795 | 555 |
| Tredje tur | 88 | 69 | 82 | 78 |

Forskjellen starter allerede ved første tur. Etterpå beholdt 94,5 mot 91,9 % kontakt i første prøve og 95,0 mot 91,4 % i gjentakelsen. Blant dem med kontakt klarte 18,6 mot 16,1 % en ny tur i første prøve og 18,7 mot 16,1 % i gjentakelsen.

Etter andre tur ser vi en annen tendens. Av dem som fortsatt hadde kontakt klarte 11,7 mot 12,7 % tredje tur i første prøve og 10,3 mot 14,1 % i gjentakelsen. Hvem som er igjen etter to turer, avhenger av tidligere utfall. Disse betingede andelene viser hvor forspranget blir mindre. De kan ikke avgjøre om den adskilte varianten gjør en bestemt overlevende mer sårbar.

## Hvor gikk enhetene?

Vi fulgte den opprinnelige mellomnoden W gjennom hele forløpet. Her er alle som klarte minst to sykluser, delt etter de to første turene. Hver rad viser antall forløp. En tur går fra enhetens siste besøk ved den ene enden frem til ankomst ved den andre.

| Første og andre tur | Første adskilt | Første felles | Ny adskilt | Ny felles |
|---|---:|---:|---:|---:|
| Begge via W | 344 | 334 | 375 | 372 |
| Via W, så utenom | 321 | 223 | 355 | 212 |
| Utenom, så via W | 174 | 76 | 193 | 67 |
| Begge utenom | 78 | 22 | 75 | 33 |

I første prøve var forskjellen 10 når begge turene brukte W og 252 når minst én gikk utenom. I gjentakelsen var forskjellene 3 og 311. Også grafen som først krevde W, kan åpne en vei rundt den. Forskjellene er regnskap over grupper i sluttresultatet. Det er ikke mulig å peke ut 311 individuelle forløp og si at akkurat disse ble reddet av omveien.

### Etteranalyse av forbindelsene

Vi stilte et ekstra spørsmål etter å ha sett de første tallene. Når enheten går utenom W, kan den følge forbindelser som har stått hele tiden? Vi merket i opptellingen alle kantene som fantes straks etter første kutt. En kant mister merket første gang den forsvinner, også om samme nodepar senere kobles sammen igjen. Vi sjekket hvert ledd idet enheten bruker det, før et eventuelt kutt. Et hopp til en nydannet node teller som nytt. Merkene finnes bare i observatøren.

Blant de 573 adskilte forløpene som klarte to turer og gikk utenom minst én gang i første prøve, hadde bare 18 minst én omvei med bare opprinnelige ledd. I gjentakelsen var det 16 av 623. I resten, **555 av 573 og 607 av 623**, brukte hver omvei minst én ny, flyttet eller gjenåpnet forbindelse. I fellesvarianten er en uendret omvei umulig ved konstruksjon. Opptellingen fant null som forventet. Vi kontrollerte tallene med en separat avspilling som tok snittet av kantsettene etter hver endring.

Dette betyr ikke at enhetene planlegger en omvei eller at startveien var unyttig. En enhet kan selv flytte en forbindelse og så følge den. En direkte test av hvem som skaper veien og hvem som senere bruker den gjenstår. Oppdelingen etter rute og forbindelsenes historie er utforskende.

## Hvor mye kan skyldes lengden?

En reservevei er her den korteste veien som står igjen hvis vi ser bort fra begge ledd i U–W–X. I adskilt variant kan selv denne veien gå gjennom W. Vi sjekket derfor også lengden på den korteste veien helt uten W mot fellesvariantens reservevei. Tallene er beskrivende og viser to sykluser med adskilt variant først.

| Sammenligning | Verdener først / ny | Første | Ny |
|---|---:|---:|---:|
| Like lange reserveveier | 178 / 181 | 474 mot 341 | 461 mot 338 |
| Like langt med krav om å omgå W i adskilt variant | 139 / 148 | 380 mot 276 | 401 mot 295 |
| Kortere reservevei i adskilt variant | 112 / 126 | 439 mot 313 | 517 mot 329 |
| Lengre reservevei i adskilt variant | 3 / 6 | 4 mot 1 | 20 mot 17 |
| Samme grad hos de to alternative naboene | 86 / 87 | 267 mot 222 | 268 mot 217 |
| Ingen tidligere pålagte tap gjenåpnet før andre treff | 293 / 313 | 590 mot 429 | 669 mot 444 |
| Krev påført kutt etter første treff | 293 / 313 | 498 mot 368 | 593 mot 392 |

De to siste radene strammer inn hva som teller som treff og beholder alle starter. De andre radene velger verdener før oppfølging. Flere rader overlapper. Det er svært få verdener der den adskilte reserveveien er lengre. Like lengder alene fjerner ikke forskjellen i utvalgene vi har. Å flytte en annen forbindelse endrer også andre naboforhold. Resultatet gjelder de lovlige valgene som helhet, og isolerer ikke virkningen av W alene.

## Neste beslutning

Gå videre med en test av om en enhet kan etterlate en ny forbindelse som en annen enhet bruker etter neste tap. Bruk nye verdener, hold reserveveienes lengde lik fra start og tell fra alle starter. Skill mellom en enhet som følger sin egen omkobling og en annen som overtar. Mål også hvor ofte en slik overføring skjer i fri dynamikk. En eventuell fordel for overgang mellom enheter ville gi mer presis støtte til ideen om at senere aktivitet bygger videre på en rest. UC4Z alene påviser verken slik seleksjon, varig vekst eller en fysisk lov.

## Hvordan kontrollere resultatet

[Utvalget](UC4Z_sampling.md) ble låst i `ca3bca4d0e8984526c06efbe1db4796e3045e8cc`. [Protokoll og målekode](UC4Z_protocol.md) ble låst i `1f77404a387d1eebd715d2d0aabcf5f0b350f2dd` før fri oppfølging. Begge frøseriene var bestemt før første resultat. Den andre prøven endrer bare frø og verdensnavn i utvalgs- og innlesingskoden. Begge bruker samme UC3-motor og samme statistikk. En systematisk modellfeil kan derfor ramme begge.

Før fri oppfølging målte vi fire styrte referanser fra de samme grafene med 0, 1, 2 og 3 fullførte turer. Alle ga riktig antall i begge varianter og differansene 0, +1 og −1 på begge mål ved sammenligning av like og motsatte referanser. De 64 radene per styrt forløp gjenbruker samme deterministiske bane. De er en kontroll av instrumentet og gir ingen ekstra statistiske observasjoner.

Alle kvalifiserte starter og hver 256. verden ble gjentatt med ordinær motor. Alle frie baner ble spilt om igjen. En annen opptelling med kantsett og besøk per enhet kontrollerte hendelsene. Statistikken ble beregnet på nytt med samme funksjon. Rådata har variantene i rekkefølgen `shared`, `separate`. I banefilene betyr `goal=null` fri dynamikk mellom tapene. Målekoden har ingen koordinater eller skjulte tilstandsvariabler som styrer enhetene.

| Data | Første prøve | Gjentakelse |
|---|---|---|
| Utvalg og startgrafer | [JSONL](UC4Z_starts.jsonl.gz) | [JSONL](UC4Z_rep_starts.jsonl.gz) |
| Hendelser og referanser | [JSONL](UC4Z_paths.jsonl.gz) | [JSONL](UC4Z_rep_paths.jsonl.gz) |
| Tall per verden | [CSV](UC4Z_worlds.csv) | [CSV](UC4Z_rep_worlds.csv) |
| Tester og kildeavtrykk | [JSON](UC4Z_results.json) | [JSON](UC4Z_rep_results.json) |
| Kontroll, veier og kutt | [JSON](UC4Z_audit.json) | [JSON](UC4Z_rep_audit.json) |

[Samlet avgjørelse, delutvalg, ruter og eksempel](UC4Z_analysis.json). Gjør følgende fra prosjektroten med Python 3 og aktive assert-kontroller i en ny arbeidskopi. Velg nye katalognavn for hver kjøring.

```sh
python3 -B Tools/sample_uc4z.py first
python3 -B Tools/run_uc4z.py first
python3 -B Tools/verify_uc4z.py first > first-check.json
python3 -B Tools/repeat_uc4z.py repeat
python3 -B repeat/Tools/sample_uc4z.py second
python3 -B repeat/Tools/run_uc4z.py second
python3 -B repeat/Tools/verify_uc4z.py second > second-check.json
python3 -B Tools/uc4z_analysis.py > archived-check.json
python3 -B Tools/check_uc4z_origins.py
```

De to siste kommandoene leser de arkiverte dataene. Sammenlign CSV, tester og dekomprimerte baner ved ny simulering. Tidsstempel i gzip kan endre filavtrykket.
