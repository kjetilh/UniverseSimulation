# UC3U — når bygger ny vekst på en gammel forbindelse?

I 876 av 2048 arkiverte UC3I-forløp overlevde minst én gammel kant begge tapene og inngikk i alle tre vekstkjernene. I 181 av disse 876 brukte en knopp en slik kant etter minst ett av tapene. Bare 4 av 876 brukte samme arvede kant etter begge tap. I 207 valgsituasjoner fra 31 verdener prøvde vi begge anker fra samme node. Etter 16 lokale endringer var den nye noden i kjernen i 26,07 % med arvet anker og 27,01 % med nyere anker, vektet likt per verden. Forskjellen var −0,94 prosentpoeng (95 % bootstrapintervall −1,67 til −0,24). Vi fant ingen fordel ved å velge arvet kant. Nabovalget endrer også lokal topologi, så forsøket isolerer ingen virkning av alder alene.

## Fra overlevelse til bruk

En knopp oppstår når en enhet lager en ny node koblet til begge endene av én eksisterende kant. Vi kaller den kanten ankeret. UC3I fulgte gamle kanter fra en tidligere kjernetopp ved hjelp av nodepar og fødselstikk. Når en kant brytes, kan en senere forbindelse mellom samme to noder aldri overta identiteten.

Her fulgte vi hver faktisk knopp etter første og andre registrerte fall, frem til og med neste vekstpassering. I denne opptellingen krevde vi at den valgte kanten også oppfylte hele UC3Is arvekrav. Hver rad teller forløp, uansett antall knopper.

| Arkivert forløp | Bevart rest | Omkoblet rest | Til sammen |
| --- | ---: | ---: | ---: |
| Alle naturlige fortsettelser | 1024 | 1024 | 2048 |
| Bekreftet kantarv | 430 | 446 | 876 |
| Knopp på arvet kant etter første tap | 39 | 52 | 91 |
| Knopp på arvet kant etter andre tap | 54 | 47 | 101 |
| Minst ett av de to intervallene | 87 | 94 | 181 |
| Begge intervaller, også med ulike arvede kanter | 6 | 5 | 11 |
| Samme arvede kant i begge intervaller | 2 | 2 | 4 |

I verden m32-1000213, bevart arm, fortsettelse 24, ble kanten 8–17 dannet ved verdenstikk 58. Etter tapene skjøt det nye knopper fra node 8 med anker 17 ved lokale tikk 8 og 10. To av de fire eksemplene gjaldt kanter dannet under simuleringen. De to andre fantes fra start. Hvor ofte en enhet fikk tilgang til kanten, og om den hadde alternative naboer, påvirker antallet treff. De fire tilfellene er en observasjon av gjentatt bruk.

## To mulige valg fra nøyaktig samme graf

Ved første aktuelle knoppskyting med reelt valg i hvert forløp gjenskapte vi grafen rett før enheten valgte nabo. Den ene kanten hadde overlevd siden den gamle toppen og inngått i alle vekstkjerner hittil. Den andre hadde oppstått etter oppsettet. Begge var nå i 2-kjernen. Utvalget brukte bare fortiden. Også forløp som aldri fullførte neste vekst, kunne bidra. Derfor er de 207 valgene et annet utvalg enn de 181 observerte treffene.

Vi fant 94 valg i bevart arm og 113 i omkoblet arm. Begge kopiene brukte samme enhet, samme utgangsnode og samme nyfødte node. Den ene nye forbindelsen endte hos forskjellige naboer. Begge knoppene la umiddelbart til én kjernenode. Deretter fulgte vi de vanlige overgangene i den opprinnelige enhetens komponent. En isolert linje før tikk 16 ga bom. Nodens medlemskap ble målt ved tikk 16, med mulighet for å gå ut av kjernen og komme inn igjen.

| Utfall for den nyfødte noden | Arvet anker | Nyere anker |
| --- | ---: | ---: |
| I kjernen ved tikk 16 | 3312 | 3419 |
| Fjernet ved kollaps | 5316 | 5164 |
| Skilt fra den fulgte linjen | 1833 | 1841 |
| Fortsatt i linjen, utenfor kjernen | 2787 | 2824 |
| Alle naturlige fortsettelser | 13248 | 13248 |

Tabellen teller hvert forløp likt. Hovedestimatet gir hver av de 31 verdenene samme vekt, fordi antall valg varierer og flere valg deler samme verden. Vi trakk 64 par per valgsituasjon med felles tilfeldig strøm i hvert par. I 7 verdener gikk forskjellen i favør av arvet kant, i 20 i favør av nyere kant og i 4 var den null. Den forhåndsregistrerte ensidige fortegnstesten for fordel av arvet kant ga p = 0,997. Ingen sensurering. Begge ankergrupper ga 0 av 13248 i nullreferansen og 13248 av 13248 i positiv referanse før den naturlige oppfølgingen.

## Hva kan forklare retningen?

Etter at vi så resultatene, undersøkte vi den motsatte retningen. En tosidig fortegnstest ga p = 0,019. Estimatet var mellom −1,05 og −0,76 prosentpoeng når vi tok ut én verden om gangen. Ved startstørrelse 32 var det −0,47 prosentpoeng og ved 96 var det −1,13. I gjennomsnitt per verden var det 0,86 prosentpoeng flere kollapser av den nyfødte noden ved arvet anker. Tallene beskriver hvordan forskjellen fordeler seg. De er etteranalyser av de samme 31 verdenene.

Kollaps er tillatt når enheten er alene på en node som har nøyaktig to naboer med kant mellom seg. Alle knopper starter i akkurat den situasjonen. Valget av anker kan påvirke hvor raskt omgivelsene endrer den. UC3 ser bare grafen og enhetene. En gammel forbindelse og en nyere forbindelse kan ha forskjellig plass i grafen. Resultatet gjelder konsekvensen av å velge mellom dem i disse tilstandene. De nye fortsettelsene er trukket fra tidligere studerte verdener.

**Neste beslutning.** Undersøk i nye verdener om den nyfødte noden rekker å få en tredje nabo før den kollapser, og hvor ofte enheten beveger seg videre før kollaps. Lås retningen og sammenligningen på forhånd. En slik måling kan avklare om den observerte forskjellen følger av lokal beskyttelse mot kollaps. Gjentatt bruk av en gammel kant alene gir ikke grunnlag for å konkludere med kumulativ vekst.

## Etterprøving

[Protokoll](UC3U_protocol.md) · [Resultat og hasher](UC3U_result.json) · [Etteranalyser](UC3U_diagnostics.json) · [Alle arkivobservasjoner](UC3U_observations.csv) · [Startgrafer og valg](UC3U_choices.jsonl) · [Alle nye forløp](UC3U_followups.csv.gz) · [Verdensvise resultater](UC3U_worlds.csv).

Måleprogram og protokoll ble fryst ved de86f1fa6f2cc6229e52f9c33119a0fba8fdf7b8. En separat verifikator rekonstruerte uttrekket fra alle 2048 arkivforløp med en egen registrering av kantfødsler, kontrollerte alle 207 valg og spilte av 79488 nye forløp med samme UC3-lov og en separat beregning av kjernen. For å reprodusere fra reporoten med Python 3.12 kan du bruke et nytt resultatmål.

~~~sh
out=$(mktemp -d)/trial
python3 -B Tools/run_uc3u.py --out "$out"
python3 -B Tools/verify_uc3u.py "$out"
python3 -B Tools/uc3u_diagnostics.py
~~~

Den siste kommandoen leser de publiserte radene i repoet.
