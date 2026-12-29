# UC4Y – hjelper en ekstra vei når trafikken selv bryter forbindelser?

I UC4Y overlevde trafikken to sykluser omtrent dobbelt så ofte med to uavhengige veier som med én. I første prøve klarte 496 mot 245 av 14 272 forløp per variant to sykluser. I gjentakelsen var det 460 mot 224 av 13 952. Fordelen ved to sykluser besto begge testene. For tre sykluser var det 39 mot 13 i første prøve og 32 mot 16 i gjentakelsen. Fordelen ved tre sykluser er uavklart fordi den ikke besto den forhåndsbestemte fortegnstesten i gjentakelsen. Veiene kunne dele noder, men ingen forbindelser.

[Illustrert forklaring](UC4Y_illustrated.html) · [Fire sider som PDF](UC4Y_illustrated.pdf) · [Utvalg](UC4Y_sampling.md) · [Protokoll](UC4Y_protocol.md) · [Gjentakelse](UC4Y_replication.md)

## Hva er nytt?

I UC4X så vi at en enhet som flyttet en forbindelse idet den kom frem, kunne åpne en vei for neste tur. Hvis bare ett valg bevarer kontakt etter et kutt, er sammenligningen delvis avgjort på forhånd. Derfor krevde vi nå at begge valg beholdt kontakt og hadde nøyaktig samme korte vei etter tapet. Den ene grafen hadde i tillegg en vei uten noen av de samme kantene.

Vi startet med 8 192 nye verdener og gjentok forsøket i ytterligere 8 192. Henholdsvis 223 og 218 oppfylte kravene. De to prøvene har egne avgjørelser. Vi har ikke lagt dem sammen. I hver verden fulgte vi 64 par av forløp. Tallene gjelder dette utvalget av ankomster med et lovlig alternativ.

## Hvordan trafikken ble målt

En enhet hadde gått fra X til V og videre til U. I to kopier av tilstanden rett før siste hopp lot vi enheten skyve hver sin forbindelse fra V til U. Den samme enheten kuttet så U–V og endte på V. Grafene hadde lik grad ved hver node, samme enheter på samme steder, like mange lovlige trekk per klasse og enhet og den samme unike korteste veien X–W–U. Antall kantdisjunkte veier ble kontrollert med både flyt og eksplisitte kutt på kopier. Begge forsøkene bruker uendrede UC3-regler.

En syklus er et reelt tap fulgt av en ny kryssing. Vi teller en tur bare når én bestemt enhet har besøkt begge endene i rekkefølge, i valgfri retning. Andre enheter kan bevege seg imellom. Vi setter grensen til 48 vellykkede endringer per tur i den opprinnelige komponenten og dens senere fragmenter. En blokkert bevegelse koster ingen tikk. En direkte forbindelse mellom endene avslutter forsøket uten nytt treff.

Etter første og andre treff må siste ledd forsvinne. Når det fortsatt finnes, kutter enheten det ved et lovlig hopp tilbake. Ved kutt eller kollaps på ankomst er tapet allerede skjedd. Da påfører vi ingen ekstra skade. Besøk nullstilles ved hvert tap. Et påført kutt gir aldri uttelling for neste tur. Andre enheter kan fullføre senere turer. Vi har dermed målt gjentatte tap og faktisk transport, med en blanding av spontane og påførte tap. Vi har ikke gjentatt UC4X sitt utvalg basert på et tidligere fall i kjerneskår.

## De låste beslutningene

| Utvalg og mål | To veier | Én vei | Forskjell i prosentpoeng [97,5 %] | Verdener + / lik / − | Tosidig p | Avgjørelse |
|---|---:|---:|---:|---:|---:|---|
| Første, to sykluser | 496 (3,475 %) | 245 (1,717 %) | +1,759 [1,303 til 2,228] | 127 / 59 / 37 | 9,49 × 10⁻¹³ | Økning |
| Gjentakelse, to sykluser | 460 (3,297 %) | 224 (1,606 %) | +1,692 [1,254 til 2,143] | 124 / 63 / 31 | 2,24 × 10⁻¹⁴ | Økning |
| Første, tre sykluser | 39 (0,273 %) | 13 (0,091 %) | +0,182 [0,077 til 0,294] | 29 / 186 / 8 | 0,000753 | Økning |
| Gjentakelse, tre sykluser | 32 (0,229 %) | 16 (0,115 %) | +0,115 [0,007 til 0,222] | 22 / 187 / 9 | 0,02945 | Uavklart |

