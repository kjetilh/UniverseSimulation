# UC4R — kan en gjenværende forbindelse få en ny oppgave?

I UC4R laget samme enhet på U en ny node Y med feste på den gamle resten X eller på kjernenaboen V (kontroll). I 454 parverdener fikk vi 223 mot 235 treff på Y og 11 987 mot 12 223 treff totalt i 7 264 forløp per valg. Ingen sikker fordel. I en separat bekreftelse med 286 nye parverdener fikk vi 316 mot 55 treff på X og 53 mot 3 med et faktisk hopp langs ubrutt X–U i 4 576 forløp per valg. Treff krever hopp i tikk 25–48 etter siste paritetsskifte og partalls-q i aktiv 2-kjerne ved 48. Begge lokale utslag fikk støtte. Dette viser lokal reaktivering ved valgt vekststed. Varig vekst og selvopprettholdende sløyfer er fortsatt åpne spørsmål.

[Illustrert rapport](UC4R_illustrated.html) · [PDF](UC4R_illustrated.pdf) · [Første protokoll](UC4R_protocol.md) · [Uavhengig oppfølging](UC4R_extension.md)

## Hva endret vi?

I UC4P fikk vi flere aktive etterkommere nær et valgt festepunkt uten sikker økning i hele komponenten. Her starter vi etter et naturlig tap. X har falt ut av 2-kjernen og beholdt bare forbindelsen til U. Vi observerer den til det første lovlige paret finnes mens denne tilstanden varer. Kjernen er det som står igjen når man gjentatte ganger fjerner noder med under to gjenværende naboer fra en kopi av grafen.

Vi lager to fortsettelser fra samme tilstand. En enhet på U danner en knopp Y og hopper til Y. Den eneste forskjellen mellom sluttgrafene etter fødselen er Y–X (rest) eller Y–V (kontroll). Begge bevarer X–U. X og V er like sannsynlige ankere gitt U og knopp, har samme enhetsbelegg og samme paritet på q. Begge valg tilfører én uavhengig syklus. X er et blad og V er allerede i kjernen. Valget endrer derfor også graden og mulighetene for senere lokale hendelser. Det isolerer ikke en effekt av fortiden, minne, alder eller bevaring mot sletting av X–U.

Ved fødsel går X rett inn i kjernen i restarmen. For en tom X går q = antall naboer minus antall enheter fra 1 til 2. Kollaps krever to naboer koblet til hverandre og én enhet på noden, altså q = 1. Partall beskytter mot direkte kollaps. Skyv og kutt bevarer pariteten. Ved knopp og kollaps kan den passive naboen skifte paritet. Partall er verken tilstrekkelig for aktivitet eller vern mot fragmentering. Ingen variabel for beskyttelse, koordinater, alder eller identitet styrer loven. Observatøren bruker identifikatorer til å følge forløp og bryte likhet ved utvalg. Antallet enheter er fast i denne kandidaten.

## Første prøve

Vi undersøkte 512 nye starttrær med 32 eller 64 noder og N/4 enheter. Første kvalifiserende par fantes i 209 og 245 verdener. I 232 tilfeller kunne vi starte straks, i 222 måtte vi vente. I 444 par var begge ankerne tomme, i 10 hadde begge én enhet. Vi fulgte hver av de to fødslene med 16 frie fortsettelser og parvis felles strøm av tilfeldige tall. UC3 har vekter 4, 1, 2 og 1 for skyv, knopp, kollaps og kutt. Fra fødsel følges alle delene av U sin opprinnelige komponent i 48 faktiske endringer, også etter oppsplitting. Ved full isolasjon stopper utviklingen med null treff (1 647 mot 1 670).

Et treff er én distinkt node med partalls-q ved slutt, i en 2-kjerne i en komponent med minst én bevegelig enhet. Det må ha skjedd et hopp fra eller til noden i tikk 25–48 strengt etter siste paritetsskifte siden fødselen. Uten skifte teller hele vinduet. Kjernemedlemskap kreves ved slutt, ikke gjennom hele vinduet. Et passivt anker teller aldri som hopp. Enheten trenger ikke stå igjen på noden.

| Låst mål | Rest | Kontroll | Differanse og separat 95 % intervall | Bedre / lik / dårligere verden | Ensidig p |
| --- | ---: | ---: | --- | --- | ---: |
| Treff på Y per 7 264 | 223 | 235 | −0,165 prosentpoeng [−0,661 til +0,344] | 101 / 244 / 109 | 0,73267 |
| Treff i alt per 7 264 | 11 987 | 12 223 | −0,03249 per forløp [−0,07214 til +0,00716] | 204 / 29 / 221 | 0,80869 |

Ingen av målene viser sikker fordel. I 170 par av fortsettelser traff bare restarmen på Y, i 182 bare kontrollen og i 53 begge. Resultatet er ingen ekvivalenstest.

### Hvor forsvant det umiddelbare forspranget?

Summer av aktive kjernestørrelser var 71 824 i begge grupper før inngrepet, 86 352 mot 79 088 rett etter og 57 935 mot 57 471 ved slutt. Av de faktiske treffene kom 5 942 mot 6 444 fra noder i den opprinnelige kjernen (−502) og 6 045 mot 5 779 fra øvrige noder (+266). Øvrige omfatter både gamle noder som X og nye noder. Regnskapet gir −236 totalt. Det fastslår ingen mekanisme som flytter aktivitet.

Det utforskende målet X ga 476 mot 137 treff. X–U var bevart uten avbrudd i 2 201 mot 3 055 forløp, altså sjeldnere i restarmen. Både X-treff og ubrutt forbindelse forekom i 232 mot 41 forløp. En ubrutt forbindelse kan være ubrukt. Derfor låste vi en ny prøve med et direkte krav om ferdsel.

