# UC4P — hvor langt rekker lokal beskyttelse?

I UC4P var en ny forbindelse til W etterfulgt av flere direkte, beskyttede og brukte etterkommere. I 254 nye parverdener økte andelen forløp med minst én slik etterkommer fra 112/4064 (2,76 %) til 191/4064 (4,70 %). Forskjellen var 1,94 prosentpoeng (95 % intervall 1,18–2,71). En etterkommer må fødes i tikk 1–24, brukes i tikk 25–48 og ved 48 være beskyttet i en aktiv 2-kjerne. For hele startkomponenten var antallet kvalifiserte nye noder 1130 mot 1145 på 4064 forløp per arm. Samlet økning er ikke påvist. Ved identisk graf ga flytting av én enhet ingen sikker forskjell. UC4P viser en lokal effekt av festepunktet. Varig reproduksjon og netto vekst står åpne.

[Illustrert rapport](UC4P_illustrated.html) · [PDF](UC4P_illustrated.pdf) · [Protokoll](UC4P_protocol.md) · [Maskinlesbare testresultater](UC4P_results.json)

Hovedtreffet krever verken at W var beskyttet akkurat da barnet ble født, eller at bruken kom etter barnets beskyttelse. Virkningen gjelder valget av festepunkt ved start. De strengere kravene til rekkefølge er undersøkt beskrivende i etterkant.

## Hva betyr det å føre beskyttelse videre?

En endringsenhet kan lage en knopp på en eksisterende forbindelse. Den hopper fra kilden til en ny node. Den andre enden av forbindelsen kalles ankeret. Vi regner begge som foreldre til den nye noden. Disse ordene beskriver hendelser i loggen. Nodene har ingen lagret slekt, posisjon, verdi eller alder.

Som i UC4E er q antall naboer minus antall enheter på noden. En nyfødt har to naboer og én enhet, altså q = 1. Egen kollaps krever akkurat disse antallene og at naboene er forbundet. Når q er et partall, er slik kollaps sperret til pariteten skifter. Enhetene trenger aldri å beregne q.

Beskyttelsen må oppstå på nytt for hvert barn. Forelderens q blir aldri kopiert. En kilde som lager en knopp får én ny forbindelse og mister én enhet. Da øker q med to og pariteten er uendret. Ankeret får én ny forbindelse og beholder sine enheter. Er ankeret beskyttet før fødselen, mister det beskyttelsen i selve fødselen. En passiv nabo ved kollaps skifter også paritet. En oddetallsnode kan ha andre grunner til at kollaps er umulig.

## Hva er det som bevares?

La P være antall noder med partalls-q. Skyv og kutt bevarer P så lenge begge sider av et kutt følges. Ved både knopp og kollaps er nøyaktig én eksisterende node passiv nabo. Dens paritet skifter. Noden som skapes eller fjernes er oddetallig. P øker derfor med én hvis den passive naboen var oddetallig før trekket, og synker med én ellers. Følgelig endres antall oddetallsnoder ved knopp med 0 eller +2, og ved kollaps med 0 eller −2. Dette følger av UC3 og er kontrollert i hendelsesforløpene. Antallet beskyttede noder er ikke konstant. Partall beskytter heller ikke mot å miste kjernen eller kontakten med aktive enheter.

## Fire oppsett

Alle 256 verdener startet fra uavhengige frø, halvparten med 64 noder og halvparten med 96. Vi beholdt UC3 med 4, 1, 2 og 1 som klassevekter for skyv, knopp, kollaps og kutt. Etter minst N/2 endringer fulgte vi første fødsel fritt i hver verden. I de samme verdenene søkte vi også etter første fødsel med en annen enhet på en forelder. 126 små og 128 store verdener kvalifiserte til par. Begge utvalg ble låst før videre utvikling. Den frie gruppen har et annet utvalg og er kun beskrivende.

W ble født på kanten mellom U og V. En ekstra enhet på U laget Y. Vi sammenlignet lovlige sekvenser av tre trekk som endte i følgende tilstander.

| Oppsett | Naboer til Y | Enheter på W | Hjelperen står på | q på W |
| --- | --- | ---: | --- | ---: |
| Kontroll (other) | U og V | 1 | Y | 1 |
| Hjelp (help) | U og W | 1 | Y | 2 |
| To på W (double) | U og W | 2 | W | 1 |

Den første sammenligningen måler effekten av å velge W fremfor V. Den endrer også muligheten til å bruke W som anker. Den siste sammenligner samme graf med forskjellig enhetsplassering. Den endrer også bevegelsesmulighetene på Y. Ingen av sammenligningene varierer tallet q isolert.

Vi fulgte alle delene av W sin opprinnelige komponent gjennom 48 vellykkede endringer, også etter splitt eller kollaps av W. I UC4E fulgte klokken bare W sin gjenværende del. Endepunktene kan derfor ikke sammenlignes direkte med UC4E. En komponent er aktiv hvis en enhet i den kan gjøre et trekk. Dens 2-kjerne er det som står igjen etter gjentatt fjerning av noder med færre enn to gjenværende naboer. Bruk betyr at noden var kilde eller mål ved et hopp, eller anker ved en knopp. W eller Y fra oppsettet telles aldri som barn. En terminal graf fryses. Antall som stanset før 48 var 923 i kontroll, 803 ved hjelp, 816 med to på W og 780 i fri observasjon. De inngår i nevnerne.

