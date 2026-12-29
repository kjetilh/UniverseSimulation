# UC4W — reparerer robuste kjerner seg lettere, og får naboene også vern?

UC4W fant oftere lokal reparasjon og litt sjeldnere ny beskyttelse hos naboen. I den større prøven nådde tidligere robuste kjerner full beskyttelse innen 12 endringer i 26,16 % mot 20,30 % i kontrollen etter samme kutt og lik sårbarhet. Faste naboforbindelser fikk beskyttelse i 14,45 % mot 16,00 %. Begge forskjellene besto de låste testene. En strengere etteranalyse med krav om omvei ga 309 mot 310 treff. Bare sju verdener mistet skår i begge varianter. Vi har ikke vist bedre reparasjon når begge mister beskyttelse, eller at gevinst i kjernen skjer på bekostning av naboen.

[Illustrert forklaring](UC4W_illustrated.html) · [Fire sider som PDF](UC4W_illustrated.pdf) · [Utvalg](UC4W_sampling.md) · [Protokoll](UC4W_protocol.md) · [Gjentakelse](UC4W_replication.md)

## Hva vi fant

I UC4V startet alle de gunstige variantene allerede på toppen av måleskalaen. I UC4W ventet vi med å telle en forbedring til det faktisk var rom for den. I reparasjonstesten fikk begge varianter samme lovlige kutt og ble like sårbare på begge sider. I nabotesten fulgte vi en annen forbindelse som var sårbar i begge varianter ved start.

| Utvalg | Første prøve | Større prøve |
|---|---:|---:|
| Uavhengig sådde verdener | 8 192 | 12 800 |
| Minst én aktuell utreise | 1 391 | 2 208 |
| Gunstig, strengt sammenlignbart bytte | 159 | 265 |
| Samme utjevnende kutt mulig, R | 56 | 105 |
| Minst én ytre naboprøve | 130 | 220 |
| En felles sårbar nabo, S | 74 | 133 |
| Kvalifisert for begge separate tester | 41 | 74 |

Den første prøven ga færre enn 60 verdener i R og bare 14 av minste startstørrelse. Vi beholdt den maskinelle avgjørelsen «utilstrekkelig». S var uavklart. Deretter låste vi en større uavhengig prøve med samme metode og beslutningsgrenser. Vi har ikke fylt på første prøve eller slått sammen utvalgene.

### Primærmålene

Bytte er varianten som var mest robust før skaden. Kontroll er varianten der enheten gjenopprettet den opprinnelige forbindelsen ved retur. Hvert tall i de to første resultatkolonnene er første treff innen 12 endringer med alle baner i nevneren, også baner som brøt sammen.

| Test | Bytte | Kontroll | Forskjell i prosentpoeng [97,5 %] | Verdener + / lik / − | Tosidig p | Avgjørelse |
|---|---:|---:|---:|---:|---:|---|
| R, første | 499/1 792 | 374/1 792 | +6,98 [3,85 til 10,38] | 36 / 10 / 10 | 0,000156 | For lite utvalg |
| R, større | 879/3 360 | 682/3 360 | +5,86 [3,69 til 8,07] | 72 / 12 / 21 | 0,000000104 | Økning |
| S, første | 387/2 368 | 412/2 368 | −1,06 [−2,24 til 0,08] | 24 / 14 / 36 | 0,155 | Uavklart |
| S, større | 615/4 256 | 681/4 256 | −1,55 [−2,49 til −0,63] | 24 / 50 / 59 | 0,000155 | Nedgang |

I den større prøven var R-forskjellen +6,31 og +5,39 prosentpoeng i de to blokkene. S-forskjellen var −1,31 og −1,80. Begge mål hadde samme retning i første prøve. Bare den større prøven besto alle kravene.

### Reparasjonen er ofte kortvarig

I samtlige 105 R-verdener i den større prøven hadde variantene fortsatt samme kjernemedlemmer og like mange lovlige trekk per enhet etter kuttet. I 79 verdener tålte begge null prøvekutt. Der var det 589 mot 463 treff. I de resterende 26 tålte begge ett, med 290 mot 219 treff.

