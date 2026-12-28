# UC4R — bygging på en gjenværende forbindelse

Låst før måling. UC4P viste et lokalt utslag uten sikker samlet gevinst. Her måles trafikk etter beskyttelse, med samme oppfølging fra fødsel. UC3 beholdes med skyv, knopp, kollaps og kutt med vektene 4, 1, 2 og 1.

## Utvalg

N = 32 og 64, hver med 256 nye verdener, i fra 0 til 255. Navn r{N}-{i med tre siffer}. Frø 202612280000 + 1000 N + i. Uniformt merket starttre med N/4 enheter. Søk til og med endring 3N, 4096 forsøk eller full isolasjon. Ingen etterfylling.

Etter hver endring finner vi hele grafens 2-kjerne ved å skrelle av noder med under to gjenværende naboer. X må ha falt ut av kjernen og samtidig ha nøyaktig én gjenværende nabo U, med kanten X–U og begge endepunkter i kjernen rett før tapet. Følg X bare så lenge nabosettet forblir {U}. Første tidspunkt fra og med tapet der U er tilbake i eller fortsatt i kjernen, har en enhet og kan velge en annen kjernenabo V med oddetallsgrad og samme antall enheter som X, gir ett par. Ved flere velges minste (tapstikk, X, U, V), så første enhet på U. Navnene styrer bare observatørens valg. Ved gitt U og enhet er X og V like sannsynlige ankere ved en knopp. De har samme paritet for q = grad minus antall enheter, men ulik topologi.

## Inngrep og mål

Behold U sin komponent én gang og følg alle dens deler videre, også etter splitt. Samme enhet fra U lager Y med anker X (leaf, rest) eller V (core, kontroll). Begge inngrep er lovlige. Begge øker antall uavhengige sykler med én og endrer antall partallsnoder likt. Umiddelbar kjernestørrelse øker med to i restarmen og én i kontrollen. Derfor gir rå kjernestørrelse alene ingen konklusjon.

Følg 48 vellykkede endringer etter fødselen. Stopp ved full isolasjon, da er antall aktive treff null. Avbryt ved 16384 forsøk uten avklaring. Et treff er en node i en 2-kjerne ved 48 med en bevegelig enhet i samme komponent, partalls-q ved 48 og minst ett hopp fra eller til noden i tikk 25–48 **strengt etter** nodens siste paritetsskifte siden inngrepet. Uten skifte regnes hele siste vindu. Bare passivt anker ved knopp og passiv nabo ved kollaps skifter paritet for en eksisterende node. Å være anker teller ikke som hopp. Tell hver node én gang.

To ensidige hypoteser, begge rest minus kontroll. (1) Høyere sannsynlighet for treff på Y. (2) Flere treff totalt i hele den opprinnelige komponenten. Skill deskriptivt mellom treff i kjernen fra før inngrepet og øvrige treff. Tell også hvor mange opprinnelige kjernenoder som ikke oppfyller kravene ved slutt. De kan fortsatt eksistere. Beskriv X, ubrutt restkant, kjernestørrelse før og etter fødsel og ved slutt, samt begge størrelser og startbelegg. Ingen isolert virkning av alder eller varig reproduksjon kan utledes.

## Kalibrering, avspilling og beslutning

16 fortsettelser per arm og modus. Frø er de første 16 heksadesimale sifrene av SHA-256 over UC4R/{world}/{rep}/{mode}, rep 0–15, felles strøm innen hvert par. Kjør alle null og positive før natural med samme utvalg, størrelse, oppsett, lov og måling. Null lar enheten fra Y lage en knopp med U som anker og kollapse tilbake til Y 24 ganger. Positiv lar den knoppes med U som anker, kollapse til U og så skyve den uvalgte forbindelsen fra U til Y og tilbake 23 ganger. Krev null Y og null totalt mot ett Y og minst ett totalt for hvert slikt referansepar. Styrte referanser er instrumentkontroller. Kontroller alle opprinnelige tilstander og naturlige forløp uavhengig med samme lov. Referansene kan avspilles én gang per oppsett og sjekkes mot alle like kopier.

Bruk differansen mellom gjennomsnitt per verden. Trekk hele verdenspar med tilbakelegging innen hver N 20 000 ganger med Python Random(28122026), separate 95 % intervaller med sorterte indekser 499 og 19499. Hvert mål krever minst 128 parverdener, full kontrollseparasjon, ingen sensurering, positiv nedre intervallgrense og eksakt ensidig fortegnstest p ≤ 0,025, like par utelatt. Ved for få verdener blir resultatet utilstrekkelig. Rapportér også motsatt retning uten å kalle den forhåndsbestemt.

Kjør fra reporoten med Python uten optimalisering og ny resultatsti. Bruk `python3 -B Tools/run_uc4r.py RESULTAT` og deretter `python3 -B Tools/verify_uc4r.py RESULTAT`.