## Resultater fra de fire låste testene

| Utfall | Kontrollverdi | Hjelp | Forskjell og 95 % intervall | Positiv / lik / negativ verden | Ensidig p | Beslutning |
| --- | ---: | ---: | --- | --- | ---: | --- |
| Forløp med direkte treff ved W | 112 | 191 | +1,94 prosentpoeng [1,18, 2,71] | 95 / 119 / 40 | 0,00000124 | Støttet |
| Treff ved W eller V samlet | 276 | 330 | +13,29 per 1000 forløp [2,95, 23,87] | 88 / 99 / 67 | 0,05394 | Ikke påvist |
| Treff i hele startkomponenten | 1130 | 1145 | +3,69 per 1000 forløp [−15,50, 22,64] | 107 / 45 / 102 | 0,39105 | Ikke påvist |
| Forløp med direkte treff, identisk graf, to mot én på W | 187 | 191 | +0,10 prosentpoeng [−0,69, 0,89] | 72 / 108 / 74 | 0,59799 | Ikke påvist |

Alle fire sammenligningene har 4064 forløp per arm. Første og siste rad teller forløp med minst ett treff. De to midterste teller forskjellige noder, også flere i ett forløp. Hver verden teller én gang med 16 fortsettelser og felles tilfeldig strøm innen hvert par. Vi trakk hele verdener innen hver startstørrelse 20 000 ganger. Separate prosentilintervaller gjelder middelverdiene. Fortegnstestene undersøker retningen mellom verdener og utelater like par. Hver test krevde positiv nedre intervallgrense og ensidig p ≤ 0,0125. I andre rad er gjennomsnittsforskjellen positiv med et intervall over null, men retningen er for ujevn til å bestå den forhåndsbestemte testen. Ingen av de tre usikre utfallene fastslår likhet.

## Hvor oppstår forskjellen?

| Forløp med minst én direkte etterkommer som oppfyller kravet | Kontroll | Hjelp | To på W | Fri observasjon |
| --- | ---: | ---: | ---: | ---: |
| Alle forløp | 4064 | 4064 | 4064 | 4096 |
| Født ved W i 1–24 | 1274 | 1963 | 1766 | 1180 |
| Også beskyttet ved 48 | 273 | 464 | 402 | 217 |
| Også i aktiv kjerne ved 48 | 136 | 222 | 213 | 105 |
| Også brukt i 25–48, direkte treff | 112 | 191 | 187 | 86 |
| Direkte treff og W beskyttet i aktiv kjerne i samme komponent | 42 | 78 | 77 | 29 |
| Direkte treff som selv fikk beskyttet barn i aktiv kjerne | 19 | 21 | 15 | 10 |

De to nederste radene er separate tilleggskrav til direkte treff. For den siste må neste barn bli født i 25–48. Den krever ingen senere bruk av dette barnet. Et slikt barn kan ha oppstått før den direkte etterkommeren ble beskyttet.

Det største skillet i hyppighet viser seg allerede ved fødsel, 31,35 % mot 48,30 %. Blant forløp med en fødsel nådde 8,79 % mot 9,73 % helt frem. Dette er en beskrivende oppdeling. Fødselsutvalget er selv et resultat av inngrepet og kan ikke identifisere en isolert virkning etter fødselen.

Fra kontroll til hjelp økte antallet kvalifiserte direkte barn fra 119 til 210, altså 91 flere noder. Nye noder ved V uten W gikk fra 157 til 120 (−37), og resten fra 854 til 815 (−39). Netto blir det 15 flere. Oppdelingen er forenlig med at plasseringen av vekst endres. Den beviser ingen fast mengde vekst eller at ett bestemt treff erstattet et annet.

I begge startstørrelser var direkte treff hyppigere ved hjelp. Ved N = 64 var tallene 60 mot 105 av 2016, ved N = 96 var de 52 mot 86 av 2048. Når V var oddetallig før inngrepet, startet kontroll og hjelp med samme P. Der var det 64 mot 116 direkte treff i 1920 forløp per arm. Ved partall på V startet hjelp med to flere beskyttede noder. Der var tallene 48 mot 75 av 2144. Dette er beskrivende undergrupper.

## Var W beskyttet ved selve fødselen?

Her telles ulike direkte barn som oppfylte alle kravene, fordelt etter rollen og tilstanden til W rett før fødselen. En kilde har enheten som lager knoppen. Et anker er den andre forelderen.

| W ved fødselen | Kontroll | Hjelp | To på W | Fri observasjon |
| --- | ---: | ---: | ---: | ---: |
| Beskyttet kilde | 8 | 91 | 14 | 5 |
| Ubeskyttet kilde | 72 | 27 | 143 | 61 |
| Beskyttet anker | 10 | 74 | 10 | 6 |
| Ubeskyttet anker | 29 | 18 | 32 | 22 |
| Alle direkte barn med treff | 119 | 210 | 199 | 94 |

