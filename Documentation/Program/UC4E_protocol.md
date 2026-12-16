# UC4E — hvordan unnslipper en ny node kollaps?

Frys før kjøring. UC3-loven og starttrekkene beholdes. Én første naturlige knopp per ny verden fra et uniformt merket tre med N/4 tilfeldig plasserte enheter. N = 16 og 32. Bruk frø 202612160000 + 1000 N + i. Kartlegging i = 0–15, uavhengig bekreftelse i = 16–63, per størrelse. Ingen etterfylling. Stopp før knopp ved 4096 forsøk eller total isolasjon. Kjør kartlegging før bekreftelse. Valg av kontraster og kriterier er felles og låst. Dette er et forsøk ved fødsel, med en annen populasjon enn UC3Us sene gjenvekst.

## Lovlige inngrep

Ved første fødsel kalles ny node W, opphavet U, den andre naboen V og den handlende enheten T. Alle tre nodepar har kant. Følg W sin komponent. H(a,b,d) betyr at T på a lager en knopp med anker b og straks kollapser den nye noden til d, der d er a eller b. Grafen gjenopprettes uansett mål. ID-er gjenbrukes aldri.

1. To starttilstander uten ekstra node. H(W,U,W) gir retur, H(W,U,U) gir flytting. Retur har nøyaktig samme graf og enhetsplasseringer som rett etter fødselen. Målt som naturlig referanse med samme overgangslov og nye uavhengige strømmer per verden og replikat.
2. Fire starttilstander med samme antall noder og enheter. H(W,U,U), så knopp fra U med anker enten V (grad 2 på W) eller W (grad 3 på W) til Y. H(Y,U,U) og til slutt H(U,W,W) eller H(U,W,U). Uansett arm har T utført syv lovlige endringer og kjernen fått én ekstra node. Ved samme grad skal bare posisjonen til T variere. Ved samme posisjon er eneste kantforskjell Y–V mot Y–W.

Vi ser dermed virkningen av å plassere en forbindelse og av å flytte en enhet. Grad, paritet, mulig naboskap og lovlige enkelttrekk kan være mekanismer i kontrasten. Det er ingen uavhengig manipulering av pariteten.

## Endepunkt og målereferanser

Åtte fortsettelser per verden, arm og modus. Felles tilfeldig strøm på tvers av armer, SHA256 av UC4E/world/rep/mode, første 16 heksadesimaler. W sin komponent etter hvert kutt er observasjonsområdet, uavhengig av T. Primært treff ved 16 vellykkede lokale endringer krever at W fortsatt er i 2-kjernen i en komponent med minst én enhet og mulig videre endring. Ved tap av alle enheter, isolasjon eller kollaps registreres bom. 16384 forsøk gir sensurering. Mål også status ved 48, samt om enhetene faktisk besøkte W (kilde eller mål ved et hopp eller anker ved knopp) i tikk 9–16 og 25–48 blant alle startene med samtidig kjernemedlemskap ved vindusslutt. Andre beskrivelser er første tredje nabo, første avgang fra W uten at W slettes, første skifte av q-paritet og kollaps. Regn q som grad minus antall enheter på W, kontrollér endringene mot hendelser. Kun observatøren leser q.

Kjør null og positiv før frie fortsettelser i hver fase og hvert oppsett med samme antall replikater og observatør. Positiv veksler knopp på W–U og kollaps tilbake til utgangspunktet. Null fører T via H til Y (om den finnes, via U), kollapser Y til U, fører T til W om nødvendig, kollapser W til U. Følg alle referanser til samme endepunkt eller irreversibel bom. Krev null og alle treff ved begge vinduer, også for besøksmålet. Ved svikt stoppes fri analyse. Den matematiske regelen om q er en identitet kontrollert mot trekkene, ingen statistisk port.

## Analyse

Primært måles forskjeller i treffandel i hver verden ved 16. Fire ensidige sammenligninger i bekreftelsen, alle forventet positive. (1) Grad 3 minus 2 når T står på W. (2) T på U minus T på W ved grad 2 med Y. (3) Gradens virkning med T på W minus gradens virkning med T på U. (4) T på U minus T på W uten Y. Trekk hele verdener likt innen størrelse 20000 ganger med frø 16122026. Gi sentrale 95 % prosentilintervaller og eksakte ensidige fortegnstester uten like par. Krav per påstand er minst 64 bekreftelsesverdener, ingen sensurering, positiv nedre intervallgrense og p ≤ 0,0125 (Bonferroni for fire). Rapporter begge størrelser, alle tegn og alle kontraster uansett utfall. Andre tidspunkter, trafikk og hendelsesrekkefølger er beskrivende. Måling etter 48 endringer kan vise om en tidlig forskjell varer. Gjentatt bruk og nettoakkumulering er egne spørsmål.