| Beskrivende tillegg, R | Bytte av 3 360 | Kontroll av 3 360 |
|---|---:|---:|
| Begge prøvekutt tåles allerede ved første endring | 254 | 173 |
| Første treff innen felles observerbar tid | 815 | 636 |
| Første treff og to videre endringer med beskyttelse | 501 | 408 |
| Full beskyttelse ved tikk 12 | 235 | 201 |
| Ved første treff kan D faktisk kutte og begge lovlige kutt tåles | 587 | 431 |
| Den opprinnelig kuttede forbindelsen finnes igjen ved første treff | 6 | 7 |
| Begge kutt tåles med en omvei rundt U–X minst én gang innen 12 | 309 | 310 |

Fordelen finnes også når vi teller treff bare mens begge varianter kan måles. Ved tikk 12 er forskjellen redusert til +1,01 prosentpoeng [0,03 til 2,02]. Første prøve ga 113 mot 112 ved tikk 12. Treff er altså ingen garanti for varig beskyttelse. Før noe treff inntraff mistet 2 124 mot 2 288 baner en nødvendig forbindelse eller den aktive kjernen i den større prøven.

**Samme skade er ikke alltid det samme som samme tap.** I 98 av 105 verdener var kontrollen allerede like sårbar før kuttet. I bare sju gikk kontrollen også ned i skår. Disse ga 39 mot 38 treff av 224 baner i hver variant. Første prøve hadde tre slike verdener, 9 mot 14 treff. Vi kan ikke avgjøre hvem som reparerer best når begge faktisk faller i skår. Den klare forskjellen gjelder grafene som ligger igjen etter samme kutt fra ulike utgangspunkter.

### Hvorfor en ny node kan ha betydning flere hopp unna

I den større prøven kom 782 mot 602 første reparasjoner ved knoppskyting, resten ved skyv, 97 mot 80. En knopp lager en trekant på en eksisterende forbindelse. På kopier lot vi enheten gå tilbake ved lovlig kollaps av den nyfødte. I alle 1 384 knopputløste R-treff forsvant full beskyttelse igjen. Kontrollen bekrefter at vi måler virkningen av den konkrete endringen. Den viser ingen planlagt reparasjon.

Bare 140 av de 782 og 165 av de 602 knoppene lå direkte på U–X. Vi beregnet derfor også sannsynligheten for hvert lovlige knopphopp allerede ved første tikk. Hver slik bevegelse har sannsynlighet 1/(Z × grad ved kilden), der Z summerer tilgjengelige klassevekter over alle enheter. Dette er en utforskende oppdeling på kopier. Vi skilte ut identiske bevegelser med samme aktør, kilde, anker og sannsynlighet i begge grafer.

| Knopp som gir full beskyttelse i første endring, større prøve | Bytte | Kontroll |
|---|---:|---:|
| Alle knoppmuligheter, sannsynlighet | 8,21 % | 5,18 % |
| Samme bevegelse gir treff i begge | 2,88 % | 2,88 % |
| Ulikt utfall, berører U eller X | 1,03 % | 1,10 % |
| Ulikt utfall, nærmeste ende ett hopp unna | 1,03 % | 0,10 % |
| Ulikt utfall, begge ender minst to hopp unna i begge grafer | 2,47 % | 0,03 % |
| Bevegelsen finnes bare i egen variant | 0,81 % | 1,06 % |

I første prøve ga den nest siste raden 2,89 % mot 0,06 %. Den store forskjellen gjelder hva samme knoppskyting kan gjøre med kjernemedlemskap andre steder i grafen. Den betyr ikke at endringsenheten hoppet over mellomliggende noder.

I det illustrerte eksempelet w32-0015 utfører vi nøyaktig samme mulige knopp fra 22 på forbindelsen 22–11 på to kopier etter kuttet 61→22. En ny trekant gir støtte langs kjeden 22–12–3–30–9–17–21. Når 21 henger på 44, får den svake siden støtte. Når 21 henger på 28, er 44 fortsatt sårbar. Eksempelet er valgt etterpå for å vise mekanismen. Det er et kontrollert, lovlig alternativ.

### Robust etter hvilken definisjon?

For hovedmålet kan U–X være en bro mellom to sløyfer etter en prøveskade. En enkelt bro kan bli igjen etter at alle løse grener er skrelt bort. Det gjør den sårbar hvis selve broen også ryker. I en strengere etteranalyse krevde vi derfor at det ved samme tidspunkt fantes en vei mellom endepunktene uten U–X etter hvert av de to alternative prøvekuttene. Dette kunne inntreffe også etter første ordinære treff, men innen 12 og før brudd i målevinduet.

