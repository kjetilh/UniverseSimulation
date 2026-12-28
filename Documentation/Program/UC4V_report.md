# UC4V — fører ett gunstig returbytte til flere?

UC4V fant lengre levetid, men lavere beregnet sannsynlighet for et nytt gunstig bytte på samme forbindelse. I to prøver med 97 og 82 parverdener varte kjernen med gunstig startbytte i snitt 2,40 og 2,10 flere endringer innen 24. Per million felles levende endringer var forventet antall nye forbedringer 0,48 mot 17,36 og 0,50 mot 11,31 (bytte mot gjenoppretting). Også forventet antall per startet bane falt i begge prøver. Bare to nye gunstige bytter ble faktisk observert, ett i hver arm totalt. Alle 179 startbytter tålte allerede begge prøvekuttene. Resultatet gjelder to andre naboer på samme kant, ikke vekst i resten av grafen.

[Illustrert rapport](UC4V_illustrated.html) · [PDF](UC4V_illustrated.pdf) · [Utvalg](UC4V_sampling.md) · [Måleprotokoll](UC4V_protocol.md)

## Svaret på de to hypotesene

Et gunstig bytte ga kjernen mer tid. Men det ble vanskeligere å forbedre akkurat samme forbindelse enda en gang. Selv når hele den ekstra tiden ble tatt med, var forventet antall nye forbedringer lavere. Den første forklaringen, lokal selvforsterkning, fikk dermed et replikert utslag i motsatt retning. Den andre, uendret rate og flere forbedringer bare gjennom lengre levetid, fikk heller ingen støtte.

Det er avgjørende at vi målte **forbedring**. Når en forbindelse allerede tåler begge testskadene, kan et nytt bytte i beste fall bevare den skåren. Derfor kan vi ikke slutte at endringene eller mulighetene til å danne nye forbindelser generelt blir borte. Det lokale målet har et tak.

## To prøver med nye verdener

| Utvalg og eksponering | Første prøve | Gjentakelse |
|---|---:|---:|
| Nye startverdener | 5 120 | 5 120 |
| Første kvalifiserte utreise | 915 | 837 |
| Minst ett gunstig strengt matchet valg | 97 | 82 |
| Fordeling 32 / 64 startnoder | 33 / 64 | 23 / 59 |
| Mulig ny forbedring i minst én arm i felles tid | 68 | 63 |
| Par av oppfølgingsbaner | 6 208 | 5 248 |
| Felles levende tidspunkter per arm | 51 867 | 45 582 |
| Alle levende tidspunkter, bytte / gjenoppretting | 76 602 / 61 719 | 65 607 / 54 568 |
| Gjennomsnittlig varighet, bytte / gjenoppretting | 12,34 / 9,94 | 12,50 / 10,40 |
| Forskjell, 97,5 % intervall, beskrivende | +2,40 [2,04 til 2,76] | +2,10 [1,71 til 2,49] |

Kjernene med bytte hadde lengre gjennomsnittlig levetid i 90 av 97 og 74 av 82 verdener. Varighet er avgrenset til 24 endringer. De 22 912 banene kommer fra 179 uavhengig sådde startverdener. Det er verdenene som teller i usikkerhetsberegningen.

### Låste hovedmål

Enheten i de to første radene er forventede hendelser per million **felles levende endringer**. De to siste gjelder forventede hendelser per million **startede baner** med inntil 24 levende tidspunkter hver. Million er en leseskala. Vi har ikke simulert en million uavhengige verdener.

| Mål og prøve | Bytte | Gjenoppretting | Forskjell [97,5 %] | Verdener + / lik / − | Tosidig p |
|---|---:|---:|---:|---:|---:|
| Rate 1 | 0,48 | 17,36 | −16,88 [−31,99 til −6,08] | 10 / 30 / 57 | 4,04 × 10⁻⁹ |
| Rate 2 | 0,50 | 11,31 | −10,81 [−18,53 til −5,02] | 9 / 19 / 54 | 6,11 × 10⁻⁹ |
| Antall 1 | 5,82 | 99,74 | −93,92 [−152,34 til −46,73] | 13 / 26 / 58 | 6,27 × 10⁻⁸ |
| Antall 2 | 6,45 | 77,75 | −71,30 [−110,39 til −38,97] | 9 / 14 / 59 | 3,91 × 10⁻¹⁰ |

Begge låste tester ga nedgang i begge prøver. Ingen av de to rateintervallene var innenfor den praktiske likhetsgrensen. Testene gjelder beregnede overgangssannsynligheter i tilstander besøkt av simulatoren. De små p-verdiene gjelder ikke tellingen av to realiserte hendelser.

### Kan den ekstra tiden oppveie forskjellen?

