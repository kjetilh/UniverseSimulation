# UC4E — hvordan unnslipper en ny node sin egen nedbrytning?

I 95 nye bekreftelsesverdener økte andelen nyfødte noder i aktiv 2-kjerne etter 16 lokale endringer fra 22,1 % til 74,7 % da noden fikk en tredje nabo med én endringsenhet på seg. Forskjellen var 52,6 prosentpoeng (95 % intervall 48,8–56,6). Når enheten allerede hadde flyttet, var forskjellen 2,0 prosentpoeng. I en separat prøve med identiske grafer og tre naboer kollapset 3,8 % med én enhet og 28,2 % med to innen 16 endringer.

I UC4E er q antall naboer minus antall enheter på noden. Ved partall er egen kollaps umulig inntil noden er anker for en knopp eller den naboen som ikke mottar enheten ved en annens kollaps. Bare disse to rollene kan skifte pariteten. Egen kollaps krever to sammenkoblede naboer og én enhet på noden. Virkningene gjelder styrte, lovlige inngrep i UC3. Varig selvopprettholdelse og kumulativ vekst står åpne.

[Illustrert rapport med hendelsesforløp](UC4E_illustrated.html) · [Åtte sider som PDF](UC4E_illustrated.pdf)

## UC4E ved senere fødsler etter 16 og 48 lokale endringer

I 79 større verdener fikk en annen enhet lage én knopp. Vi sammenlignet den samme nyfødte noden W med knoppen festet til U–V eller til U–W. Hver gruppe har 632 forløp. Egen kollaps fjerner W. Aktiv kjerne krever W i 2-kjernen og en mulig endring i komponenten. Enheten som kan gjøre trekket kan stå et annet sted enn W.

- Innen 16 endringer kollapset W i 264/632 mot 35/632 forløp. Ved 16 var W i aktiv kjerne i 200/632 (31,6 %) mot 430/632 (68,0 %).
- Ved 48 endringer var W i aktiv kjerne i 84/632 (13,3 %) mot 245/632 (38,8 %).
- Ved 48 endringer var W i aktiv kjerne og også brukt i 66/632 (10,4 %) mot 155/632 (24,5 %). Bruk betyr at W var kilde, mål eller anker for knopp minst én gang ved tikk 25–48. Begge utfall ved 48 er beskrivende.

## Spørsmål og observatør

UC3U fant en liten forskjell etter vekst på gamle og nyere forbindelser i utvalgte tidligere verdener. Her undersøker vi kollapsmekanismen i nye verdener. Denne runden sammenligner plassering av en enhet eller en kant. Den gjentar ikke den gamle alderskontrasten. UC3 bruker det samme tilfeldige treet som startfamilie, N/4 enheter og klassevektene 4, 1, 2 og 1 for skyv, knopp, kollaps og kutt. Alle inngrep går gjennom de lovlige trekkene. Enhetene tillegges ingen nye egenskaper.

W er noden som observeres. Etter hvert kutt beholdes delen med W. Etter en splitt kan delene aldri påvirke hverandre igjen i denne loven. Å utelate trekninger fra andre deler gir samme lokale overgangsfordeling. Vi måler antall vellykkede endringer i W sin del. Klokken måler ikke ventetiden i forsøk eller endringer andre steder.

Aktiv kjerne krever at W inngår i den lokale 2-kjernen og at komponenten fortsatt har en enhet som kan gjøre et trekk. Kjernen finnes ved å fjerne noder med færre enn to gjenværende naboer til resten er stabil. Vi måler ved tikk 16 og 48, og tillater at W går ut og kommer inn igjen. Tap ved kollaps eller inaktivitet er endelig. Bruk krever i tillegg at W var start, mål eller anker for knopp i tikk 9–16 eller 25–48. Nevneren er alltid alle fortsettelser i den aktuelle armen.

## Hvorfor noen noder må gjennom en ekstra endring før de kan kollapse