Første prøve ga 190 mot 197 treff. Den større ga 309 mot 310, en forskjell på −0,03 prosentpoeng [−0,86 til +0,77]. Den målte reparasjonsfordelen for aktiv kjerne ga dermed ingen synlig fordel for omveier. Dette er en strengere etteranalyse uten egen beslutningsport, og ingen konklusjon om nøyaktig likhet.

### Hva skjedde hos naboene?

Ingen av de 544 kvalifiserte kombinasjonene av nabokant og prøvekant i den større prøven hadde en umiddelbar forskjell. 188 var sårbare i begge grafer, 356 beskyttet i begge. Første prøve ga tilsvarende 106 og 246. Vi valgte én sårbar kombinasjon per kvalifisert verden før oppfølgingen. Den lille ulempen oppsto senere.

| Større prøve, S | Bytte av 4 256 | Kontroll av 4 256 |
|---|---:|---:|
| Første treff innen 12 | 615 | 681 |
| Treff innen felles observerbar tid for naboen | 574 | 626 |
| Treff mens begge U–X fortsatt lever | 342 | 358 |
| Ved første treff tåles også samtidig fjerning av U–X | 542 | 632 |
| Ved første treff er minst ett lovlig kutt av V–W tilgjengelig og tåles | 249 | 282 |
| Beskyttelse holder to videre endringer | 430 | 467 |
| Beskyttet ved tikk 12 | 273 | 308 |

Ved 252 mot 283 første treff var det en aktør ved minst ett endepunkt på V–W. Topologisk prøving og faktisk kutting kan gi ulike svar når aktøren også flytter seg. I 2 197 mot 2 088 baner ble observasjonsvinduet brutt før treff. Vi fant ingen støtte for at beskyttelse spredte seg til den valgte naboforbindelsen.

I en utforskende sjekk av 74 felles startverdener ga R +6,59 og S −1,60 prosentpoeng. Bare 21 hadde både positiv R-forskjell og negativ S-forskjell. Intervallet for samvariasjonen rommet null. Vi kan derfor ikke si at gevinst for kjernen forårsaker tap for naboen. R og S er ulike eksperimenter, og bare R starter med en påført skade.

## Neste beslutning

Prioriter en ny test der begge grafene faktisk mister like mye vern, og der en reparasjon må gi en brukbar omvei. Følg om enheter kommer fra den ene siden til den andre etter et lovlig kutt av selve broen. Mål separat om en ny trekant bare holder to deler inne i kjernen eller gjenoppretter flere uavhengige veier mellom dem. Dette skiller varig funksjon fra den kortvarige fordelen vi har målt.

## Hva de to forsøkene måler

Vi undersøker en graf der endringer bare oppstår ved lovlige hopp. Ingen noder får egenskaper som «robust», «skadet» eller «tidligere reparert». Bokstavene er observatørens navn. Vi følger samme graf før og etter en bestemt retur, med to mulige valg på akkurat den returen.

En enhet hopper U→X og flytter forbindelsen til bladet A. På vei tilbake fra X til U kan den ta A tilbake eller flytte en annen forbindelse, til B. Enheten fortsetter fra U i begge tilfeller. Vi sammenligner en gunstig retur med B mot gjenoppretting med A. Grad per node, kjernemedlemmer, enhetenes plassering og antall lovlige trekk per klasse og enhet er like etter returen. De to grafene har ulikt naboskap.

En forbindelse er i aktiv 2-kjerne når den fortsatt finnes, begge endene tilhører kjernen som står igjen etter gjentatt fjerning av noder med færre enn to naboer, og komponenten har en bevegelig enhet. En forbindelse kan miste beskyttelse uten selv å bli borte.

### R · Reparasjon

En felles nabo D med en enhet kan kutte enten forbindelsen til U eller forbindelsen til X. Hvor mange av de to alternative skadene tåler U–X i aktiv kjerne? Det er skåren 0, 1 eller 2. Vi krever at den gunstige returen har skår 2 og kontrollen har 0 eller 1.

