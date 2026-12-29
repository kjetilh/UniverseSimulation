# UC5A – kan én enhet åpne en vei for en annen etter tap?

I UC5A kom en annen endringsenhet oftere frem etter tapet når den første etterlot en ekstra vei på to hopp. Første prøve ga 4 744 mot 3 411 av 9 152 forløp per variant. Gjentakelsen ga 4 546 mot 3 327 av 8 768. Fordelen gjentok seg. Med like mange korte veier ga lavere mot høyere grad på mellomnoden 2 016 mot 1 869 av 4 672 og 2 187 mot 1 958 av 4 864. Fordelen ved lavere grad er uavklart.

[Illustrert rapport](UC5A_illustrated.html) · [PDF](UC5A_illustrated.pdf) · [Protokoll](UC5A_protocol.md) · [Utvalg](UC5A_sampling.md)

Den ekstra veien ga omtrent 14 flere ankomster per hundre starter, selv om en like kort vei allerede fantes i begge varianter. Vi så også overtakelser i 205 av 2 048 nye verdener der ingen hopp eller tap ble påført.

## Fra bruk til virkning

UC4Z viste at trafikk kunne bygge om veiene mens den gikk. Vi visste fortsatt ikke om en endring gjort av én enhet faktisk hjalp en annen. Hvis vi bare ser på vellykkede turer og finner en ny forbindelse, vet vi ikke hva som ville skjedd uten den. Vi tok derfor to kopier før et bestemt hopp og fulgte **samme mottaker** i begge.

1. Etter en spontan bevegelse står A på V og B på X. Vi velger B før vi vet noe om utfallet. B står ikke på V og har ingen direkte forbindelse til verken V eller målet U.
2. A hopper til U. Den flytter ett endepunkt på en forbindelse fra V til U. I første kopi blir V–b til U–b, i den andre blir V–c til U–c. Så kutter A forbindelsen U–V ved å hoppe tilbake. Begge grafene henger fortsatt sammen.
3. Vi slipper alle enhetene fri under vanlige UC3-regler. Bare Bs første ankomst ved U innen 48 vellykkede endringer teller. En annen enhet kan komme først uten at målingen avsluttes. Om U forsvinner, alle isoleres eller tiden går ut, blir det null. Alle starter blir stående i nevneren.
4. I tillegg leser vi av om Bs siste hopp gikk over akkurat den forbindelsen som A flyttet. Den må ha stått uten avbrudd fra As hopp til B bruker den. Et kutt ved selve ankomsten godtas. En kant som forsvant og kom tilbake, føres separat.

Begge kopier beholder den gamle veien X–W–U. Lengden på korteste vei er to i begge. B har de samme naboene ved start. Hver node har lik grad på tvers av kopiene, og hver enhet har samme plassering og like mange lovlige valg av hver type. Ingen enhet får informasjon om et mål, andre aktørers historie eller grafens utforming utover de vanlige lokale valgene. Alle navn og markeringer er observatørens.

**Ekstra vei.** Bare b er nabo til X. Ved å flytte forbindelsen til b lager A en ekstra vei X–b–U for B. Kontrollvalget gir også U en ny forbindelse, men c ligger ikke ved X. Denne sammenligningen tester om plasseringen av den etterlatte forbindelsen gjør en forskjell.

**Like mange korte veier.** I et annet utvalg er både b og c naboer til X. Begge varianter får én ny vei på to hopp. Vi sammenligner valget av b, som har færre forbindelser, med c, som har flere. Ingen node endrer grad mellom kopiene. Vi varierer hvilken av de to som knyttes til U.

## Forsøksstørrelse og måleregler

Vi lot 14 336 nye verdener begynne som tilfeldige trær på 32 eller 64 noder med henholdsvis 8 eller 16 enheter. Vi valgte første kvalifiserte anledning i hver verden og trakk ett alternativpar og én mottaker. For ekstra vei kvalifiserte 286 og 274 av 1 024 verdener i de to prøvene. For like mange korte veier kvalifiserte 146 og 152 av 6 144. Hver kvalifisert verden ga 32 par med felles tilfeldighetsstrøm innen paret. Utvalgene har ulike frø og er holdt adskilt.