## Uavhengig bekreftelse på nye frø

Av 320 nye verdener ga 293 et par. Sju falt fra fordi ankerne hadde enheter. Ingen ble erstattet. Det gjensto 136 verdener med startstørrelse 32 og 150 med 64. Begge mål bruker alle 4 576 frie forløp per arm, inkludert de 906 mot 948 som endte tidlig ved full isolasjon. Vi valgte aldri ut bare forløp med bevart kant.

| Låst mål | Rest | Kontroll | Differanse i prosentpoeng og 95 % intervall | Bedre / lik / dårligere verden | Ensidig p |
| --- | ---: | ---: | --- | --- | ---: |
| Treff på X | 316 (6,91 %) | 55 (1,20 %) | +5,704 [4,895 til 6,534] | 161 / 112 / 13 | 6,17 × 10⁻³⁴ |
| X-treff med ubrutt og brukt X–U | 53 (1,16 %) | 3 (0,07 %) | +1,093 [0,809 til 1,399] | 49 / 236 / 1 | 4,53 × 10⁻¹⁴ |

Det andre målet krever hopp langs X–U i samme sene vindu etter siste skifte på X og ubrutt kant gjennom alle 48 endringer. Det er en delmengde av første mål. Begge fikk støtte. Ved N = 32 var tallene 136 mot 29 og 20 mot 2. Ved N = 64 var de 180 mot 26 og 33 mot 1. Begge X og Y fikk treff i 27 mot 2 forløp. Samlet fikk vi 8 310 mot 8 181 treff. Disse tilleggstallene er beskrivende. Fortegnet på samlet forskjell skiftet mellom prøvene.

### Hva kom tilbake?

I 8 mot 1 forløp var det kvalifiserende hopp begge veier. Etterpå spilte vi av alle ni mot lagrede hendelseshashverdier. Samme enhet gikk begge veier i hvert av dem. Ved første retur flyttet den samme forbindelse tilbake i seks forløp og en annen i tre. Dette er en observasjon fra få tilfeller. En tur og retur på én kant er ingen påvisning av en selvopprettholdende sirkulasjon.

I r32-319, rest, replika 2, knoppes Y (42) på kanten U (15) til X (41). I tikk 3 dannes også 43 på denne kanten. Y kollapser i tikk 10. I tikk 47 går enhet 6 fra U til X og flytter U–25 til X–25. I tikk 48 går den tilbake og flytter X–43 til U–43. Samme enhet ender på samme sted, med bytte av to naboer og uendrede grader sammenlignet med tikk 46. Dette eksemplet er valgt i etterkant.

## Kontroll og beslutning

Før hver fri prøve kjørte vi styrte, lovlige nullforløp og positive forløp i samme oppsett med 16 fortsettelser per arm og verden. I første prøve ga null 0 Y-treff og 0 treff totalt i begge armer. Positiv ga 7 264 Y-treff og 10 992 treff totalt i hver. I den andre prøven ga null 0 for begge mål og positiv 4 576 for begge i hver arm. Deterministiske kopier er en målerkontroll. De gir ingen ekstra uavhengige verdener.

Alle 832 søk og alle 23 680 frie fortsettelser ble avspilt med samme overgangslov og separat beregning av målene baklengs. Én avspilling per deterministisk oppsett ble kontrollert mot alle kopiene. Ingen sensurering. I hver prøve bruker vi verdensvise parforskjeller, 20 000 bootstrap-trekk stratifisert på startstørrelse og eksakt ensidig fortegnstest uten like par. For hvert av to mål per prøve kreves minst 128 parverdener, full referanseseparasjon, ingen sensurering, nedre grense over null og p ≤ 0,025. Intervallene er separate. Signifikansen gjelder den angitte modellen og utvalget.

**Neste forsøk bør skille et rent tilbakeskritt fra et bytte av naboer.** Velg naturlige tilfeller der begge returer er lovlige etter samme utreise. Ved ett valg flyttes samme forbindelse tilbake, ved det andre en annen. Match sluttgrader, plassering av enheter, antall hopp og mulighet for videre vekst. Mål om de berørte delene fortsatt bærer trafikk gjennom et nytt tap. Ta med forløp uten nytt tap i regnskapet. Om like muligheter ikke kan oppnås, må vi først måle hvor denne sammenligningen er mulig.

## Reproduksjon

- Første låsing i Git `6f106840374e99eea6d9c8d75c9208ad1c094940`. [Starttilstander](UC4R_starts.jsonl), [forløp](UC4R_paths.csv.gz), [verdener](UC4R_worlds.csv), [resultater og kildehash](UC4R_results.json), [avspilling](UC4R_audit.json) og [ny opptelling](UC4R_summary.json).
- Ny låsing etter første prøve i Git `79e1351b187866b59642a03cca8123cbd564eb5e`. [Starttilstander](UC4R_confirm_starts.jsonl), [forløp](UC4R_confirm_paths.csv.gz), [verdener](UC4R_confirm_worlds.csv) og [resultater, kontroll og kildehash](UC4R_confirm.json).
- Bruk protokollene fra reporoten med Python 3 uten optimalisering i nye resultatmapper. Kjør deretter `python3 -B Tools/summarize_uc4r.py FØRSTE_MAPPE` og `python3 -B Tools/uc4r_recount.py ANDRE_MAPPE` for å beregne testene på nytt og se returene. Gzip-tid kan endre filhash ved regenerering. Sammenlign de dekomprimerte radene og hendelseshashene.