| Forventet antall per million startede baner | Bytte 1 | Kontroll 1 | Bytte 2 | Kontroll 2 |
|---|---:|---:|---:|---:|
| Gjennom felles tid | 4,59 | 96,21 | 3,45 | 72,77 |
| I egen ekstra tid | 1,23 | 3,52 | 3,00 | 4,98 |
| Totalt | 5,82 | 99,74 | 6,45 | 77,75 |

Ekstra tid bidro til flere muligheter innen hver arm. Også en kontrollbane kan iblant overleve sin motpart. I nettoforskjellen kom −91,63 og −69,32 fra felles tid, ytterligere −2,29 og −1,98 fra ekstra tid. Tidspunktene der bare kontrollen levde var færre, men hadde høyere sannsynlighet for forbedring. Tall avrundes separat.

Hvis vi sammenlignet hver arms egen rate var den 0,46 mot 15,03 og 0,59 mot 9,89 per million. Da vi roterte kontrollbanene ett trinn innen hver verden og beregnet felles tid på nytt, var resultatet 0,47 mot 22,33 og 0,49 mot 13,96. Ved første tilstand alene var raten null etter bytte mot 55,63 og 37,61. Gjenbruk av én eller begge opprinnelige naboer ble holdt utenfor hovedmålet. Inkluderer vi all slik gjenbruk, blir ratene 0,95 mot 252,94 og 1,39 mot 262,23.

### De to hendelsene som faktisk inntraff

I første prøve fant vi én ny gunstig retur ved gjenoppretting og ingen etter bytte. I gjentakelsen var det omvendt. Over de faktiske tidsvinduene var summen av betingede sannsynligheter 0,036 og 0,034 i byttearmen mot 0,619 og 0,408 i kontrollen. Slike lave forventninger gir svært begrenset informasjon fra ren telling. Hendelsene er spor som kan spilles av, ikke selvstendig bekreftelse på en frekvensforskjell.

* I t64-6809, bane 56 med gjenoppretting, gikk enhet 5 fra 59 til 57 med blad 30 og returnerte med 8. Skåren for kutt fra 102 gikk fra 0 til 2. Begge variantene holdt i seks endringer.
* I t32-8685, bane 62 med bytte, holdt kontrollen i 15 endringer og byttet i 22. Fra tikk 13 til 15 gikk skåren mot samme D=7 fra 2 via 1 til 0. Etter 18 endringer hoppet enhet 4 fra 5 til 32 med blad 39, og tilbake med 43. Skåren ble 2 igjen. De to nye naboene var forskjellige fra 12 og 8 ved start. Den ene faktiske forbedringen i byttearmen kom altså nettopp i ekstra tid. Den viser at reparasjon er mulig. Ingen slutning om rate kan trekkes fra dette eksempelet.

### Etteranalyse av taket i målet

Vi spilte om banene og undersøkte alle relevante nye returpar, også dem som ikke forbedret beskyttelsen. Tallene er utforskende og bruker samme tidsvinduer og verdensvekter. Hver rad er en egen betingelse, i forventede hendelser per million felles levende endringer.

| Hendelse | Bytte 1 | Kontroll 1 | Bytte 2 | Kontroll 2 |
|---|---:|---:|---:|---:|
| Alle bytter med to andre naboer og en mulig kutter | 24,50 | 27,07 | 23,64 | 25,93 |
| Der skåren før et slikt bytte er under 2 | 3,21 | 25,36 | 2,75 | 24,60 |
| Der skåren går opp | 0,48 | 17,36 | 0,50 | 11,31 |
| Der skåren går ned | 12,31 | 0,42 | 8,20 | 0,26 |
| Der skåren etter byttet er 2 | 9,46 | 18,66 | 13,19 | 12,39 |

Ved start tålte byttet begge kuttene i alle 97 og 82 verdener. Kontrollene tålte ingen i henholdsvis 63 og 51 verdener, ett i 34 og 31. Forskjellen er delvis innebygd i utvalget av en gunstig retur. For de nye byttene i felles tid lå omtrent 87 og 88 % av sannsynlighetsmassen i byttearmen allerede på taket før det nye byttet, mot rundt 6 og 5 % i kontrollene. Blant muligheter under taket er forholdet mellom forbedringsraten og raten med rom for forbedring også lavere etter bytte. Dette er ulike utvalg av tilstander. Det identifiserer ingen egen årsak utover taket.

Forskjellen var størst i starten. I felles tid fra tikk 6 til 23 fant vi fortsatt 137 mot 486 og 79 mot 592 tidspunkter med positiv sjanse for ny forbedring. Dette er gjentatte tilstander fra samme verdener. Fjerner vi én verden om gangen, er forskjellen i hovedraten alltid negativ, fra −17,08 til −13,11 og −10,96 til −8,73 per million. Ingen av etteranalysene er nye beslutningsporter.