Forløp som stopper tidlig, står i nevneren. To sykluser inkluderer dem som også klarte tre. Testen bruker forskjell i andel per verden og gir hver verden lik vekt. For tre sykluser i gjentakelsen hadde bare 31 av 218 verdener et utslag i noen retning. Selv om intervallet for gjennomsnittet ligger over null og begge blokker peker samme vei, krevde vi også tosidig fortegnstest med p ≤ 0,025. Den uavhengige prøven besto ikke dette kravet for tre sykluser. Det utelukker ikke en fordel.

## Hvor oppstår forskjellen?

| Trinn | Første, to veier | Første, én vei | Ny, to veier | Ny, én vei |
|---|---:|---:|---:|---:|
| Alle forløp | 14 272 | 14 272 | 13 952 | 13 952 |
| Første kryssing | 3 936 | 2 772 | 3 856 | 2 668 |
| Kontakt etter tapet ved første ankomst | 3 578 | 1 824 | 3 505 | 1 719 |
| Andre kryssing | 496 | 245 | 460 | 224 |
| Kontakt etter tapet ved andre ankomst | 348 | 156 | 322 | 142 |
| Tredje kryssing | 39 | 13 | 32 | 16 |

**Det største skillet er hvor mange som fortsatt har en mulighet.** I gjentakelsen nådde 27,64 % mot 19,12 % frem første gang. Av disse beholdt 90,90 % mot 64,43 % kontakt etter neste tap. Blant forløpene med kontakt kom 13,12 % mot 13,03 % frem neste gang. Første prøve viste tilsvarende 90,90 % mot 65,80 % med kontakt og deretter 13,86 % mot 13,43 % med ny kryssing.

Dette peker mot at to veier holder flere forløp i gang frem til neste forsøk. Gruppene som står igjen etter tap er forskjellige utvalg. De betingede ratene beviser derfor verken likhet eller en ren årsaksmekanisme. Vi målte ingen intensjon hos endringsenhetene.

## Hva tåler tolkningen?

* **Gjenoppbygging.** Når ingen eldre kuttkant får gjenoppstå, klarer 394 mot 183 to sykluser i første prøve og 363 mot 151 i gjentakelsen. Tre sykluser gir 29 mot 7 og 19 mot 8. Den observerte forskjellen krever dermed ikke gjenbruk av brutte kanter.
* **Faktisk skade ved påført kutt.** Dersom hver foregående ankomst må ha etterlatt en kant som kunne kuttes ved et eget hopp, er antall doble treff 243 mot 142 og 222 mot 120. Trippeltreff er 13 mot 5 og 8 mot 4. Alle forløp forblir i nevneren.
* **Felles sårbar node.** I 47 og 45 verdener kunne én indre node skille endene selv med to kantdisjunkte ruter. Her ble det 68 mot 58 og 81 mot 59 doble treff. Uten en slik felles flaskehals var det 428 mot 187 og 379 mot 165. Gruppene har ulik størrelse og kan ha andre forskjeller.
* **Like grader hos de to alternative naboene.** I dette lille delutvalget på 31 og 32 verdener var det 82 mot 38 og 76 mot 41 doble treff. For tre sykluser snudde retningen fra 8 mot 1 til 3 mot 6.
* **Flere enheter i samme komponent.** Da vi krevde minst to enheter ved start, var det 394 mot 194 og 360 mot 176 doble treff. I hele gjentakelsen ble begge turene fullført av samme enhet i 318 av 460 og 143 av 224 doble treff. En ny aktør er altså ikke nødvendig.
* **Spontan forekomst.** I første prøve valgte den frie ankomsten alternativet med to veier i 82 verdener, det med én i 92 og noe annet i 49. I gjentakelsen var det 78, 79 og 61. Vi krevde blant annet at det observerte skyvet ikke opprettet U–X. Disse tallene beskriver utvalgte ankomster. De tester ingen preferanse for flere veier.

Dette er beskrivende kontrollmål. Særlig spørsmålet om en felles sårbar node kom etter at forsøket var planlagt. Vi har sammenlignet to bestemte lovlige skyv. De kan også endre sløyfer, avstander til andre deler og senere muligheter for vekst. Vi har ikke isolert antall veier som eneste mulige forklaring.

## En forbindelse som neste enhet brukte

I verden y64-3144, forløp 12, gikk ankomsten fra 45 via 6 til 15. I begge grafene kuttet vi 15–6. Begge hadde 45–38–15. Da forbindelsen til 36 ble flyttet i stedet for forbindelsen til 73, fantes også 45–97–36–15.

1. Enhet 1 endret forbindelsen til 36 og gikk 45→36→15 med to kutt.
2. Samme enhet gikk 15→51→1→38→104→1→38→45. Ved ankomst flyttet den forbindelsen til 51 fra 38 til 45. Så kuttet vi 45–38.
3. Enhet 0 kom til 45 og fulgte 45→51→15. Den brukte dermed forbindelsen fra forrige ankomst. Ingen tidligere kuttkant måtte gjenoppstå. I det parede forløpet med én vei ble enhetene isolert før første treff.

