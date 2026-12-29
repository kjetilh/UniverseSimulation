# UC4X – kan en enhet krysse når omveien også ryker?

UC4X fulgte faktiske omveier etter at begge variantene mistet vern. Av 4 672 forløp per variant ga bytte 478 første kryssinger og kontroll 415. Etter enda et kutt kom en ny kryssing i 18 av 4 672 med bytte og 12 av 4 672 i kontrollen. Ingen av de to testene påviste en fordel ved bytte. I alle 30 doble treff var det en annen enhet som fullførte den nye kryssingen. Bare én av de 30 første rutene sto hel ved ankomst. En etteranalyse viste at ankomsthoppet åpnet en reservevei i 21 av de 30 tilfellene.

[Illustrert rapport](UC4X_illustrated.html) · [PDF](UC4X_illustrated.pdf) · [Utvalg](UC4X_sampling.md) · [Protokoll](UC4X_protocol.md)

## Hva vi undersøkte

En forbindelse kan inngå i en robust utseende kjerne og likevel være eneste vei mellom to deler. I UC4W falt begge variantene i skår i bare sju verdener i den større prøven. Vi trengte flere slike par og en måte å følge hvem som faktisk kom over.

Vi undersøkte 131 072 nye verdener. I 146 av dem fant vi to lovlige returer fra samme tilstand som oppfylte alle kravene. I kontrollen ble den gamle forbindelsen lagt tilbake. Ved bytte flyttet den samme enheten en annen forbindelse på returen. Før skaden tålte bytte to av to mulige prøvekutt fra felles nabo D og kontrollen ett. Å tåle et prøvekutt betyr at U–X fortsatt inngår i en aktiv 2-kjerne på kopien der vi fjerner en av D sine to forbindelser til endene. En 2-kjerne står igjen når noder med færre enn to naboer skrelles bort gjentatte ganger.

1. **Reelt tap av vern.** Samme enhet kuttet samme forbindelse utenfor trekantens kanter i begge grafene. Begge falt til null. De hadde samme kjernemedlemmer og samme antall lovlige trekk per klasse og enhet. Fallene var ulike i størrelse.
2. **Tap av direkte vei.** Enheten som hadde gjort returen, kuttet U→X og sto dermed på X. Begge hadde like mange lokale trekk per enhet og en omvei via D. Fjernet vi én av de to kantene langs omveien på en kopi, mistet endene kontakten i alle 292 starter. Vi tester bruk av en eksisterende omvei og eventuell videre ombygging. UC3 kan ikke gjenforene komponenter som har mistet all kontakt.
3. **Første kryssing.** Vi fulgte akkurat denne enheten fra X til U innen 48 frie endringer. Andre enheter kunne flytte forbindelser underveis. Gjenoppstått U–X avsluttet forsøket uten treff. Vi teller også ankomst via et hopp som selv fjerner en forbindelse.
4. **Nytt tap på ruten.** Hvis siste kant V–U fortsatt fantes, kuttet samme enhet U→V. Først nå startet en ny klokke. Vi krevde at én enhet besøkte begge endene, i valgfri retning, innen 48 nye endringer. Den kunne være en annen enn før. Begge kuttkantene U–X og V–U måtte være kontinuerlig borte. Det tidligere skadekuttet utenfor trekanten var ikke sperret. Ingen påførte skadehopp ga treff.

Det første og det siste målet er asymmetriske med hensyn til hvem som får krysse. Begge krever en ubrutt historie for én aktør mellom endene. Vi teller endringer i den valgte komponenten og alle dens senere fragmenter, også når en annen aktør beveger seg. Et blokkert forsøk teller ikke. Faser ender også ved bortfall av endepunkt, full isolasjon eller utløpt tidsvindu.

## Primærresultater fra 146 verdener

Hver verden ga 32 par med felles tilfeldighetsstrøm innen paret. Begge målene har 4 672 forløp per variant i nevneren. Nye kryssinger krever også første treff og et faktisk nytt kutt.

| Mål | Bytte | Kontroll | Forskjell i prosentpoeng [97,5 %] | Verdener + / lik / − | Tosidig p | Avgjørelse |
|---|---:|---:|---:|---:|---:|---|
| Første kryssing | 478 (10,23 %) | 415 (8,88 %) | +1,35 [0,28 til 2,46] | 65 / 37 / 44 | 0,0549 | Uavklart |
| Begge kryssinger | 18 (0,39 %) | 12 (0,26 %) | +0,13 [−0,15 til 0,43] | 15 / 121 / 10 | 0,4244 | Uavklart |