## Hva «per endring» betyr her

UC4U viste kortvarig selektiv bevaring. Nå undersøker vi om det å velge en gunstig retur endrer betingelsene for en ny gunstig retur **over samme forbindelse U–X**. Vi ser på begge retninger og alle enheter. En ny hendelse må begynne mens U–X fortsatt er direkte forbundet i samme aktive 2-kjerne. En aktiv kjerne krever en bevegelig endringsenhet i komponenten. Når en av betingelsene brytes for første gang, lukkes linjen. Vi undersøker inntil 24 mulige starttidspunkter, inkludert tilstanden rett etter valget.

1. Første utreise og D velges som i UC4U. En endringsenhet hopper fra U til X og flytter bladet A. Ved retur X→U kan den flytte A tilbake eller flytte B. I hver kvalifisert verden trekker vi ett gunstig B uniformt blant strengt matchede valg. De to returene har samme kjernemedlemmer, grad per node, enhetsplassering og antall lovlige trekk per klasse og enhet. De skiller seg i hvilke naboer som er koblet til hver side. Endringsenheten fortsetter ved målnoden.
2. I hver arm følger vi 64 frie baner, koblet parvis med samme strøm av tilfeldige tall. Etter startreturen følger vi hele den aktuelle komponenten og alle senere fragmenter. Et tikk er en vellykket endring, også i et fragment som senere er skilt ut. Blokkerte forsøk bruker ingen tikk.
3. En ny utreise over U–X må flytte et blad C. Den aller neste endringen må være samme enhets retur over forbindelsen med en annen nabo E. For hovedmålet må både C og E være forskjellige fra A og B. Naboene kan ha eksistert lenge. Bokstavene er observatørens merkelapper og har ingen virkning på grafen.
4. Gunstig betyr at U–X tåler flere av de to alternative kuttene fra en besatt felles nabo D etter bytte enn ved gjenoppretting. På kopier prøver vi D→U og D→X hver for seg og ser om U–X fortsatt er i den aktive kjernen. Vi krever ikke at D faktisk vil kutte. Ved flere mulige D tar vi gjennomsnitt over dem slik at samme hendelse ikke dobbelttelles. For en realisert hendelse velges D uniformt med separat tilfeldig strøm. Det er ingen påført skade i de frie banene.

### Å beregne en sjelden hendelse uten å endre den

Fra hver levende tilstand regner vi ut sannsynligheten for at de to neste vellykkede hoppene er et slikt bytte. Hver av de to lovlige skyvebevegelsene har sannsynlighet 4/(ZM). Z summerer vektene av tilgjengelige klasser over alle enheter (skyv 4, knopp 1, kollaps 2, kutt 1), og M er antall lovlige skyv for den valgte enheten. Vi beregner begge størrelsene på nytt etter første hopp. For hvert mulig hendelsespar multipliseres de to sannsynlighetene og andelen D som gir fordel. Vi summerer over alle par.

Dette gir en eksakt betinget sannsynlighet for en gitt tilstand under UC3. Hvilke tilstander vi kommer til, er fortsatt simulert. Vi teller også faktisk realiserte hendelser separat. Summen av sannsynligheter anslår forventet antall med tillatt overlapp. Den er ingen sannsynlighet for minst ett bytte. En hendelse kan fullføres én endring etter siste starttidspunkt.

### Lik tid og ekstra tid

For hvert par stopper det felles vinduet ved det første tapet i én av armene eller ved grensen på 24. Vi deler summert sannsynlighet i fellesvinduene i en verden på antall felles tidspunkter i den verdenen. Så vekter vi verdener likt. Vi trekker ingen linjer fra fordi de døde tidlig. Det andre målet er summert sannsynlighet langs hver arms egen levetid per startet bane, igjen med lik vekt per verden. Forskjellen i dette målet er summen av to bidrag, forskjellen i felles tid og netto forskjell i ekstra tid. Tidsdelingen er betinget på overlevelse og avhenger av hvordan banene kobles. Den er en regnskapsmessig oppdeling. Den identifiserer ingen isolert kausal effekt av å forlenge levetiden.

### Låsing og kontroller

To prøver à 5 120 verdener, halvparten med 32 og halvparten med 64 startnoder og N/4 enheter. Vi brukte første kvalifiserte utreise innen 4N endringer og 4 096 forsøk. Krav per prøve er 80 verdener, minst 20 i hver størrelse og minst 20 med positiv referanse i felles tid i minst én arm. Vi krevde en tosidig eksakt fortegnstest uten like verdener med p ≤ 0,025 og et 97,5 % intervall med samme retning helt utenfor null. Intervallene bruker 20 000 trekk av hele verdener innen størrelse. To hovedmål, samme krav i begge prøver. For å støtte levetid alene må en eventuell totaløkning ledsages av positivt bidrag fra ekstra tid og hele rateintervallet ligge innen ±10 % av kontrollraten. Dette er en valgt praktisk grense.