Før de frie forløpene målte vi to styrte referanser fra de samme startparene, i begge varianter og med samme antall rader. Når A dannet og fjernet en knopp 24 ganger og B sto stille, var det null treff. Når B tok to kutthopp langs den gamle veien, nådde den alltid frem. Begge kontroller ga null bruk av den nye forbindelsen. Kontrastene mellom referansene ga 0 og ±1 som planlagt. Deterministiske baner ble gjenbrukt for referanseradene og gir ingen ekstra statistisk informasjon.

Den uavhengige observasjonen i testen er verdenen. Vi tester forskjellen i treffandel b minus c. Kravet er en tosidig eksakt fortegnstest med p ≤ 0,025 uten uavgjorte verdener, et 97,5 % intervall helt på samme side av null og samme retning i begge blokker. Vi trakk 20 000 nye utvalg av hele verdener innen størrelse og blokk. Hver sammenligning må bestå alle krav i to prøver. Det er bare samlet ankomst som avgjør. Tall for bestemte ruter og undergrupper er beskrivende.

## To forsøk i to uavhengige prøver

| Måling | Valg b | Valg c | Forskjell i prosentpoeng [97,5 %] | Verdener + / lik / − | Tosidig p | Utfall |
|---|---:|---:|---:|---:|---:|---|
| Ekstra vei, første | 4 744 (51,84 %) | 3 411 (37,27 %) | +14,57 [13,07 til 16,06] | 248 / 15 / 23 | 7,81 × 10⁻⁴⁹ | Fordel |
| Ekstra vei, ny | 4 546 (51,85 %) | 3 327 (37,94 %) | +13,90 [12,26 til 15,56] | 232 / 15 / 27 | 7,94 × 10⁻⁴² | Fordel |
| Lavere grad, første | 2 016 (43,15 %) | 1 869 (40,00 %) | +3,15 [0,92 til 5,31] | 86 / 10 / 50 | 0,00256 | Uavklart |
| Lavere grad, ny | 2 187 (44,96 %) | 1 958 (40,25 %) | +4,71 [2,38 til 7,01] | 89 / 15 / 48 | 0,000581 | Fordel |

For ekstra vei fikk vi +14,62 og +14,51 prosentpoeng i de to blokkene i første prøve, så +14,57 og +13,22 i gjentakelsen. Med like mange korte veier var første blokk i første prøve svakt negativ, −0,10 prosentpoeng, mens andre var +5,75. Selv om begge p-verdier er små og begge intervaller positive, krever den låste regelen også samsvar mellom blokkene. Derfor er den andre sammenligningen samlet uavklart.

## Hvor kommer forskjellen fra?

| Ekstra vei sammenlignet med kontroll | Første b | Første c | Ny b | Ny c |
|---|---:|---:|---:|---:|
| Ankomst innen 12 endringer | 2 444 | 1 500 | 2 304 | 1 446 |
| Ankomst innen 24 | 3 768 | 2 522 | 3 563 | 2 458 |
| Ankomst innen 48 | 4 744 | 3 411 | 4 546 | 3 327 |
| Siste hopp over As bevarte forbindelse | 1 420 | 205 | 1 383 | 227 |
| Siste hopp over samme nodepar etter gjenåpning | 111 | 21 | 109 | 28 |
| Fremme uten at U–V ble reparert | 4 111 | 2 750 | 3 861 | 2 651 |
| Fremme før A gjorde en ny endring | 661 | 419 | 581 | 346 |

