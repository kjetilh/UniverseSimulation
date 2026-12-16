# UC4P — kan beskyttelsen nå neste generasjon?

Låses før åpning av nye verdener. Samme UC3-lov, valgvekter 4, 1, 2, 1 for skyv, knopp, kollaps og kutt, samme tre og N/4 enheter som UC4E. Ingen ny informasjon legges i nodene. Spørsmålet er om en beskyttet nyfødt W bidrar til flere nye noder som selv blir beskyttet og brukt mens aktiviteten fortsetter.

## Utvalg og par

128 nye verdener per N i {64, 96}. Frø 202612230000 + 1000 N + i, i fra 0 til 127, navn p{N}-{i med minst to siffer}. Bruk utvalget fra UC4E senere fødsel. Fra endring N/2 registreres første fødsel uansett naboer (fri observasjon), og første fødsel med minst én annen enhet på en forelder (par). Stopp ved paret, alle isolert, 512 endringer eller 4096 forsøk. Ingen etterfylling. Fri og par kan ha ulikt utgangspunkt. Det finnes én observasjonsgruppe og tre parvise oppsett.

W fødes på kanten U–V. Hjelperen med lavest enhetsindeks på en forelder står på U. Hjelperen lager en ny node Y fra U med V som anker i kontrollen (other) og W som anker i de to andre oppsettene. Deretter lager hjelperen en midlertidig knopp fra Y som straks fjernes ved lovlig kollaps. I other og help brukes anker U og retur til Y. I double brukes anker W og retur til W. Alle par får samme antall noder, enheter, trekk og kjernenoder ved start. Bare kanten Y–V eller Y–W skiller other og help. Bare hjelperens posisjon skiller help og double. Fri gruppe (free) får ingen inngrep. Inngrep inngår aldri som etterkommere.

Behold først komponenten med W. Etter start behold alle delene ved splitt og fortsett også etter tap av W. Klokken teller 48 vellykkede endringer i denne startkomponenten og alle dens deler samlet. Dette er en annen observasjonsklokke enn i UC4E. Ingen del påvirker de andre etter splitt. Ved full inaktivitet står grafen stille, og ingen aktive treff er mulige. Stopp analysen hvis noen når 16384 forsøk uten avklaring.

## Måling

Beskyttet betyr at q = grad minus antall endringsenheter er et partall. For hver knopp eller kollaps skifter én eksisterende passiv nabo paritet. Den nye eller fjernede noden har q = 1. Tell P, antall partallsnoder, også når deler blir inaktive. Skyv og kutt bevarer P. For knopp og kollaps går P opp én ved odde q på den passive naboen før trekket, ellers ned én. W starter oddetallig før inngrep. Når V er oddetallig starter help og other med samme P. Ved partall på V har help to flere enn other. Rapporter begge undergrupper.

En direkte etterkommer er en ny knopp i tikk 1–24 med W som kilde eller anker. Et treff krever at **samme** etterkommer ved 48 har partalls-q, tilhører 2-kjernen i en komponent med en enhet som kan flytte, og ble brukt som kilde, mål eller anker for knopp i tikk 25–48. Fødselsøyeblikket gir aldri bruk i dette vinduet. Begge naboroller teller, hver ny node telles én gang per omfang.

## Låste tester

Fire ensidige prediksjoner, alle i positiv retning. Mål per forløp og bruk gjennomsnittet av 16 fortsettelser per verden og arm. Alle kvalifiserte verdener inngår, også der W straks forsvinner.

1. help minus other for sannsynlighet for minst ett direkte treff ved W (w_hit).
2. help minus other for antall ulike treff med W eller V som kilde eller anker samlet (union_count).
3. help minus other for antall ulike treff fra alle fødsler i 1–24, i hele startkomponenten (all_count).
4. help minus double for sannsynlighet for minst ett direkte treff ved W på identisk startgraf (w_hit).

Krav per test er minst 128 parverdener, fullført måling og referanseseparasjon, positiv nedre grense i separat 95 % prosentilintervall og ensidig eksakt fortegnstest p ≤ 0,05/4 etter fjerning av like verdenspar. Trekk hele verdener med tilbakelegging innen hver størrelse 20 000 ganger med Python Random(20261216), sorterte indekser 499 og 19499. Samme bootstrap for alle kontraster. Manglende utslag viser ikke ekvivalens. Funn ved W alene avgjør ikke om tiltaket øker samlet antall. Samlet telling av nye treff sier heller ikke om beholdningen av eldre noder vokser.

Beskriv fødsel, beskyttelse, aktiv kjerne og bruk, kilder og ankre med/uten beskyttelse rett før fødselen, om W også er beskyttet i samme aktive kjernekomponent ved 48, og om et treff selv er kilde eller anker til en ny fødsel i 25–48 som ved 48 er beskyttet i aktiv kjerne. Siste mål krever ingen senere bruk av barnebarn. Beskriv om tiltaket flytter eller øker antallet treff, og hva som forekommer spontant. Dette gir ingen test av varig reproduksjon.

## Kalibrering og avspilling

Frø for fortsettelser er de første 16 heksadesimale sifrene av SHA-256 over UC4P/{world}/{rep}/{mode}, rep fra 0 til 15. Samme strøm i alle armer per verden og replikat. Verdenen er analyseenheten. Før natural kjøres null og positive i hver arm med identiske utvalg, antall, lov, observatør og horisont. Null lar enheten på W lage knopp mot U og straks kollapse tilbake til W 24 ganger. Positiv lar enheten knoppes fra W mot U til D, så fra D mot U, så kollapse til U. Gjenta knopp fra U på D og retur til U 22 ganger, til slutt knopp fra U på W. D får partall ved tredje endring og inngår i bruksvinduet. Krev eksakt null mot ett treff for de tre omfangene og full separasjon for w_hit, også i double. Kontrollene er instrumentprøver, ikke uavhengig naturdata. Krev separat gjennomspilling fra frø med UC3 og kontroll av startgrafer, hendelseshasher, tellinger og summer før tolkning.

Kjør med Python uten optimalisering. Bruk ny tom resultatsti. Kjør fra reporoten med `python3 -B Tools/run_uc4p.py RESULTAT`, deretter `python3 -B Tools/verify_uc4p.py RESULTAT`. Kildehashene følger resultatet.