Vi leter så etter en **annen** forbindelse som samme enhet på samme sted lovlig kan kutte i begge variantene. Kuttet må holde trekanten U–X–D intakt og etterlate riktig aktør på U og en enhet på D. Vi trekker ett av kuttene som gir nøyaktig samme sårbarhet for begge retninger. Kuttet utføres som ett ordinært UC3-hopp i hver variant. Deretter får grafen utvikle seg fritt.

Et treff krever at begge retningene igjen tåles innen 12 endringer. Første brudd på en av de tre forbindelsene eller tap av aktiv U–X avslutter muligheten. Alle slike tap blir stående i nevneren. Enheten trenger ikke å gjenskape forbindelsen som opprinnelig ble kuttet.

Dette er en test av å gjenvinne en funksjon fra samme målte sårbarhet. Den svakere kontrollen kan ha vært sårbar hele tiden. Vi teller derfor også den mindre gruppen der **begge** mistet skår. Et eventuelt utslag må tilskrives forskjeller som er igjen i grafen. Modellen har ingen skjult erindring om hva som skjedde før.

### S · Naboforbindelser

Dette er en egen oppfølging fra de to returene uten det påførte kuttet. Vi tar en eksisterende forbindelse H–V, der H er U eller X. Vi undersøker om den tåler å miste forbindelsen V–W på utsiden. Verken V eller W kan være U, X, D, A eller B. Vi bruker de samme forbindelsene gjennom hele løpet.

Først telles alle mulige slike kombinasjoner med H–V i aktiv kjerne i begge varianter. Deretter velges én tilfeldig blant dem som var sårbare i begge. Et treff krever at H–V blir motstandsdyktig mot tap av V–W innen 12 endringer. Brytes H–V eller V–W, eller faller H–V ut av aktiv kjerne før treff, blir utfallet null. Vi følger naboen selv om U–X faller ut. Vi viser også resultatet innen tidsrommet der begge U–X fortsatt levde.

Disse testene undersøker beskyttelse etter et bestemt tap. Vi gjør ingen antakelse om at et nytt lokalt mønster er en kopi av det gamle. Det er heller ingen direkte test av om en fysisk egenskap transporteres gjennom grafen.

### Skille mellom måling og dynamikk

Ved skåring fjernes én forbindelse på en kopi uten å flytte enhetene. Dette er en topologisk prøve som kan gjennomføres også når ingen enhet står klar til å utføre akkurat det kuttet. Den påvirker aldri den videre banen. Når aktører finnes ved første treff, kontrollerer vi også kuttet som et faktisk lovlig hopp på en separat kopi. Alle virkelige endringer i banene bruker UC3 med uendrede vekter 4, 1, 2 og 1 for skyv, knopp, kollaps og kutt.

Fra returen følger vi den aktuelle komponenten og alle senere fragmenter. Det går ett tikk for hver vellykket endring. Et blokkert forsøk teller ikke. Hver start har 32 par av baner med felles tilfeldighetsstrøm innen paret. Det er mulig å treffe én gang og miste beskyttelsen allerede i neste endring. Vi måler derfor både første treff, to videre endringer med ubrutt beskyttelse etter første treff og status ved tikk 12. Vi følger inntil 14 endringer for å se om et sent treff holder.

## Låsing og usikkerhet

Hver prøve har to blokker med like mange nye verdener med 32 og 64 startnoder. Ved start er det N/4 enheter. Vi søker i inntil 4N vellykkede endringer eller 4 096 forsøk etter første gunstige, strengt matchede valg. Vi stopper også ved isolasjon. Kandidaten og kontrollen skapes av lovlige alternative returer. Det betyr at vi kan sammenligne dem fra samme verden, men vi måler ikke hvor ofte startvalget eller utjevningskuttet ville kommet spontant.

De to beslutningsmålene er andel baner med første treff innen 12 endringer for R og S. For hver verden måler vi forskjellen i andel mellom bytte og kontroll. Alle kvalifiserte verdener får lik vekt. Vi krever minst 60 verdener, 20 i hver blokk og 15 av hver startstørrelse. En retning må støttes av en tosidig eksakt fortegnstest uten like verdener med p ≤ 0,025, et 97,5 % intervall helt i samme retning og samme fortegn for gjennomsnittet i begge blokkene. Vi trekker hele verdener 20 000 ganger innen blokk og størrelse. Dette bevarer avhengigheten mellom forløp fra samme verden. Andre mål og intervaller er beskrivende.