Den første forskjellen var positiv i begge blokker (+1,47 og +1,18 prosentpoeng). Intervallet lå også over null. Den låste regelen krevde i tillegg en tosidig fortegnstest med p ≤ 0,025. Denne testen spør hvor mange verdener som peker i hver retning, uten at store utslag teller mer. Den besto ikke. For doble treff var forskjellene +0,15 og +0,10 prosentpoeng, med hele 121 like verdener. Ingen av resultatene fastslår likhet.

## Hvor ble det av trafikken?

| Observasjon | Bytte | Kontroll |
|---|---:|---:|
| Første treff innen 12 endringer | 164 | 158 |
| Første treff innen 24 | 329 | 274 |
| Første treff innen 48 | 478 | 415 |
| Alle kanter på den første turen finnes ved ankomst | 64 | 52 |
| Siste kant kan kuttes | 282 | 258 |
| U og X henger fortsatt sammen rett etter det nye kuttet | 83 | 73 |
| Ny kryssing etter kuttet | 18 | 12 |
| Ny kryssing fra samme ankomst uten påført nytt kutt | 49 | 41 |

Radene om hel rute og kuttbar siste kant er to ulike krav. Enheten kan komme frem selv om en tidligere kant allerede er borte. Av 893 første treff skjedde 287 ved et kutt og 66 ved kollaps. I disse 353 var siste kant allerede borte. De øvrige 540 ankomstene var skyv. Bare her kunne vi gjøre det nye kuttet. Det skilte endene umiddelbart i 384 tilfeller. I 156 beholdt grafen kontakt, og i 30 av disse kom en ny kryssing. Disse 30 forekom i 26 ulike verdener. Summene over begge varianter er beskrivende og inneholder avhengige baner.

Fra de samme 540 ankomstene fikk vi 90 nye kryssinger uten tvunget kutt, mot 30 med kutt. I ti tilfeller lyktes begge. Uten kuttet kunne siste kant brukes igjen. Inngrepet flytter også enheten og påvirker fremtidige valg. Denne sammenligningen isolerer ikke virkningen av bare å fjerne en kant.

## En annen enhet fullførte neste tur

Samtlige 30 andre kryssinger ble fullført av en annen enhet. Aktøren som kuttet U→V, må selv tilbake til en ende før den kan starte en ny kryssing. Vi kan derfor ikke slutte at andre enheter er bedre eller samarbeider. I 14 andre kryssinger besøkte enheten en node født etter det nye kuttet.

Bare 116 av de 893 første turene hadde alle brukte kanter til stede ved ankomst. Bare én av disse 116 ga også en ny kryssing etter kuttet. Tre av de 30 andre turene sto hele ved sin egen ankomst. Ingen hadde begge rutene hele ved hver sin ankomst. En kant som er borte og kommer tilbake innen ankomst teller som til stede. Dette er en romslig kontroll av om en rute består.

I en strengere etteranalyse prøvde vi hvert enkelt brukt ledd på hver sin kopi av de 116 intakte rutene. I sju med bytte og to med kontroll beholdt endene kontakt uansett hvilket ledd vi fjernet. Ingen av disse ni ga en ny kryssing etter det faktiske kuttet. Det lille utvalget kan ikke avgjøre om slik reserve hjelper.

## Når selve ankomsten endrer grafen

Her begynner etteranalysen. På kopier testet vi om det fantes en vei uten V–U rett før og rett etter det siste skyvet til U. Før skyvet fantes en slik vei i 36 av 540 tilfeller. Etterpå fantes den i 156. Alle de 36 beholdt den, og 120 fikk den i selve ankomsthoppet. Blant de 30 doble treffene skjedde det i 21. Det er dermed mulig å skape en reserve akkurat idet man bruker en forbindelse.

Vi gjennomførte alle lovlige skyv med samme enhet, kilde og mål på kopier, etterfulgt av samme kutt. Vi holdt utenfor valg som straks ville gjenopprettet U–X. I 309 av 540 var det mer enn ett gjenværende valg. I 94 av disse avgjorde den medflyttede forbindelsen om kontakten ble bevart. Det forekom 38 bevarte og 56 tapte kontakter i de 94 observerte ankomstene. Bare fem av de 30 doble treffene var i denne gruppen. I 20 av de 30 fantes bare ett tillatt valg etter avgrensningen. Ingen av disse målingene viser at enhetene foretrekker gunstige valg.

