# UC4T — blir forbindelsen mer robust, eller flyttes sårbarheten?

UC4T viste en lokal nettogevinst når begge skadesider telte likt. I 553 verdener tålte byttet flere alternative kutt i 54, færre i 17 og flyttet sårbarheten direkte i 14. I 468 var begge utfall uendret. Straks etter kutt overlevde U–X i aktiv kjerne i 347 mot 293 av 1 106 alternativer, en fordel på 4,88 prosentpoeng. Gjennom seks endringer var det 1 099 mot 1 000 av 8 848 forløp, en fordel på 1,12 prosentpoeng. Begge testene fikk støtte. Dette gjelder valgte returer og en felles kutter. Varig beskyttelse og spontan preferanse er uavklart.

[Illustrert rapport](UC4T_illustrated.html) · [PDF](UC4T_illustrated.pdf) · [Låst hovedprøve](UC4T_protocol.md) · [Ny prøve av et lokalt valg](UC4T_direction.md)

## Samme muligheter, fire ulike forløp

UC4S viste kortvarig motstand ved et kutt på U når enheten tok et blad A ut og en annen forbindelse B tilbake. Her undersøker vi den samme typen returer, med et ekstra krav. En tredje node D er nabo med både U og X og har en enhet som kan kutte i begge retninger. Vi bruker første kvalifiserende naturlige utreise i hver ny verden. Valgene etter den er lovlige, kontrollerte inngrep.

1. Utreisen flytter forbindelsen U–A til X–A mens enheten går fra U til X. A har én nabo, B har flere.
2. På vei tilbake til U kan enheten enten flytte A tilbake (kontroll) eller flytte B fra X til U (bytte). Etter begge returer er grad per node, enhetsplassering, kjerne og antall mulige trekk per klasse og enhet like. Bare hvem som er koblet til hvem endres.
3. Vi deler hver retur i to. Den samme enheten på D kutter D–U i én kopi og D–X i den andre. Disse skadene skjer aldri etter hverandre i samme kopi. Vi spør hvor mange av de to alternative skadene grafen tåler.
4. U–X skal være ubrutt med begge ender i en aktiv 2-kjerne. Vi skreller vekk noder med færre enn to gjenværende naboer i en kopi av grafen til ingen flere faller ut. Aktiv krever en bevegelig enhet i samme komponent. Vi følger alle fragmenter fra den aktuelle startkomponenten. Ved seks tikk må kravet ha holdt sammenhengende gjennom seks vellykkede endringer etter kuttet.

De 3 072 nye starttrærne ga 191 par med startstørrelse 32 og 362 med 64. Den smale utvelgelsen er viktig. Vi vet hvor godt grafen tåler disse to skadene gitt et kvalifiserende utgangspunkt. Vi har ikke målt effekten på hele universet, alle typer nabobytte, eller hva som skjer hvis begge kutt kommer i serie.

## Hvor mye sårbarhet flyttet seg?

Tabellen gjelder rett etter kuttet. Hver verden bidrar til én rute. Bedre betyr at bare byttet beholdt begge endene i aktiv kjerne. Verre betyr at bare kontrollen gjorde det. Likt omfatter både to overlevende og to tap.

| Ved kutt D–U / ved kutt D–X | Verre ved X | Likt ved X | Bedre ved X |
| --- | ---: | ---: | ---: |
| Verre ved U | 13 | 0 | 0 |
| Likt ved U | 4 | 468 | 0 |
| Bedre ved U | 14 | 24 | 30 |

Dermed er 30 + 24 = 54 verdener netto bedre og 13 + 4 = 17 netto dårligere. De 14 direkte flyttingene ga gevinst ved U og tap ved X i samme verden. Ingen flyttet motsatt vei. I 30 verdener gikk grafen fra å tåle ingen av kuttene til begge, i 13 fra begge til ingen. I alt tålte 154 verdener begge alternative skader med bytte, mot 117 med kontroll. I 347 verdener feilet alle fire varianter. Antall verdener og antall skader er forskjellige måleenheter.

## Hvor stor er nettogevinsten?

| Skade | Straks, bytte | Straks, kontroll | Seks endringer, bytte | Seks endringer, kontroll |
| --- | ---: | ---: | ---: | ---: |
| D–U | 186 / 553 | 131 / 553 | 467 / 4 424 | 392 / 4 424 |
| D–X | 161 / 553 | 162 / 553 | 632 / 4 424 | 608 / 4 424 |
| Likt vektede sider | 347 / 1 106 | 293 / 1 106 | 1 099 / 8 848 | 1 000 / 8 848 |

