# UC4S — hjelper et nabobytte ved neste nedbrytning?

UC4S fant ingen sikker generell fordel for sen trafikk. I 440 parverdener ga bytte mot kontroll 67 mot 64 treff etter felles kutt og 58 mot 61 ved fritt tap, av 3 520 forløp per valg i hvert forsøk. Treff krevde ubrutt U–X, begge ender i aktiv 2-kjerne ved slutt og hopp langs U–X i tikk 13–24 etter tapet. I en ny prøve der A var et blad og B hadde flere naboer, holdt kjernen etter samme kutt ved U i 70 mot 58 av 162 verdener. Gjennom seks endringer holdt den i 245 mot 212 av 1 296 forløp per valg. Begge tidlige mål fikk støtte. Det viser kortvarig lokal motstand ved en bestemt skade. Varig gevinst er uavklart.

[Illustrert rapport](UC4S_illustrated.html) · [PDF](UC4S_illustrated.pdf) · [Hovedprotokoll](UC4S_protocol.md) · [Bekreftelsesprotokoll](UC4S_extension.md)

## Hva var likt da skaden inntraff?

I UC4R så vi tre tilfeller der samme enhet kom tilbake langs en ubrutt forbindelse og flyttet en annen kant på returen. UC4S starter bredere, ved en faktisk utreise fra U til X der endringsenheten flytter U–A til X–A. Vi velger så én av to lovlige returer med samme enhet.

- **Kontroll (undo)** går tilbake til U med A og gjenoppretter grafen fra før utreisen.
- **Bytte (swap)** går tilbake med B. U knyttes til B og X til A. De øvrige forbindelsene er uendret.

Etter begge returer er alle grader, alle enhetsplasseringer, medlemskapet i 2-kjernen og antall lovlige skyv, knopper, kollapser og kutt per enhet identiske. Nabolagene kan være forskjellige. U og X tilhører kjernen. Vi utelukker et enkelt tilfelle av likeverdige naboer beskrevet i protokollen. Vi har ikke fjernet alle mulige grafsymmetrier. Vi pålegger at samme enhet returnerer straks. Resultatet måler ikke hyppigheten av spontane returer. Byttene er heller ikke begrenset til rester med nøyaktig samme historie som i UC4R.

Modellen er UC3 med vekter 4, 1, 2 og 1 for skyv, knopp, kollaps og kutt. Enheter flytter ved lokale endringer. Enhetsantallet er fast. Enhetsindekser og navn på noder brukes til observasjon og avspilling. Ingen koordinater eller hukommelsesvariabler inngår i loven. En kjerne er det som står igjen etter gjentatt fjerning av noder med under to gjenværende naboer i en kopi av grafen. Aktiv krever at en enhet kan bevege seg i samme komponent. En kjerne kan inneholde broer. Kravet om partalls-q fra UC4R inngår ikke her.

## Første prøve med 768 nye verdener

192 separate pilotverdener ble bare brukt til å undersøke tilgjengelighet. Hovedprøven ga 148 par med N=32 og 292 med N=64. Én utreise per verden og åtte fortsettelser per valg. Klokken følger samtlige senere deler av den opprinnelige komponenten. Bare vellykkede endringer gir tikk.

Ved **felles kutt** hopper en annen enhet straks fra D til U og kutter D–U. Begge grener har dermed lik skade. Ved **fritt tap** venter vi inntil 24 tikk på første kutt eller kollaps som fjerner en forbindelse på U eller X. Omplassering ved skyv er utelatt fra selve tapsdefinisjonen. Både tid, skadetype og sannsynlighet for tap kan påvirkes av returen. Ingen tap innen fristen gir null treff. Vi måler den samlede sjansen for tap og senere bruk i denne perioden.