Alle rader har de opprinnelige 9 152 eller 8 768 startene som nevner. Radene overlapper. Den nye forbindelsen kan også brukes i kontrollen, for eksempel etter en lengre tur. I første prøve var det 1 333 flere ankomster med ekstra vei. Forskjellen var 1 215 over den bevarte forbindelsen og 118 på alle andre måter. I gjentakelsen var tallene 1 219, fordelt på 1 156 og 63. Denne oppdelingen viser hvor forskjellen ligger. Den sier ikke hvilke enkeltforløp som ville lykkes uten den nye kanten.

Når begge valg ga like mange korte veier, gikk henholdsvis 558 mot 514 og 636 mot 487 ankomster over den bevarte forbindelsen. Det er altså mulig å observere overtakelse selv om vi ikke sikkert har vist at den ene plasseringen gir flere ankomster totalt.

### Hvor direkte var overtakelsen?

I 250 mot 16 forløp i første prøve og 224 mot 19 i gjentakelsen kom B frem over As bevarte forbindelse før A gjorde en eneste ny endring etter tapet. Andre enheter kunne bevege seg i mellomtiden. Dette er en opptelling av to samtidige vilkår blant alle starter. Vi har ikke stanset A.

I den illustrerte rapporten viser vi verden `309100000000-32-00016`, forløp 17. Vi valgte etterpå et kort eksempel hvor B bruker den bevarte forbindelsen uten at A må gjøre noe mer, og der kontrollen ikke lykkes. A flytter 6–38 til 49–38 og kutter 49–6. B forlater 50, som kollapser i hoppet til 38. Deretter bruker B 38–49. Ved ankomsten flytter B selv en forbindelse til 46. I kontrollen flyttet A forbindelsen til 29. B gikk via 38 til 48 og nådde aldri 49 innen grensen.

### Andre forskjeller ved start

I 44 og 48 verdener i ekstra-vei-forsøket hadde b og c også samme grad som hverandre. Der var ankomsttallene 742 mot 512 av 1 408 og 876 mot 604 av 1 536. Vi kontrollerte også verdener med likt maksimalt antall veier uten felles kanter fra X til U. I disse 150 og 171 verdenene ble det 2 624 mot 2 023 av 4 800 og 2 966 mot 2 315 av 5 472. Vi fant altså samme retning selv der kapasiteten var lik.

Ved gradssammenligningen er lik grad utelukket av designet. Med lik kapasitet var det 1 944 mot 1 798 i 142 verdener og 2 162 mot 1 944 i 151. Ingen av delutvalgene er egne beslutningstester.

## Oppstår det også spontant?

Vi fulgte i tillegg 2 048 nye verdener uten å gripe inn. Denne analysen ble lagt til etter hovedforsøket. Vi brukte grunnfrø 309140000000 pluss 100000 N og indeks 0–1023. Vi tok første tilfelle innen 4N endringer eller 4096 forsøk der A skyver en forbindelse V–b til U–b og ved sin neste vellykkede bevegelse kutter U–V på vei tilbake. Andre kan bevege seg i mellomtiden. U–V og U–b må stå uavbrutt frem til kuttet.

Etter tapet fulgte vi hele verdenen i inntil 48 endringer. Enhver annen enhet som sto utenfor U ved tapet kunne telle ved sin første ankomst til U. Vi registrerte om minst én av dem brukte det fortsatt bevarte leddet b–U. Ved bortfall av U eller full isolasjon stoppet vi. Startene er bredere enn i det parede forsøket. Verken mottakerposisjon, alternativ skyvemulighet eller lengde på gammel vei er krav her.

| Størrelse | Nye verdener | Fant skyv og tap | Annen enhet nådde U | Via bevart ledd |
|---|---:|---:|---:|---:|
| 32 | 1 024 | 965 | 322 | 108 |
| 64 | 1 024 | 1 023 | 269 | 97 |
| Totalt | 2 048 | 1 988 | 591 | 205 |