Referansene bruker de samme startparene, armene og antall baner som forsøket. Null bryter målkanten. Positiv danner en trekant ved lovlig knoppskyting på målkanten, med en kort lovlig vei til det andre endepunktet ved behov. Identiske styrte baner spilles én gang og gjentas for alle 32 rader. Det er en målekontroll. Vi bruker ingen av disse hendelsene i de frie forløpene.

Frie baner ble spilt om med kontroll av hendelsesavtrykk. To beregninger av kjernen brukte henholdsvis en kø av blader og synkron fjerning. En egen opptelling fra de lagrede skårseriene kontrollerte kilder, antall, referanser, utfall, fortegn, intervaller og beslutninger. De deler simulatormotor. Det kan fortsatt finnes felles feil.

## Etterprøving

* [Utvalg](UC4W_sampling.md) ble låst i `f5ece4c5880f1b0e61b9a59b4d9abdb59316bb66`. [Mål, kontroller og beslutningsregler](UC4W_protocol.md) ble låst i `1543c25aa0417fefc2645f057b48e7ee55dcb9aa`. [Uavhengig større prøve](UC4W_replication.md) ble låst i `256cb394579d0a7e37372b7597a3d716249a6d78` etter at første resultat var kjent. Ingen sammenslåing av utvalgene. Verken kvalifikasjonskrav, antall fortsettelser per verden, tidshorisont eller beslutningsterskler ble tilpasset den større prøven.
* Bruk Python 3.12 uten optimalisering. Kjør `python3 -B Tools/sample_uc4w.py NY_MAPPE` og `python3 -B Tools/run_uc4w.py NY_MAPPE` ved første målerevisjon. I den nye revisjonen gjentas begge kommandoene med en ny målkatalog og argumentet `rep` sist. Kildene og resultatfilene har SHA-256 i de respektive resultatfilene. Tidsstempel kan endre avtrykket på en ny gzip-fil.
* Den nye prøvens utdata fikk prefikset UC4W_rep_ ved arkivering. De opprinnelige navnene ligger i avtrykkslisten. Fra resultatgrenen kan du kontrollere begge ved å kjøre `python3 -B Tools/verify_uc4w.py Documentation/Program` med og uten `rep` sist. Kjør `python3 -B Tools/uc4w_mechanism.py Documentation/Program` for etteranalysen.
* Hver rad i banefilen er ett par, først gjenoppretting (undo), deretter gunstig bytte (swap). Bare free er frie forløp. I seq betyr −1 avsluttet, 0 ingen tålt skade, 1 første retning, 2 andre retning og 3 begge. For S er det bare én retning. first teller fra 1, med 0 for uteblitt treff. Banefilen har observasjoner og hendelsesavtrykk, frø gir full avspilling. I opptellingsfilenes undergrupper er rekkefølgen bytte, kontroll.

| Evidens | Første prøve | Større prøve |
|---|---|---|
| Startverdener | [Blokk 1](UC4W_0_starts.jsonl) og [blokk 2](UC4W_1_starts.jsonl) | [Blokk 1](UC4W_rep_0_starts.jsonl) og [blokk 2](UC4W_rep_1_starts.jsonl) |
| Mulige kutt og faste naboer | [Utvalg](UC4W_cases.json) | [Utvalg](UC4W_rep_cases.json) |
| Enkeltforløp og referanser | [Baner](UC4W_paths.jsonl.gz) | [Baner](UC4W_rep_paths.jsonl.gz) |
| Verdensvise målinger | [CSV](UC4W_worlds.csv) | [CSV](UC4W_rep_worlds.csv) |
| Maskinelle avgjørelser | [Resultater](UC4W_results.json) | [Resultater](UC4W_rep_results.json) |
| Separat opptelling | [Kontroll](UC4W_audit.json) | [Kontroll](UC4W_rep_audit.json) |

[Etteranalyse av mekanisme og varighet](UC4W_mechanism.json) inkluderer egne eksempler og diagnostikk. [Sammenfallende verdener](UC4W_overlap.json) kan kontrolleres med `python3 -B Tools/uc4w_overlap.py Documentation/Program`. Resultatene gjelder de valgte lokale prøvene i UC3 og er ingen generell påstand om selvreparasjon, arv eller fysiske lover.