| Primærmål ved 24 endringer etter tap | Bytte | Kontroll | Forskjell i prosentpoeng [95 % intervall] | Bedre / lik / dårligere verden | Ensidig p |
| --- | ---: | ---: | --- | --- | ---: |
| Felles kutt | 67 / 3 520 | 64 / 3 520 | +0,085 [−0,426 til +0,597] | 36 / 369 / 35 | 0,5000 |
| Fritt tap | 58 / 3 520 | 61 / 3 520 | −0,085 [−0,597 til +0,426] | 38 / 360 / 42 | 0,7118 |

Ingen av de to hypotesene om mer sen trafikk fikk støtte. Intervallene tillater små virkninger begge veier. Ved N=32 var tallene 12 mot 19 og 23 mot 23, ved N=64 var de 55 mot 45 og 35 mot 38. Disse er delsummer uten egne beslutningstester.

| Beskrivende regnskap per 3 520 | Felles bytte | Felles kontroll | Fritt bytte | Fritt kontroll |
| --- | ---: | ---: | ---: | ---: |
| Kutt | 3 520 | 3 520 | 1 873 | 1 862 |
| Kollaps | 0 | 0 | 1 171 | 1 189 |
| Ingen lokalt definert skade innen fristen | 0 | 0 | 476 | 469 |
| Full isolasjon senest ved slutt | 211 | 203 | 229 | 213 |
| Ubrutt kant og aktiv kjerne straks etter tap | 1 920 | 1 792 | 1 630 | 1 606 |
| Ubrutt kant gjennom hele oppfølgingen | 886 | 864 | 981 | 949 |
| Dessuten aktiv kjerne ved slutt | 416 | 405 | 528 | 527 |
| Dessuten sen trafikk, primærmålet | 67 | 64 | 58 | 61 |
| Primærmål med sammenhengende kjernemedlemskap fra retur | 34 | 30 | 34 | 38 |

Isolasjon kan overlappe de andre radene. En ubrutt kant kan ha vært utenfor kjernen og kommet inn igjen. Et nytt bånd mellom de samme nodene etter brudd teller aldri som ubrutt.

## Hvorfor undersøkte vi retningen?

Ved felles kutt gir de åtte replikaene alltid samme umiddelbare utfall. I 210 verdener holdt begge valg, i 186 ingen, i 30 bare byttet og i 14 bare kontrollen. I en utforskende gruppe med 142 verdener var A et blad og B hadde minst to naboer. Kuttet rammet U, der B overtok plassen til bladet. Bare byttet holdt i 19 av disse verdenene og bare kontrollen i null. Det var likevel 17 sene treff i hver arm. Vi låste to nye mål og holdt disse dataene utenfor den nye prøven.

**Eksempel fra s32-0204.** U=9, X=35, A=24, B=36, C=37 og D=22. Før kuttet var kjernen i begge grener {9,22,35,36,37}. Etter kuttet beholdt kontrollen trekanten {35,36,37}. U mistet plassen sin fordi naboene utover X var blader. I byttet lå U på firkanten 9–36–37–35–9. Den ga en alternativ vei uten flere forbindelser. Eksemplet forklarer en mulighet, uten å fastslå hvor ofte akkurat denne formen står bak utslaget.

## Ny prøve med blad ut og en annen forbindelse tilbake

Av 1 024 nye starttrær ga 587 et kvalifisert par. Det første paret hadde ønsket retning i 162 verdener, 58 med N=32 og 104 med N=64. Vi søkte aldri etter et nytt par når det første hadde feil retning. Begge mål krever ubrutt U–X og sammenhengende aktivt kjernemedlemskap, uten krav til hopp. Hvert forløp starter med samme kutt D→U.

| Forhåndslåst mål | Bytte | Kontroll | Forskjell i prosentpoeng [95 % intervall] | Bedre / lik / dårligere verden | Ensidig p |
| --- | ---: | ---: | --- | --- | ---: |
| Rett etter kuttet | 70 / 162 | 58 / 162 | +7,407 [1,852 til 12,963] | 17 / 140 / 5 | 0,00845 |
| Gjennom seks nye endringer | 245 / 1 296 | 212 / 1 296 | +2,546 [0,231 til 4,861] | 31 / 115 / 16 | 0,01999 |