| Mål | Forskjell i prosentpoeng [97,5 % intervall] | Bedre / lik / dårligere verden | Tosidig p | Beslutning |
| --- | --- | --- | ---: | --- |
| Straks | +4,882 [2,080 til 7,685] | 54 / 482 / 17 | 0,00001253 | Gevinst |
| Gjennom seks | +1,119 [0,113 til 2,125] | 95 / 396 / 62 | 0,01042 | Gevinst |

De 482 like nettoutfallene inkluderer 14 direkte flyttinger. Ved seks er det 396 like summer av åtte fortsettelser på hver side. Lik sum ved seks er ikke bevis på lik sannsynlighet. Ingen av intervallene lå helt innenfor den forhåndsvalgte grensen på ±2 prosentpoeng. Den senere virkningen kan være svært liten. Den omfatter forspranget rett etter kuttet. Vi har ikke vist at tempoet i videre nedbrytning endres.

I de to størrelsesgruppene var umiddelbare summer 111 mot 95 av 382 og 236 mot 198 av 724. Ved seks var de 337 mot 311 av 3 056 og 762 mot 689 av 5 792. Ved tolv endringer holdt 724 mot 665 av 8 848 forløp i hele prøven. Bare 80 mot 75 hadde også et hopp langs U–X i tikk 7–12. Det siste er beskrivende. Enheten som kutter kommer til U eller X. Den opprinnelige returenheten står på U. Senere trafikk kan derfor ha ulike vilkår på de to sidene.

## Hvorfor byttet kan hjelpe begge sider

Hold U og X midlertidig fast i en kopi mens resten skrelles til alle gjenværende noder har minst to naboer. Dette er en beregning hos observatøren. Den tilfører ingen regel i simulatoren. Den gjenværende støtten utenfor U og X er den samme i alle fire varianter. B har én forbindelse til et fastholdt endepunkt, D har én etter hvert av kuttene, og A er et blad. Koblingene mellom de andre nodene endres ikke.

Hver ende har allerede den andre som nabo og trenger én til som står igjen. Hvis begge har dette, er hele restgrafen en gyldig 2-kjerne. Mangler en ende slik støtte selv med begge holdt fast, kan den heller ikke bli værende når vi slipper dem. Kutteren har nettopp landet på et endepunkt og kan bevege seg langs U–X. Dermed er kjernen også aktiv straks etter kuttet.

| Hvilke naboer står igjen ved denne beregningen? | Verdener | Gevinst | Tap | Direkte flytting | Uendret |
| --- | ---: | ---: | ---: | ---: | ---: |
| Verken B eller D | 250 | 0 | 0 | 0 | 250 |
| Bare D av de to | 54 | 0 | 0 | 0 | 54 |
| Bare B av de to | 194 | 30 | 13 | 0 | 151 |
| B og D | 55 | 24 | 4 | 14 | 13 |

Vi beregnet utfallet før sammenligning med full skrelling. Det stemte i 2 212 av 2 212 kombinasjoner. Dette er kontroll av en matematisk konsekvens av definisjonen, ingen uavhengig fysisk lov. Resultatene viser også hvorfor grad over én alene er utilstrekkelig. B ble skrelt vekk i 304 verdener.

Eksemplet t32-1012 i illustrasjonen har U=1, X=9, A=23, B=37, C=14, D=38 og E=21. D er borte fra kjernen uansett kutt. I kontrollen forblir sløyfen X–B–C–E–X på X-siden. Etter bytte går sløyfen U–B–C–E–X–U gjennom begge. I t32-1508 derimot overlever bare kontrollen ved kutt på X og bare byttet ved kutt på U. Eksemplene er valgt i etterkant.

## Uavhengig prøve av et lokalt valg

I første prøve ga byttet nettogevinst mot tap i 47 mot 3 verdener når U hadde færre naboer enn X. Når U hadde flere, var det 1 mot 13. Dette var utforskende. Før neste prøve låste vi regelen «bytt bare når U har færre naboer enn X». Ellers flyttes A tilbake. Gradene er dem man får etter retur og kan regnes ut ved X før valget ved å legge én til U og trekke én fra X. Ingen informasjon om skaden brukes. Vi evaluerer mulige valg i den samme simulatoren. Enhetene har ingen innebygd preferanse.