I 205 av 2 048 verdener observerte vi minst én slik overtakelse. Det er 10,3 % av de 1 988 som hadde det aktuelle tapet. Vi gjenskapte alle kvalifiserte forløp og kontrollerte ankomstene mot kantene i loggene. Dette er et eksempel på spontan forekomst. Andelen må ikke sammenlignes direkte med de kontrollerte ankomstsannsynlighetene.

## Tolkning og neste forsøk

Forsøket viser at ett lovlig valg kan øke sannsynligheten for en annen enhets senere ankomst, selv etter at den første enheten har kuttet forbindelsen den reiste langs. At effekten er stor her, kan henge sammen med at B allerede står i nærheten. Å flytte en annen forbindelse endrer også andre ruter. Vi kan ikke skille alle disse virkningene eller generalisere til vilkårlige mottakere.

Det er fortsatt åpent om dette varer mer enn ett ledd. Neste prøve bør følge tre forskjellige enheter A, B og C fra samme start. Tell hvor ofte B overtar og selv etterlater en forbindelse som C bruker etter neste tap. Behold også starter hvor B aldri kom frem. Da kan vi måle om en fordel går videre, uten å velge bare kjedene som allerede lyktes. UC5A dokumenterer ingen langsiktig seleksjon, hukommelse hos enhetene eller fysisk naturlov.

## Etterprøvbarhet

[Utvalget](UC5A_sampling.md) ble fryst i `c32d6f17af1d07ae73955a21a01d5c2db5aecc9e`. [Protokollen](UC5A_protocol.md) og forsøkskoden ble fryst i `254596a5232c04aa96ffd61929bf9639cff5df88` før fri oppfølging. Begge prøvene bruker samme motor og statistikk. Felles modellfeil kan derfor ramme begge. Alle kvalifiserte starter og hver 256. verden ble kontrollert med ordinær motor. Frie baner ble gjenskapt fra frø og lest av en separat observatør med egne kantsett og enhetsposisjoner. Statistikken ble beregnet på nytt med samme funksjon.

| Arkiv | Første prøve | Gjentakelse |
|---|---|---|
| Utvalg og startgrafer | [JSONL](UC5A_a_starts.jsonl.gz) | [JSONL](UC5A_b_starts.jsonl.gz) |
| Hendelser og kontroller | [JSONL](UC5A_a_paths.jsonl.gz) | [JSONL](UC5A_b_paths.jsonl.gz) |
| Verdensresultater | [CSV](UC5A_a_worlds.csv) | [CSV](UC5A_b_worlds.csv) |
| Beslutninger og avtrykk | [JSON](UC5A_a_results.json) | [JSON](UC5A_b_results.json) |
| Avspillingskontroll | [JSON](UC5A_a_audit.json) | [JSON](UC5A_b_audit.json) |

[Samlet avgjørelse og delutvalg](UC5A_analysis.json) · [Fri observasjon](UC5A_natural.json) · [Frie hendelser](UC5A_natural.jsonl.gz)

I loggene er rekkefølgen b, c. Hver hendelse angir aktør, handling, kilde, mål og eventuell medflyttet nabo eller anker. Indekser starter ved null. Feltet `inherit` måler direkte bruk av den uavbrutte kanten ved første ankomst. `restored` gjelder et gjenåpnet nodepar. `cap_b` og `cap_c` i CSV stopper ved tre. I analysen beregnes full kapasitet før kravet om lik verdi brukes.

For ny kjøring fra prosjektroten med Python 3.12 og aktive assert-kontroller, velg en ny utdatakatalog. De to siste kommandoene leser det arkiverte materialet. Sammenlign dekomprimerte data, CSV og testverdier. Gzip-tidsstempler kan endre filavtrykk.

```sh
python3 -B Tools/sample_uc5a.py out
python3 -B Tools/run_uc5a.py out
python3 -B Tools/verify_uc5a.py out
python3 -B Tools/observe_uc5a.py out
python3 -B Tools/check_uc5a_natural.py
python3 -B Tools/uc5a_analysis.py > archived-check.json
```
