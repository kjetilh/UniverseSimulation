# UC5B – kan en fordel gå videre fra A via B til C?

Arbeidsplan 30.12.2026. Ingen nye forsøk er kjørt. Utvalg, kode og beslutningsregler skal låses i en egen protokoll før hovedmålingen.

[UC5A](UC5A_report.md) viste at en ekstra vei som A etterlot, hjalp en forhåndsvalgt B etter et tap. Flere vellykkede B-er gir i seg selv flere anledninger for C. Derfor trenger vi to sammenligninger for å vite om B faktisk bringer fordelen videre.

## 1. Blir det flere hele kjeder per start?

Bruk nye verdener og varianten med ekstra vei fra [UC5A](UC5A_sampling.md). Velg tre forskjellige enheter A, B og C før første inngrep. Velg C utenfor målet U i samme komponent. Krev lik startavstand fra C til U i kopiene, og registrer antall korte veier for C. Trekk ett kvalifisert sett per verden uten å se videre forløp.

1. La A gjøre ett av to lovlige skyv og deretter kutte U–V som i UC5A. B har en gammel vei på to hopp i begge kopier. Bare det ene valget gir B en ekstra like kort vei.
2. Følg fri UC3-dynamikk i inntil 48 vellykkede endringer. Bs første ankomst til U må gå over akkurat den forbindelsen A flyttet, uten mellomliggende brudd. B må samtidig skyve en ny forbindelse til U.
3. La B umiddelbart kutte sitt siste ankomstledd ved å hoppe tilbake. Det er tap nummer to. Start ny telling. C må stå utenfor U ved tapet og selv nå U innen 48 nye endringer. Bare Cs første ankomst etter tapet teller.
4. En hel kjede krever at C kommer over den uavbrutt bevarte forbindelsen B nettopp flyttet. Et kutt ved selve ankomsten teller. En gjenåpnet forbindelse teller aldri som bevart. Bare observatøren følger identiteter og kanthistorikk.

**Hovedmål 1** er forskjellen mellom As valg i andel hele kjeder blant alle starter. Registrer null når B uteblir, ankommer langs en annen vei, ikke skyver, C allerede står på U ved andre tap, målet forsvinner eller fristen løper ut. En teknisk avbrutt simulering skal avklares før analyse. Vis hvert frafall og alle C-ankomster uansett vei separat.

## 2. Hjelper Bs valg C fra samme øyeblikk?

Lag en egen paret prøve i nye verdener. Når B står foran sitt første ankomsthopp over As bevarte forbindelse, undersøk om B kan flytte to forskjellige naboer ved det samme hoppet til U. Velg A, B og C før As skyv som i første prøve. Bruk As valg med ekstra vei. Krev at B når fram innen første frist. Avgjør om paret kvalifiserer før utfallet for C er kjent. Kopier tilstanden rett før hoppet. Bruk samme B, C, mål og andre kutt i begge kopier.

Krev at C fortsatt har samme gamle vei på to hopp i begge kopier og at bare ett av Bs valg gir C ytterligere én slik vei. Hold grad ved hver node, enhetsplasseringer og antall lovlige trekk per klasse og enhet likt etter kuttet. Krev sammenheng i begge kopier. Bruk samme tilfeldighetsstrøm i paret.

**Hovedmål 2** er forskjellen i sannsynlighet for at C når U innen 48 endringer etter det andre tapet, uansett vei. Tell alle kvalifiserte par i denne prøven. Registrer separat hvor ofte C faktisk bruker Bs uavbrutt bevarte forbindelse. Oppgi hvor mange opprinnelige starter som ga et slikt par. Denne prøven gjelder bare situasjoner der B hadde begge valg.

## Første arbeidsøkt og beslutning

- Kjør først en liten pilot på egne frø for å måle hvor ofte de to designene gir brukbare starter og om kontrollbanene kan konstrueres. Hold pilotene utenfor resultatprøvene. Ved få treff, vurder nødvendig omfang før hovedkjøring. Unngå å velge C etter at B har lykkes.
- Lås frø, størrelser, blokker, antall par, forsøksgrenser, stoppregler og to uavhengige prøver per sammenligning. Bruk [UC5As statistiske krav](UC5A_protocol.md) for to hovedmål med hele verdener som enhet, tosidig fortegnstest og stratifisert parvis intervall.
- Mål lovlige null- og positivbaner fra de samme startene i hver arm med samme antall rader som forsøket før noen avgjørelse. Kontroller særskilt feil aktør, gjenåpnet kant og at påført kutt aldri gir C et treff. Mangler en sammenlignbar referanse, blir dette en instrumentrunde.
- Spill hendelsene om igjen med separat opptelling av aktører og kantsett. Lag maskinlesbare avgjørelser og bevar rådata, kildeavtrykk og frafall. Ved fullført runde følger [publiseringsreglene](../Research_Round_Closure_Policy.md).

Hvis bare første mål består, har vi flere kjeder per start, men virkningen av Bs valg på C er fortsatt åpen. Hvis bare andre består, kan B hjelpe C lokalt uten at vi har vist flere hele kjeder. Hvis begge består i begge prøver, er neste spørsmål hvor ofte kjeden oppstår helt spontant. Ingen av disse resultatene alene avgjør om strukturen vokser varig.