Dette eksempelet er valgt etterpå. Vi undersøkte hvor ofte en annen enhet faktisk brukte den nyflyttede, uavbrutte forbindelsen på neste fullførte tur. Fra første til andre tur skjedde det i 30 mot 24 forløp i første prøve og 26 mot 28 i gjentakelsen. Fra andre til tredje tur var det 3 mot 4 i første prøve og ingen i gjentakelsen. Eksempelet illustrerer en mulighet, men gir liten støtte til at slik direkte overtakelse forklarer forskjellen.

## Neste beslutning

Prioriter en test der begge ankomster gir to veier uten felles kant. I den ene deler de en sårbar indre node, mens den andre tåler at en hvilken som helst indre node forsvinner. Sjekk først om lovlige og ellers sammenlignbare ankomster finnes i tilstrekkelig antall. Test deretter fri trafikk og lovlige tap som faktisk kan ramme en slik flaskehals. Ikke slett en node utenfor UC3-reglene. Dette kan avklare om virkningen følger av hvor adskilt veiene er.

## Etterprøving og avgrensning

Utvalget ble låst i `be8424a07b1544f150c5cc02b92e1dc512c40fc1`, målingen i `d56ff0de7dade891ef030af7841be8b37eb57da3` og den uavhengige gjentakelsen i `0b3a8d311591a1c29983e98e3714a20abf100a0d`. Gjentakelsen ble planlagt etter første resultat og bruker samme krav. Første prøve ga 27 og 81 verdener i første blokk, 27 og 88 i andre for N=32 og 64. Gjentakelsen ga 33 og 64, 35 og 86. Begge startet fra tilfeldige trær med N/4 enheter. Frie valg brukte UC3-vektene 4, 1, 2 og 1 for skyv, knopp, kollaps og kutt. Intervallene bruker 20 000 trekk av hele verdener innen blokk og størrelse. To utfall var låst på forhånd.

Før fri oppfølging ga styrte referanser nøyaktig null, én, to og tre kryssinger i alle rader i hver arm. Identiske styrte baner ble gjenbrukt innen verden. Alle valgte starter ble spilt om med ordinær motor. Vi kontrollerte 71 360 og 69 760 par inkludert referansene, med egen rekonstruksjon av forbindelser, aktører, besøk og tap. Kopierte referanser ble kontrollert mot den rekonstruerte originalen. Kontroll og forsøk deler motor og statistikkrutine, og kan ha felles feil.

Bruk Python 3.12 med aktive assertions. Fra rot i resultatgrenen kan begge prøvene gjenskapes i tomme mapper. Avtrykket til gzip-filer avhenger også av tidspunktet.

```sh
python3 -B Tools/sample_uc4y.py NY
python3 -B Tools/run_uc4y.py NY
python3 -B Tools/verify_uc4y.py NY
python3 -B Tools/repeat_uc4y.py REP
python3 -B REP/Tools/sample_uc4y.py NY2
python3 -B REP/Tools/run_uc4y.py NY2
python3 -B REP/Tools/verify_uc4y.py NY2
python3 -B Tools/uc4y_analysis.py
```

Den siste kommandoen leser arkiverte resultater. For direkte kontroll av dem brukes Documentation/Program som mappe i første verifikator. For gjentakelsen kopieres de fire arkivfilene med rep_ for starter, baner, verdener og tester til en egen mappe med rep_ fjernet fra filnavnet. Bruk verifikatoren under REP på denne mappen. I banefilene er rekkefølgen én og to veier. goal=null betyr fri bane. Hvert hopp har aktør, type, kilde, mål og eventuell medflyttet nabo eller anker. Tvunget kutt vises med forced og følger av siste hopp. Det er utelatt fra listen over frie hendelser.

| Evidens | Første | Gjentakelse |
|---|---|---|
| Utvalg | [Starter](UC4Y_starts.jsonl.gz) | [Starter](UC4Y_rep_starts.jsonl.gz) |
| Enkeltforløp | [Hopp](UC4Y_paths.jsonl.gz) | [Hopp](UC4Y_rep_paths.jsonl.gz) |
| Per verden | [CSV](UC4Y_worlds.csv) | [CSV](UC4Y_rep_worlds.csv) |
| Kontroller og beslutninger | [JSON](UC4Y_results.json) | [JSON](UC4Y_rep_results.json) |
| Separat opptelling | [Kontroll](UC4Y_audit.json) | [Kontroll](UC4Y_rep_audit.json) |

[Trinnvis analyse, undergrupper, eksempel og maskinell gjentakelsesstatus](UC4Y_analysis.json). Resultatene gjelder disse syntetiske grafene og tre avgrensede sykluser.