Velg en node og tell naboene og endringsenhetene som står på den. Trekk det andre tallet fra det første. Vi kaller forskjellen **q**. Observatøren kan regne den ut fra grafen og enhetenes plassering når som helst. Simulatoren trenger verken å lagre q eller å bruke den til å velge trekk.

En ny node starter med to naboer og én enhet. Da er q = 2 − 1 = 1. For å kollapse må noden igjen ha nøyaktig to naboer, med en forbindelse mellom dem, og nøyaktig én enhet på seg. Det krever q = 1. Det motsatte gjelder ikke. En node med tre naboer og to enheter har også q = 1, men kan ikke kollapse.

### Regnskapet for hvert lovlige trekk

| Trekk | Endring i q ved kilden | Endring i q ved målet | Andre berørte noder |
| --- | --- | --- | --- |
| Skyv | 0 | 0 | Naboen som skifter forbindelse beholder graden og dermed q |
| Kutt | 0 | −2 | Ingen |
| Knopp | +2 | Ny node starter med q = 1 | Ankernaboen får +1 |
| Kollaps | Kilden forsvinner med q = 1 | −2 | Kildens andre nabo får −1 |

Ved et skyv mister kilden én forbindelse og én enhet, mens målet får én av hver. Ved kutt mister målet en forbindelse samtidig som enheten kommer dit. Det forklarer forskjellen på null og minus to. Ved knoppskyting får kilden en forbindelse mens enheten drar. Ved kollaps mister begge naboene en forbindelse, men bare den ene mottar enheten. Alle øvrige noder beholder q.

### Hva partall forteller oss

For en eksisterende node kan q bare skifte mellom partall og oddetall når den er anker for en knopp eller den andre naboen ved en kollaps. I begge rollene endres én forbindelse uten at enheten flytter til eller fra noden.

Tenk at en annen enhet bygger en knopp med den nyfødte som anker. Da får den nyfødte en tredje nabo og beholder sin ene enhet. Nå er q = 2. **Før den selv kan kollapse, må den minst én gang til ha en av disse to naborollene.** Skyv og kutt alene kan aldri bringe den tilbake til q = 1.

Dette følger direkte av reglene i UC3. Noden kan likevel miste kontakten med resten av grafen eller falle ut av kjernen. Hvor lenge den forblir del av en aktiv struktur, må måles.

## Fire iterasjoner

1. Vi kartla første fødsel i 32 verdener. Med enheten på W ga tredje nabo 49,6 prosentpoeng høyere andel i aktiv kjerne ved 16. Flytting fra W ved grad to med Y ga 43,0 prosentpoeng. Vi holdt de opprinnelige tersklene og effektene fast i den påfølgende bekreftelsen.
2. I 95 av 96 uavhengige verdener med 16 eller 32 startnoder oppsto en første fødsel. Én verden ble inaktiv før fødsel. Først sammenlignet vi en retur og en flytting med identisk graf. Deretter krysset vi to plasseringer av en ny kant med to plasseringer av samme enhet. I de fire kopiene ble det utført like mange lovlige trekk. Y var alltid koblet til U, med den andre forbindelsen til V eller W. Den styrte sekvensen var avsluttet før målingen startet.
3. I 79 av 80 nye verdener med 64 eller 96 startnoder fant vi en senere fødsel der en annen enhet sto på en av foreldrene. Vi lot den lage Y på U–V eller U–W. Begge valg ga én ekstra kjernenode. Den samme reverseringen gjorde begge starttilstandene identiske. I en separat fri oppfølging valgte vi første fødsel fra og med endring N/2 uavhengig av andre enheter. Den fantes i alle 80.
4. I en ny gruppe på 80 verdener var 79 kvalifisert. Etter at W fikk tre naboer, ble hjelperen plassert på Y eller på W gjennom en reversibel knopp. Da var hver kant og alle øvrige enhetsplasseringer identiske. Målet her var direkte kollaps innen 16, med inaktivitet som konkurrerende utfall. Om enheten står på Y eller W påvirker også hendelsesmulighetene rundt Y.