Av 2 048 nye startverdener oppfylte 322 kravene, 111 med N=32 og 211 med N=64. Alle inngår i begge sammenligninger. Tabellen viser effekten av å bytte fremfor å gjenopprette den opprinnelige grafen, fordelt etter utgangspunktet.

| Antall naboer | Flere skader tålt | Likt antall | Færre skader tålt |
| --- | ---: | ---: | ---: |
| U har færre enn X | 25 | 118 | 2 |
| Like mange | 6 | 72 | 2 |
| U har flere enn X | 1 | 83 | 13 |

Den lokale regelen tålte 197 av 644 alternative skader, alltid bytte 185 og alltid gjenopprette 163. I denne nye prøven var det 32 verdener med gevinst, 17 med tap og 5 direkte flyttinger ved fast bytte mot fast gjenoppretting. Dette er en separat beskrivelse.

| Lokal regel mot | Forskjell i prosentpoeng [97,5 % intervall] | Bedre / lik / dårligere verden | Tosidig p |
| --- | --- | --- | ---: |
| Alltid gjenopprette | +5,280 [2,640 til 8,230] | 25 / 295 / 2 | 0,00000565 |
| Alltid bytte | +1,863 [−0,932 til 4,658] | 15 / 300 / 7 | 0,1338 |

Kravet om å slå begge faste valg ble ikke innfridd. Gjennom seks endringer var summene 590, 585 og 500 av 5 152, i rekkefølgen lokal regel, alltid bytte, alltid gjenopprette. Ved tolv med sen trafikk var de 45, 37 og 50. Disse senere målene var ikke del av beslutningen.

## Kontroller og neste beslutning

Alle forsøk følger UC3 med fast antall endringsenheter, ingen koordinater eller nodeminne og vekter 4, 1, 2, 1 for skyv, knopp, kollaps og kutt. Hver gruppe hadde like mange målte nullforløp og positive referanseforløp som frie fortsettelser. Før fri utvikling målte vi henholdsvis 0 og 4 424 treff per kombinasjon i første prøve og 0 og 2 576 i den nye. Kontrollerte kombinasjoner ga forventet netto ved likhet, gevinst, tap og direkte flytting. De gir ingen ekstra uavhengige verdener.

Vi avspilte 5 120 søk og 28 000 frie forløp med samme lov, separat utvalg og egen kjerneberegning. Identiske referanser ble kontrollert mot én avspilling per oppsett. Alle 84 000 rader ble kontrollert. Ingen sensurering. De åtte fortsettelsene ble holdt samlet innen hver verden. Hver prøve har to låste tosidige fortegnstester med like verdener utelatt og p ≤ 0,025. I tillegg må hele det separate 97,5 % intervallet ligge på riktig side av null. Intervallene bruker 20 000 bootstrap-trekk av hele verdener innen startstørrelse. Utvalgsgrenser og frø står i protokollene.

**Neste skritt.** Mål hvor ofte de gunstige returene faktisk oppstår i fri dynamikk. Sammenlign med sannsynligheten gitt alle lovlige returer fra akkurat den samme tilstanden. Skill mellom hvor ofte gunstige situasjoner oppstår, hvor ofte enheten returnerer, og om gevinsten rekker å gi trafikk før neste tap. Ikke gi simulatoren en preferanse for utfallet man leter etter.

## Etterprøving

- Første låsing i Git `b20a1fca19e3864a255fbd67405a521af5a8559a`. [Starttilstander](UC4T_starts.jsonl), [forløp](UC4T_paths.csv.gz), [verdener](UC4T_worlds.csv), [målinger](UC4T_results.json), [avspilling og beslutning](UC4T_audit.json), [ny opptelling](UC4T_recount.json).
- Ny prøve låst i `76c8da6c6b2568e823a6d4adb968049067574914`. [Starttilstander](UC4T_dir_starts.jsonl), [forløp](UC4T_dir_paths.csv.gz), [verdener](UC4T_dir_worlds.csv), [målinger og beslutning](UC4T_dir.json), [ny opptelling](UC4T_dir_check.json).
- Bruk protokollene fra reporoten med Python uten optimalisering. Etter kjøring gir `python3 -B Tools/uc4t_recount.py HOVEDMAPPE` og `python3 -B Tools/uc4t_dir_check.py NY_PRØVE` ny opptelling. Gzip-tidsstempel kan variere. Sammenlign dekomprimerte rader og hendelseshash.
