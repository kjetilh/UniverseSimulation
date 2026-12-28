# UC4S — retur med bytte før neste lokale tap

Låses før noen utfall. I 192 egne pilotverdener undersøkte vi kun tilgjengeligheten av returer. Henholdsvis 38 av 96 med N=32 og 68 av 96 med N=64 ga både like startmuligheter og en annen enhet som kunne gjøre samme kutt. Pilotbase 309012000000. Ingen pilot inngår i analysen.

## Én naturlig utreise og to lovlige returer

384 nye trær per N=32,64, med N/4 enheter. Frø 309013000000 + 1000 N + i, i=0..383, navn s{N}-{i med fire siffer}. Bruk UC3 uendret, klassevekter 4:1:2:1, fast enhetstall. Søk inntil 4N endringer, 4096 forsøk eller isolasjon. Når et naturlig skyv U→X flytter U–A til X–A, kan samme enhet straks gå tilbake. Kontroll flytter A tilbake. Bytte flytter en annen B fra X til U. B må være forskjellig fra A og U og ikke nabo med U. Utelukk trivielt ombyttbare A,B med likt belegg og identiske nabosett etter at X og hverandre er fjernet.

Etter hver retur kreves identiske grader per node, samme enhetsplassering, samme sett noder i 2-kjernen med både U og X der, og identisk antall lovlige trekk per type for hver enhet. Antallet knopper og kutt er graden. Antallet skyv er antallet ordnede, innbyrdes ukoblede nabopar. Kollaps teller to ved lovlig trekantkollaps, ellers null. Krev felles nabo D av U i de to returgrenene, ulik X, med en enhet som kan kutte D→U. Bruk første slike utreise. Blant ellers kvalifiserte B trekkes én uniformt i sortert liste også ved manglende D. Ved mulig D trekk så uniformt fra sortert liste, første enhet der. Egen Random(verdensfrø + 10^10). Behold U sin komponent etter utreisen og alle senere fragmenter. Ingen ny sjanse i samme verden etter utvalg. Sjekk at kontrollen gjenoppretter grafen, og at byttet endrer akkurat de fire kantmedlemskapene som forventet.

## To forsøk fra samme par

1. Felles skade. Første endring etter returen er det lovlige kuttet D→U i begge grener. Deretter 24 frie endringer.
2. Fritt tap. Første kutt eller kollaps som fjerner en kant på U eller X i de første 24 frie endringene etter returen. Et skyv er omplassering, ikke tap her. Etter tapet følges 24 nye endringer. Ingen slikt tap, eller full isolasjon før slutt, gir null treff og rapporteres også separat. Ingen betinging på at begge grenene opplever tap. Dette målet inkluderer sannsynligheten for tap innen fristen.

Primærutfallet i hvert forsøk er ubrutt U–X fra retur gjennom hele observasjonen, begge ender i aktiv 2-kjerne ved slutt og faktisk hopp langs U–X i endring 13–24 etter tapet. Aktiv krever en bevegelig enhet i samme komponent. Ingen krav til q. Et brudd og en ny forbindelse mellom de samme nodene teller aldri. Kjernen kan tapes og gjenvinnes. Vis også umiddelbart og sammenhengende kjernemedlemskap, ubrutt forbindelse, sluttkjerne, treff med sammenhengende kjerne, tapstype, fravær av tap og isolasjon som beskrivelser. Dette måler en lokal forbindelse, ikke hele komponentens levetid.

## Referanser og beslutning

Før begge frie serier, kjør begge armer og begge forsøk med samme par og åtte repetisjoner i hver referanse. Styr første endring til D→U-kuttet også i det frie tapsforsøkets kalibrering. Null lar returenheten knoppes fra U med X som anker og kollapse tilbake til U tolv ganger. Positiv knopper fra U med X som anker, knopper fra den nyfødte med U som anker og kollapser siste knopp til U. Deretter 21 alternerende skyv over U–X med den eksklusive naboen på U (A eller B). Krev 0 og 1 treff i hver rad i respektive referanser og faktisk ubrutt kant i begge. Disse er kontroller av målingen.

Åtte frie forløp per arm og forsøk. Parvis felles frø fra de første 16 heksadesimale sifrene av SHA-256 over UC4S/{world}/{test}/{mode}/{rep}, test fixed eller free, mode null, positive eller natural, rep=0..7. Avbryt ved 16384 forsøk per bane uten avklaring. Kontroller ved gjenavspilling, separat taps- og kjerneberegning, én avspilling per identisk referanseoppsett og kontroll av hver rad. Bevar kildehash og alle rader. Minst 256 kvalifiserte verdener, 100 per størrelse, ingen sensurering og full referanseseparasjon før hypotesetesting.

Differanse bytte minus kontroll i gjennomsnittlig andel treff per verden. Bruk hele verdenspar, 20 000 bootstrap-trekk med tilbakelegging innen N, Random(28122653) på nytt per test, sorterte indekser 499 og 19499 som separate 95 % intervaller. Støtte for fordel krever positiv nedre grense og eksakt ensidig fortegnstest uten like par med p ≤ 0,025 per forsøk. Motsatt retning rapporteres beskrivende. Et negativt testutfall viser ikke ekvivalens.

Fra reporoten med Python uten optimalisering, kjør `python3 -B Tools/run_uc4s.py NY_MAPPE` og deretter `python3 -B Tools/verify_uc4s.py NY_MAPPE`.