| Første fødsel, bekreftelsesgruppe | Aktiv ved 16 | Kollapset innen 16 | Aktiv ved 48 | Aktiv og brukt ved 48 |
| --- | ---: | ---: | ---: | ---: |
| Uten Y, enhet på W | 154 | 366 | 58 | 41 |
| Uten Y, enhet på U | 362 | 19 | 139 | 90 |
| W har to naboer, enhet på W | 168 | 378 | 73 | 55 |
| W har tre naboer, enhet på W | 568 | 16 | 264 | 175 |
| W har to naboer, enhet på U | 548 | 16 | 256 | 159 |
| W har tre naboer, enhet på U | 563 | 37 | 241 | 166 |

Alle seks rader har 760 fortsettelser. «Aktiv» i tabellene betegner medlemskap i aktiv kjerne. Uten Y og med enheten tilbake på W ble den opprinnelige grafen og plasseringen gjenopprettet. Av disse 760 kollapset 321 før noe fjernet den umiddelbare kollapsmuligheten. I 165 var den første endringen som fjernet den en ny knopp fra W, i 150 et kutt fra W og i 103 en annen enhets handling. For 21 hadde vi ingen slik overgang ved 16. En egen knopp gir både flytting og flere naboer. Et kutt kan gjøre W til en yttergren.

| Senere fødsler | Aktiv ved 16 | Kollapset innen 16 | Aktiv ved 48 | Aktiv og brukt ved 48 |
| --- | ---: | ---: | ---: | ---: |
| Fri utvikling, 640 forløp | 204 | 245 | 81 | 54 |
| Annen enhet bygger på U–V, 632 | 200 | 264 | 84 | 66 |
| Annen enhet bygger på U–W, 632 | 430 | 35 | 245 | 155 |
| Siste gruppe, én enhet på W, 632 | 405 | 24 | 205 | 150 |
| Siste gruppe, to enheter på W, 632 | 293 | 178 | 126 | 99 |

I fri oppfølging fikk 157 av 640 minst tre naboer innen 16. I 50 tilfeller skjedde det før første avgang fra W. 39 av disse skyldtes et innkommende skyv og 11 en annen enhets knopp. Ved skyv øker både grad og antall enheter. Ved en annens knopp endres bare graden på W. Den siste intervensjonen prøvde virkningen av plasseringen etter slike situasjoner ved identisk graf. Et helt spontant skyv kan endre flere lokale forhold.

I siste gruppe var 177 av 178 kollapser med to enheter skjedd uten forutgående skifte mellom oddetall og partall. Med én enhet hadde alle 24 først skiftet. I en beskrivende etteranalyse av de 178 var første avgang et skyv i 132, kutt i 38 og knopp i 8. Eksempelet i illustrasjonen er valgt i etterkant fra occ64-05, fortsettelse 5. Tallene ved 48 er beskrivelser. I de to siste armene ble henholdsvis 265 og 159 inaktive innen 48. Beskyttelse mot kollaps garanterer ikke vedvarende aktivitet.

## Forhåndsbestemte tester

| Forskjell i prosentpoeng | Estimat | 95 % intervall | Positiv / lik / negativ verden | Ensidig p |
| --- | ---: | ---: | ---: | ---: |
| Tredje nabo med enhet på W | 52,6 | 48,8–56,6 | 94 / 1 / 0 | 5,05 × 10⁻²⁹ |
| Flytting ved to naboer med Y | 50,0 | 45,7–54,2 | 93 / 1 / 1 | 4,80 × 10⁻²⁷ |
| Forskjell mellom de to gradseffektene | 50,7 | 45,5–55,8 | 89 / 3 / 3 | 2,62 × 10⁻²³ |
| Flytting uten Y | 27,4 | 22,5–32,4 | 76 / 16 / 3 | 1,36 × 10⁻¹⁹ |
| Annen enhet knopper på W ved senere fødsel | 36,4 | 32,0–40,7 | 72 / 6 / 1 | 7,84 × 10⁻²¹ |
| Kollaps med to enheter minus én på W | 24,4 | 20,4–28,2 | 65 / 13 / 1 | 9,08 × 10⁻¹⁹ |