### Ett forløp der bare ett av tre valg beholdt kontakten

Verden x64-14909, bytte, forløp 1 er valgt etterpå. Tallene er observatørens navn på noder. Første enhet gikk 63→69→0. Mens den sto på 69, flyttet en annen enhet forbindelsen til 63 fra 69 til 1. Ved ankomst til 0 kunne den første enheten flytte med seg forbindelsen til 1, 13 eller 79. Den flyttet 1. Nå fantes 0–1–63. Begge andre valg ville skilt endene ved kuttet 0→69.

En annen enhet gikk deretter 0→1→35→1→63. Den kuttet selv 0–1 ved avreise. Enheten nådde 63 selv om første del av ruten var borte. Dette viser hvorfor en opptelling av mulige veier i ett bilde ikke beskriver all faktisk trafikk.

## Hva som bør prøves nå

Hold fast på ankomster der to lovlige skyv gir ulike utfall. Trekk begge på kopier før noen fortsettelser ses. Sammenlign om reserveveien blir brukt, om den gir flere nye kryssinger og om forskjellen overlever et senere tap et annet sted. Mål også hvor ofte selve ankomsten skjer uten påført kutt. En sammenligning bare mot grafen som straks deles vil gjøre fravær av trafikk i kontrollen gitt på forhånd. Ta derfor også med to valg som begge bevarer kontakt, men gir ulikt antall alternative veier.

## Kontroll og etterprøving

To like store blokker med 32 768 nye frø for hver av N=32 og N=64 per blokk ga 21 og 64 kvalifiserte i første blokk, 15 og 46 i andre. Utvalget er sjeldent og kontrollert. Startvalgene og skadene ble påført som lovlige inngrep. Vi har ikke målt deres spontane hyppighet. Fri utvikling brukte UC3 med klassevekter 4, 1, 2 og 1. Ingen ekstra grafegenskaper styrte valgene.

[Utvalget](UC4X_sampling.md) ble låst i `a612b0acfa1e03ad37d126ae10b73191a22fb080` og [protokollen](UC4X_protocol.md) i `c535d5bfceb3633bbb4ee04fe419344bd95d90eb`. Enheten for statistikk var verden. Intervallene bygger på 20 000 trekk av hele verdener innen blokk og størrelse. De to beslutningene gjelder bare primærmålene.

Før fri oppfølging ga styrte referanser null, bare første og begge treff som forventet i alle 4 672 rader per variant per referanse. Identiske styrte baner ble gjenbrukt innen verden. Alle utvalgte starter og et fast kontrollutvalg av skanningen ble gjenskapt med ordinær motor. Alle 18 688 par ble spilt om. En separat opptelling bygde kantene opp fra hendelser og sjekket aktørenes besøkshistorier, måltall, kontrollrader og avgjørelser. Den deler motor for avspilling og statistikkrutine med forsøket. Felles feil er mulige.

Med Python 3.12 uten optimalisering, kjør fra repoets rot. Bruk en ny mappe for generering. Filavtrykk for gzip kan variere med tidsstempel. For å kontrollere arkivet direkte kan man sette mappen til Documentation/Program i de tre siste kommandoene.

```sh
python3 -B Tools/sample_uc4x.py NY_MAPPE
python3 -B Tools/run_uc4x.py NY_MAPPE
python3 -B Tools/verify_uc4x.py NY_MAPPE
python3 -B Tools/uc4x_routes.py NY_MAPPE
python3 -B Tools/uc4x_arrival.py NY_MAPPE
```

[Starter](UC4X_starts.jsonl.gz) · [Hopp og referanser](UC4X_paths.jsonl.gz) · [Verdener](UC4X_worlds.csv) · [Tester og avtrykk](UC4X_results.json) · [Kontroll](UC4X_audit.json) · [Ruter](UC4X_routes.json) · [Alternative ankomster](UC4X_arrival.json)

I banefilen står kontroll før bytte. Hopp er aktør, type, kilde, mål og medflyttet nabo eller anker. Første og andre fase har egne klokker. En rute starter ved siste besøk på avreiseenden. Ved en ny fase nullstilles besøkene. Aktørnumre er lokale i komponenten, og koordinater i illustrasjonen er kun tegnehjelp.