Ved hjelp til W hadde 165 av 210 slike barn en beskyttet W ved fødselen. Med to enheter på W var tallet 24 av 199. Barna kunne nå endepunktet fra begge typer start. Dette er en beskrivelse av dem som lyktes og kan ikke brukes til å beregne sannsynligheten for å lykkes per fødsel.

## Hva kom først? Etteranalyse av 576 forløp

For å se om en ny node virkelig leder enheter etter at den er blitt beskyttet, spilte vi alle direkte treff på nytt. Blant de 191 forløpene med treff etter hjelp hadde 125 minst ett slikt barn som var kilde eller mål i tikk 25–48 etter sitt siste skifte til partall. I kontrollen gjaldt det 81 av 112 treff. Et strengere krav om sammenhengende beskyttelse fra og med tikk 24 og et senere hopp ga 45 og 28 forløp. Disse tallene er ikke nye bekreftelsestester.

I den frie gruppen hadde 86 av 4096 forløp direkte treff, og 10 av disse fikk til sammen 10 forskjellige kvalifiserte barn i neste ledd. Første opptelling ga 11 foreldre–barn-forbindelser. I p96-11, fortsettelse 3, var node 119 barn av to kvalifiserte foreldre. Etteranalysen teller nå hvert barn én gang, slik hovedtestene gjorde fra starten. Bare to av de 10 ble født etter at opphavsnoden i mellomleddet hadde fått sin siste beskyttelse. Ingen av disse to startet med en W som var beskyttet rett før mellomleddet ble født. Ved hjelp til W var tallene 21 forløp, 22 barn og fire født etter at mellomleddet fikk sin siste beskyttelse. I de fire var også W beskyttet rett før fødselen av mellomleddet. I to av dem var det yngste barnet kilde eller mål for et nytt hopp etter eget siste skifte til partall. Dette skjedde i p64-02, fortsettelse 5, og p96-110, fortsettelse 14. Sen fødsel gir lite observasjonstid. Ingen frekvens av varig videreføring kan leses ut av disse ettervalgte kriteriene.

### En rest blir brukt på nytt

I det fritt utviklede eksempelet p64-117, fortsettelse 9, ble node 78 født ved 72 i tikk 11. Den mistet forbindelsen til 18 allerede i tikk 12. I tikk 23 brukte enheten på 72 den gjenværende forbindelsen til 78 for å lage 79. Da 79 kollapset til 78 i tikk 24, stod enheten på en beskyttet yttergren med q = 0. I tikk 28 skapte den node 82 på forbindelsen tilbake til 72. Ved 48 stod trekanten 72–78–82 fortsatt, og alle tre hadde partall. Endringsenhetene var på 80 og 87. 72 var oddetallig da 78 ble født. Eksempelet er valgt i etterkant og viser en mulig vei fra rest til ny struktur. Det viser ingen ubrutt kjede av beskyttede foreldre.

## Etterprøving og neste beslutning

Forhåndsregistreringen og begge avspillingsprogrammene ble låst ved 045864cd302945eac45a58f5c576d9a488becb21. Referansene ble målt med samme oppsett og antall som ordinære fortsettelser i hver arm før disse ble åpnet. Null ga 0 av 16 288 treff, positiv ga 16 288 av 16 288. Alle tre antallsmål skilte også 0 fra 1. De styrte referansene er deterministiske. En separat verifikator rekonstruerte 256 prefikser, alle 16 288 stokastiske fortsettelser og ett spor per start og referansemodus. Den sammenlignet samtlige 48 864 rader med frø, hendelseshasher, indikatorer og summer. Et separat program regnet ut de fire testene fra verdenstallene. Ingen forløp nådde forsøksgrensen.

[Starttilstander](UC4P_births.jsonl) · [Forløp](UC4P_paths.csv.gz) · [Verdener](UC4P_worlds.csv) · [Avspillingskontroll](UC4P_audit.json) · [Oppdeling og kontrollberegning](UC4P_summary.json) · [Tidspunkter](UC4P_timing.json) · [Tredje node og illustrasjon](UC4P_chain.json)

Etter hovedprogrammene i protokollen kan kontrollberegning og etteranalyse gjentas med `python3 -B Tools/summarize_uc4p.py RESULTAT`, `python3 -B Tools/uc4p_timing.py RESULTAT` og `python3 -B Tools/uc4p_chain.py RESULTAT`.

**Neste beslutning.** Test en forbindelse som har overlevd at noden falt ut av kjernen. Sammenlign lovlig gjenbruk med en like tilgjengelig annen forbindelse. Gi alle nye noder samme antall endringer etter fødsel før måling. Krev at den nye kjernen leder enheter etter at den er blitt beskyttet, og tell samtidig tap av eldre aktiv struktur. Slik kan vi skille ny aktivitet fra lokal flytting av vekst.