På en konstruert graf målte vi først null uten en alternativ vei og 1/225 med veien. Da vi merket naboene som tidligere brukt, forsvant hele bidraget til hovedmålet. Deretter målte vi null og positiv referanse på de samme tilstandene, armene, repetisjonene og tidspunktene som målingen. Null fører bladet tilbake. Positiv velger en gunstig retur med to andre naboer når det er mulig etter utreisen. Umulige tilfeller blir fortsatt null. De er målekontroller, ingen konkurrerende forslag til fysikk.

Alle fortsettelser ble spilt om med kontroll av hendelsesavtrykk. En alternativ beregning kontrollerte lovlige skyv, vekter og kjerneskår etter skade. En separat opptelling fra rådata kontrollerte kildeavtrykk, rater, forskjeller, fortegn, intervaller og avgjørelser. Avspillingene bruker samme simulator. De kan derfor dele feil i overgangsloven.

I første og andre prøve var null nøyaktig null i begge armer. Positiv referanse for raten ga 68,52 mot 1 359,06 og 45,60 mot 1 275,03 per million felles levende endringer. For forventet antall ga den 829,19 mot 9 617,65 og 882,70 mot 10 307,71 per million baner. Alle skilte fra sin egen null. Resultatfilene inneholder de maskinelle avgjørelsene.

## Neste beslutning

Test **reparasjon etter sammenlignbart tap**. Lås en uavhengig prøve som begynner ved første fall fra 2 til 0 eller 1 for samme besatte D, med U–X fortsatt aktiv. Mål sannsynligheten for å komme tilbake til 2 før kjernen faller ut. Sammenlign lovlige lokale fortsettelser med lik startskår, bevar frie forløp og rapporter hvor mange som aldri når en slik situasjon. Mål også om beskyttelsen oppstår på en annen forbindelse i samme kjerne. En eventuell flytting ville være usynlig i dagens prøve.

## Reproduksjon

Utvalget ble låst i `7012047fc4da6c614b477fed97661446dfb1812d`, målene i `390e614698e748889f8501bb4d9decb599901903`. Første måling stoppet før noe resultat forelå fordi verifikasjonen forsøkte å lese en skår før den var beregnet. I `c64269bd0f0cd77e80b3bda7a8166ca469ff95bd` ble rekkefølgen korrigert og dokumentert. Begge prøvene ble kjørt fra de samme startfilene. Ingen terskler eller frø ble endret. Se protokollen for kjørekommandoer. Resultatfilene inneholder SHA-256 for brukte kilder og evidens. Komprimeringstidspunkt kan påvirke gzip-avtrykket ved ny kjøring.

På resultatgrenen brukes `python3 -B Tools/verify_uc4v.py Documentation/Program 0` og det samme med 1 for å kontrollere det arkiverte materialet mot låst Git-revisjon. Etteranalysene kan gjentas med `python3 -B Tools/uc4v_age.py Documentation/Program`, `python3 -B Tools/uc4v_ceiling.py Documentation/Program` og `python3 -B Tools/uc4v_detail.py Documentation/Program`. I banedataene er swap bytte og undo gjenoppretting. Hver q-rad inneholder sannsynlighet med 0, 1 og 2 andre naboer, positiv referanse, nullreferanse og sjanse for bladutreise med annen nabo og mulig kutter. hits inneholder tikk ved start, antall andre naboer, aktør, C, E og D. Frø og hendelsesavtrykk gjør avspilling mulig.

| Evidens | Første prøve | Gjentakelse |
|---|---|---|
| Utvalg | [Startverdener](UC4V_0_starts.jsonl) | [Startverdener](UC4V_1_starts.jsonl) |
| Baner, referanser og hendelser | [Rådata](UC4V_0_paths.jsonl.gz) | [Rådata](UC4V_1_paths.jsonl.gz) |
| Parvise målinger | [CSV](UC4V_0_worlds.csv) | [CSV](UC4V_1_worlds.csv) |
| Tester og kildeavtrykk | [Resultater](UC4V_0_results.json) | [Resultater](UC4V_1_results.json) |
| Uavhengig opptelling | [Kontroll](UC4V_0_audit.json) | [Kontroll](UC4V_1_audit.json) |

[Tidsvinduer](UC4V_age.json) · [Skår før og etter](UC4V_ceiling.json) · [Begge faktiske hendelser](UC4V_examples.json)

Avgrensningene er én bestemt modell, strengt utvalgte startpar, samme forbindelse, et kort tidsvindu og to mulige skader. Vi har ikke målt arvelighet, samlet vekst i grafen eller en fysisk naturlov.