Begge tidlige tester fikk støtte. I de 140 verdenene med samme umiddelbare resultat holdt begge valg i 53 og ingen i 87. I størrelsesgruppene var tidlig utfall 27 mot 23 og 43 mot 35, ved seks endringer 95 mot 77 og 150 mot 135. Et bedre resultat ved seks kan skyldes det første forspranget. Det viser ikke i seg selv en langsommere videre nedbrytning.

| Antall endringer etter kutt | 0 | 1 | 3 | 6 | 12 | 24 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Bytte, av 1 296 | 560 | 465 | 341 | 245 | 142 | 78 |
| Kontroll, av 1 296 | 464 | 384 | 286 | 212 | 146 | 67 |

Ved null er hver verden oppført åtte ganger for å vise samme skala. Ved 24 var det 32 mot 29 treff etter den brede definisjonen med sen trafikk, og 13 mot 13 når vi i tillegg krever sammenhengende kjerne. Disse sene observasjonene er beskrivende. Ingen fast levetid for fordelen er påvist.

## Kontroll av målingene

Begge prøver hadde målte null- og positive referanser før frie forløp, åtte rader per arm, oppsett og verden. I hovedprøven beholdt null kanten uten hopp langs den. Positiv laget en trekant og flyttet en forbindelse frem og tilbake. Hvert forsøk ga 0 mot 3 520 treff per arm. I bekreftelsen fjernet null kanten ved en lovlig hendelse før kuttet. Positiv styrket den med en trekant. Begge tidlige mål ga 0 mot 1 296 per arm. Referansene prøver måleprosedyren og sier ingenting om naturlig hyppighet.

Alle 1 792 søk utover piloten og 16 672 frie forløp ble avspilt med samme lov. En egen beregning kontrollerte utvalg, returer og kjerne. Hovedprøven kontrollerte tap fra endringer i nabosett. Oppfølgingen gjenbrukte hendelsesdriveren med separat kjerneobservatør. Identiske, styrte repetisjoner ble kontrollert mot én avspilling per oppsett. 50 016 rader inklusive referanser, ingen sensurering. Hendelseshash, råtall, verdensvise summer og statistiske beslutninger er kontrollert.

Hver protokoll har to ensidige tester med p ≤ 0,025 per mål, positiv nedre grense i separat 95 % intervall og fast minsteutvalg. Eksakt fortegnstest utelater like verdener. Bootstrap trekker hele verdenspar 20 000 ganger innen startstørrelse. Den nye prøven ble valgt etter å ha sett den første. Resultatene skal ikke slås sammen til en generell effekt av bytte.

**Neste beslutning.** Undersøk om byttet bare flytter sårbarheten til X. Krev at samme type kutt kan gjøres på begge sider i begge returgrener. Lås en sidebalansert sammenligning før måling. Følg også om den nye veien bærer trafikk før et nytt tap. Vi har foreløpig ingen påvisning av varig vekst eller selvopprettholdende sløyfer.

## Etterprøving

- Hovedprøve låst i `61f198d513a12ebaff427210ce705b11a8d7dd89`. [Starttilstander](UC4S_starts.jsonl), [forløp](UC4S_paths.csv.gz), [verdener](UC4S_worlds.csv), [resultat og kildehash](UC4S_results.json), [avspilling](UC4S_audit.json).
- Ny prøve låst i `53ebdac8850e40d56ee49b6c645009a3f5fa58bc`. [Starttilstander](UC4S_early_starts.jsonl), [forløp](UC4S_early_paths.csv.gz), [verdener](UC4S_early_worlds.csv), [resultat og kildehash](UC4S_early.json).
- [Kontroll av begge datasett](UC4S_recount.json). Kjør protokollenes kommandoer fra reporoten. For samlet kontroll legg begge resultatsamlinger i én ny mappe og kjør `python3 -B Tools/uc4s_check.py MAPPE`. Ved ny generering sammenlignes dekomprimerte rader fordi gzip kan inkludere klokkeslett.
