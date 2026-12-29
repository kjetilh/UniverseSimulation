# UC4W — reparasjon og spredning før oppfølging

Utvalg låst ved f5ece4c5880f1b0e61b9a59b4d9abdb59316bb66. Tidligere UC4V ble brukt til å prøve ut sammenlignbare starttilstander, ingen fremtid i UC4W er brukt. To uavhengige blokker. Begge analyseres samlet med lik vekt per kvalifisert verden og vises separat. Registrer frafall og ingen etterfylling.

## R. Gjenoppretting etter sammenlignbart tap

Velg alle startpar med 2 mot 0 eller 1 i prøvene fra samme D. Krev samme lovlige kutt med samme aktør, kilde og mål i begge armer, uten å bryte trekanten U–X–D eller flytte returenheten fra U. Behold minst én enhet på D. Krev ubrutt U–X i aktiv 2-kjerne og identisk skårvektor etterpå for begge kuttretninger fra D, med minst én sårbar retning. Trekk ett kvalifisert kutt uniformt over sorterte (aktør, mål) per verden. Ingen fremtid sees. Dette måler om den tidligere robuste tilstanden oftere når 2 fra lik sårbarhet. Det kreves ikke at kontrollen falt i skår. Beskriv separat par der også kontrollen falt. Kontroller også like kjernemedlemmer og trekkprofiler etter tap.

Primært utfall er første tilbakekomst til 2 innen 12 lokale endringer, før første brudd på U–X, tap av aktiv kjerne for U–X eller bortfall av en av de to faste prøvekantene D–U og D–X. Etter tapet er all utvikling fri UC3. Vis også om en reparasjon holder gjennom to påfølgende tikk, hvor ofte D er besatt ved første gevinst og om det opprinnelige kuttet da er reversert.

## S. Ny beskyttelse på en nabokant

Bruk uskadede startpar. La H være U eller X. Frys felles nabokanter H–V i aktiv kjerne og felles prøvekant V–W på utsiden. V og W skal begge ligge utenfor U,X,D,A,B. Mål om H–V blir værende i aktiv 2-kjerne når V–W fjernes på en kopi. Registrer alle slike ordnede tripler og umiddelbare forskjeller. Trekk ett uniformt blant sorterte tripler som var sårbare i begge armer etter retur. Primært utfall er første tålelige prøve innen 12 endringer, før første tap av aktiv H–V eller brudd i H–V eller V–W. U–X trenger ikke overleve. Vis også gevinst innen begges felles tid med U–X, gevinst i begges felles observerbare tid for naboen, og andel som holder to videre endringer. Registrer om første gevinst fortsatt finnes ved samtidig fjerning av U–X på kopi og om prøvekanten da har en enhet ved et endepunkt. Dette er en lokal effekt av returvalget, ikke bevis for en bestemt transportmekanisme.

## Felles måling

Prøvekutt er topologiske målinger. Fjern bare på kopier uten å flytte enheter, også når aktøren ikke er der. En aktiv 2-kjerne krever en enhet i komponenten som kan gjøre en endring. Sammenhold med lovlig dynamisk kutt når aktuelt. Alle faktiske kutt og alle hopp i banene er lovlige UC3, aktøren fortsetter fra mål. Følg komponenten valgt ved retur og alle senere fragmenter. Tikk er én vellykket endring. Ingen gjenåpning av lukkede vinduer, ingen utelatelse av tap eller isolasjon. 32 par per verden og mål, felles tilfeldighetsstrøm innen par, separate strømmer for R og S. Frø som i utvalgsplanen med etiketter R eller S for utvalg og R/i eller S/i for oppfølging, i=0..31. Inntil 14 tikk for varighetskontroll. Stopp ved uavklart bane etter 16 384 forsøk. Sjekk avspilling og separat kjerneberegning.

Før fri oppfølging skal samme måler skille styrt kjent tap og kjent gevinst på samme startpar, armer og repetisjoner. Null kutter målkanten (fra U via X om nødvendig). Positiv knopper en trekant på målkanten, etter lovlig vei til X ved behov. Identiske styrte referanser kjøres én gang per start og arm og gjentas med identisk bane. Krev 0 og 1 for alle primære referanseutfall og kjente differanser 0, +1, −1.

## Beslutning

To primærmål, R og S. Paret forskjell i andel treff per verden, bytte minus gjenoppretting. Minst 60 verdener per mål, minst 20 i hver blokk og 15 per størrelse samlet. Tosidig eksakt fortegnstest uten like verdener med p ≤ 0,025 og 97,5 % verdensbootstrap (20 000 trekk, stratifisert på blokk og størrelse, Random(29122641), indekser 249 og 19749) helt i samme retning. Krev i tillegg samme retning på blokkmidlene. Begge målerne vurderes separat. Ingen likhetskonklusjon ved uavklart resultat. Tilleggsmål er beskrivende.

Kjør python3 -B Tools/sample_uc4w.py NY_MAPPE og python3 -B Tools/run_uc4w.py NY_MAPPE.
