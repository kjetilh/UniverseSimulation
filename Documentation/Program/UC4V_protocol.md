# UC4V — frekvens og levetid

Utvalget følger UC4V_sampling.md ved 7012047fc4da6c614b477fed97661446dfb1812d. Denne protokollen og koden fryses før oppfølgingen. Ingen endring av UC3. To prøver analyseres hver for seg. Begge må støtte samme retning for et replikert utslag.

## En ny hendelse

Bruk komponenten som inneholder U ved retur én gang, deretter alle fragmenter. Hold linjen åpen så lenge U–X står ubrutt i aktiv 2-kjerne som i UC4U. Fra og med tilstanden rett etter startreturen, undersøk 24 mulige starttidspunkt (t=0..23). Et tikk er én vellykket lokal endring. Følg to hopp også fra siste levende start. En utreise med blad påvirker ikke kjernemedlemskapet.

For hvert levende starttidspunkt beregn sannsynligheten for at neste to endringer blir (1) en enhet på U eller X skyver et blad C over U–X, (2) samme enhet skyver en annen forbindelse E tilbake. Krev en besatt felles nabo D. Som i UC4U må flere av kuttene D→U, D→X tåles etter byttet enn om C ble ført tilbake. Bruk alle lovlige returvalg og vei likt over mulige D, uten dobbelttelling. D er en observatørmarkør. For faktiske treff trekk D uniformt med egen strøm. Ingen styrt skade i målebanen. Hovedmålet krever C og E utenfor startparet {A,B}. Tell også ett nytt navn og ingen nye separat. Ny betyr relativt til startparet, ikke første forekomst i historien. Ingen krav om nye noder eller ny aktør.

Bruk sannsynlighet 4/(ZM) per skyv i begge ledd og beregn Z og M på nytt etter første hopp. Z er summen av vektene for tilgjengelige klasser over alle enheter, M antall lovlige skyv for valgt enhet. Summer over aktører og begge retninger. Dette er betinget sannsynlighet for en totrinnshendelse per mulig start, ikke betinget på at enheten allerede har dratt. Summen over starttidspunkter anslår forventet antall, ikke sannsynlighet for minst ett. Faktiske treff telles separat. Overlapp tillates.

## Lik eksponering og total

64 par per verden. Frø fra UC4V/{world}/{i}, i=0..63 med samme metode som for pick. Felles strøm innen par. Stopp ved feil eller over 16 384 forsøk per bane. Behold nuller. For hvert par bruk de første min(L+,L−) levende startene i begge armer. Hver verden får sin rate ved å summere sannsynligheter over disse startene i alle 64 par og dele på summert felles antall. Ta så likt vektet snitt over verdener. Primærmål 1 er forskjell i denne raten. Primærmål 2 er forskjell i samlet forventet antall per startverden, med full egen varighet i hver arm, snitt over 64 baner. Del dette siste eksakt i forskjell gjennom felles tid pluss forskjell fra ekstra tid. Denne oppdelingen avhenger av koblingen mellom tilfeldighetsstrømmene. Vis også egen rate, første tilstand alene, felles rate når kontrollens replikater roteres ett trinn, realiserte hendelser og varighet. Disse er beskrivelser.

## Målekontroll og avgjørelse

Kjør en kjent trekant U,X,D med blad U–C og firkant X–E–W–F–X med én enhet på U og én på D. Bytte med E eller F er gunstig. Null fjerner W–F. Kontroller også at gjenbruk sorteres riktig. I selve prøven mål referansene på hver levende tilstand i begge armer med samme antall baner, samme tidsvinduer, alle samme mulige første hopp og samme kuttest. Null lar enheten flytte bladet tilbake. Positiv velger ved mulig nytt gunstig bytte en gunstig retur for valgt D med sikkerhet etter utreisen. Behold alle umulige rader som null. Dette er kontroll av måleren. Krev positiv større enn null aggregert for hver arm og mål, kjente positive og negative kontraster og likhet. Verifiser lovlige skyv, vekt og skår mot separat konstruksjon, og spill om banene. Ingen port før kontrollene består.

Bruk samme tosidige tester og grenser som i UC4U på verdensforskjeller, minst 80 verdener og 20 per størrelse, fortegnstest uten like p ≤ 0,025 og 97,5 % stratifisert verdensbootstrap (20 000, Random(28122655), indeks 249 og 19749) i samme retning. Krev også minst 20 verdener med positiv referanse i fellesvinduet i minst én arm. Utilstrekkelig ved for lite utvalg. Manglende utslag gir ingen likhetskonklusjon. Lengre levetid som eneste forklaring får bare praktisk støtte hvis totalen øker, ekstratiden bidrar positivt og hele rateintervallet ligger innen ±10 % av kontrollens felles rate, i begge prøver. Toleransen er en eksplisitt praktisk vurdering. Ingen generalisering til andre kanter, andre skader eller varig vekst.

Kjør python3 -B Tools/sample_uc4v.py NY_MAPPE og python3 -B Tools/run_uc4v.py NY_MAPPE med Python 3.12.

## Teknisk rettelse før fullført måling

Første kjøring 390e614698e748889f8501bb4d9decb599901903 stoppet med KeyError 29 i den separate kontrollen før noen resultattabell var klar. Beregn gjenoppretting med C før andre skårer sammenlignes med den, uansett nodenummer. Begge utvalg kjøres fra de samme startene i en ny katalog. Ingen endring av regler eller frø.