De fem første måler forskjell i aktiv kjerne ved tikk 16. Endepunktet i siste rad er kollaps innen tikk 16. Alle estimater bruker differanser mellom armer i samme verden. Tilfeldig strøm er felles innen hvert par. Vi trakk hele verdener stratifisert på startstørrelse 20 000 ganger og brukte separate prosentilintervaller. Fortegnstestene er eksakte, ensidige og utelater like par. Første familie hadde grense 0,0125 per test, og de to oppfølgingsprøvene hadde hver sin grense 0,05. Alle seks består også 0,05/6. Flere utfall fra samme verden gir ikke flere uavhengige verdener.

## Revisjoner, kontroll og tilgjengelige data

[Hovedprotokoll](UC4E_protocol.md) ved 4a116a7a3adc4e5c21487c76814e93a9ce209bd3. [Pilot](UC4E_pilot.json), [bekreftelse](UC4E_confirm.json), [fødsler](UC4E_births.jsonl), [verdener](UC4E_worlds.csv), [forløp](UC4E_paths.csv.gz).

[Senere fødsler](UC4E_extension.md) ved f1dbeab23eeb194d8912515af4878be681706779. Korrigert logging ved 867f4dc84261cb12e78d42007fd031f3252f0780. [Resultater](UC4E_later.json), [fødsler](UC4E_later_births.jsonl), [verdener](UC4E_later_worlds.csv), [forløp](UC4E_later_paths.csv.gz).

[Identisk graf](UC4E_occupancy.md) ved c16fde419bb2f56b78bac529945b35d15e7dc20c. Korrigert logging ved 8604b9865399af1950ef0ec755d08111e21f0bcf. [Resultater](UC4E_occ.json), [fødsler](UC4E_occ_births.jsonl), [verdener](UC4E_occ_worlds.csv), [forløp](UC4E_occ_paths.csv.gz). [Krysskontroll og illustrasjonens råhendelser](UC4E_audit.json).

I hver arm og fase gjennomgikk vi like mange null- og positivforløp som frie fortsettelser før vi åpnet den frie oppfølgingen. Alle referanser ga forventet full separasjon. De styrte referansene kan være identiske på tvers av frø. De måler instrumentet. Alle 27 792 rader ble spilt av eller kontrollert stegvis, inkludert 9 264 frie forløp. Ingen sensurering. Verifikatorene gjenbruker UC3-loven, med egne kontroller av status, oppsett og hendelsesrekkefølge.

Første gjennomspilling avdekket at starten i åtte nullreferanser fra late64-01 ble logget etter første kollaps når lokal og full graf delte objekt. Kun startverdien for q endret seg. I siste prøve var en ekstra indikator for opphørt sårbarhet også logget ved grad tre og to enheter. Dette ble rettet i 632 referanser og 556 frie forløp. Begge forsøk ble kjørt på nytt med de samme frøene. Vi sammenlignet alle rader. Hendelsene, beslutningene og hovedutfallene var uendret. For kildehasher brukes angitt kjørerevisjon for hvert delsett.

**Neste beslutning.** Undersøk om en beskyttet node selv bidrar til å skape flere beskyttede etterkommere før aktiviteten stilner. Mål vedvarende lokal bruk, og sammenlign med like mange lovlige fødsler andre steder. Pariteten er en betinget følge av UC3. Forsøkene gir ingen separat årsaksvirkning av tallet q, ingen bevart fysisk ladning og ingen konklusjon om spontan opprettholdelse av store strukturer.
