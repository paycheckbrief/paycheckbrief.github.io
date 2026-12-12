#!/usr/bin/env python3
"""Four Danish explainers for the Denmark section.

Run from the repository root:  python3 scripts/build-dk-articulos.py

Every figure is the 2026 figure from Skattestyrelsen (skat.dk) or from
Skatteministeriets satsdatabase svmn.dk: bundskat 12,01 pct., mellemskat 7,5 pct.
over 641.200 kr., topskat 7,5 pct. over 777.900 kr., toptopskat 5 pct. over
2.592.700 kr., personfradrag 54.100 kr., skatteloft 44,57 pct., og den
gennemsnitlige kommuneskat 25,049 pct.
"""
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://paycheckbrief.github.io"

SKAT3 = "https://skat.dk/hjaelp/bundskat-mellemskat-topskat-og-toptopskat"
FRAD = "https://skat.dk/borger/fradrag/arbejdsrelaterede-fradrag/beskaeftigelses-og-jobfradrag"
SVMN = "https://svmn.dk/tal-og-metode/satser/satser-og-beloebsgraenser-i-lovgivningen/personskatteloven"
AMLOV = "https://svmn.dk/tal-og-metode/satser/satser-og-beloebsgraenser-i-lovgivningen/arbejdsmarkedsbidragsloven"
KOMM = "https://svmn.dk/tal-og-metode/satser/statistik-i-kommunerne/kommuneskatter-gennemsnitsprocenten-i-2026"

MELLEM = """
  <nav class="crumbs" aria-label="Brødkrummer"><a href="{base}/">Hjem</a> <span>/</span> <a href="{base}/countries/">Lande</a> <span>/</span> <a href="{base}/dk/">Danmark</a> <span>/</span> <span aria-current="page">Mellemskat og topskat 2026</span></nav>
  <h1>Mellemskat og topskat 2026: 641 200 og 777 900 kroner</h1>
  <div class="byline">Af <a href="{base}/author/mohamed-ahmed/">Mohamed Ahmed</a> &middot; Opdateret <time datetime="2026-12-12">12. december 2026</time> &middot; Kontrolleret mod Skattestyrelsen og Skatteministeriets satser for 2026</div>
  <p class="lede">Mellemskatten er ny i 2026 og rammer de højeste indkomster. Den begynder ved 641 200 kroner i personlig indkomst, og topskatten kommer senere.</p>

  <h2>Hvad der er nyt i 2026</h2>
  <p>Skattereformen ændrer personskatten fra 2026. Den gamle topskat hedder nu mellemskat, og der er kommet to nye trin ovenover: en ny topskat og en toptopskat for de højeste indkomster.</p>
  <p>For de fleste lønmodtagere betyder det, at grænsen for at betale tillægsskat flytter op. Den gamle topskat begyndte langt lavere, og mange, der betalte den før, gør det ikke længere.</p>
  <p>Ændringen gælder indkomståret 2026. Skattestyrelsen offentliggør satserne på sin side om bundskat, mellemskat, topskat og toptopskat.</p>

  <h2>De tre tillægsskatter</h2>
  <p>Alle tre beregnes af personlig indkomst, altså lønnen efter am-bidrag. Det er den vigtigste detalje, fordi grænserne derfor ikke kan sammenlignes direkte med en bruttoløn.</p>
  <div class="tablewrap"><table data-stack>
    <caption>Kilde: Skattestyrelsen, bundskat, mellemskat, topskat og toptopskat, og Skatteministeriets satser for 2026.</caption>
    <thead><tr><th>Skat</th><th>Sats</th><th>Grænse i personlig indkomst</th></tr></thead>
    <tbody>
      <tr><td data-label="Skat">Mellemskat</td><td data-label="Sats">7,5 %</td><td data-label="Grænse">641 200 kr.</td></tr>
      <tr><td data-label="Skat">Topskat</td><td data-label="Sats">7,5 %</td><td data-label="Grænse">777 900 kr.</td></tr>
      <tr><td data-label="Skat">Toptopskat</td><td data-label="Sats">5 %</td><td data-label="Grænse">2 592 700 kr.</td></tr>
      <tr><td data-label="Skat">Bundskat</td><td data-label="Sats">12,01 %</td><td data-label="Grænse">Efter personfradrag</td></tr>
    </tbody>
  </table></div>

  <h2>Grænserne er efter am-bidrag</h2>
  <p>Am-bidraget på 8 procent trækkes først, og personlig indkomst er det, der er tilbage. En bruttoløn på 696 956 kroner svarer derfor til 641 200 kroner i personlig indkomst, fordi 641 200 divideret med 0,92 giver det tal.</p>
  <p>Den, der sammenligner sin bruttoløn med 641 200, får derfor et forkert svar. Man rammer først mellemskatten ved en bruttoløn, der er cirka 8,7 procent højere end grænsen.</p>
  <p>Samme regnestykke gælder topskatten: 777 900 kroner i personlig indkomst svarer til omkring 845 500 kroner i bruttoløn.</p>

  <h2>Regneeksempel ved 60 000 kroner</h2>
  <p>En månedsløn på 60 000 kroner er 720 000 kroner om året. Am-bidraget bliver 57 600 kroner, og personlig indkomst bliver 662 400 kroner, altså 21 200 kroner over mellemskattegrænsen.</p>
  <div class="tablewrap"><table data-stack>
    <caption>Kilde: Skattestyrelsen og Skatteministeriets satser for 2026; egen beregning med gennemsnitlig kommuneskat.</caption>
    <thead><tr><th>Post</th><th>Om året</th></tr></thead>
    <tbody>
      <tr><td data-label="Post">Bruttoløn</td><td data-label="Om året">720 000 kr.</td></tr>
      <tr><td data-label="Post">Am-bidrag 8 %</td><td data-label="Om året">57 600 kr.</td></tr>
      <tr><td data-label="Post">Personlig indkomst</td><td data-label="Om året">662 400 kr.</td></tr>
      <tr><td data-label="Post">Fradrag i alt</td><td data-label="Om året">120 500 kr.</td></tr>
      <tr><td data-label="Post">Bundskat 12,01 %</td><td data-label="Om året">65 082 kr.</td></tr>
      <tr><td data-label="Post">Kommuneskat 25,049 %</td><td data-label="Om året">135 741 kr.</td></tr>
      <tr><td data-label="Post">Mellemskat 7,5 %</td><td data-label="Om året">1 590 kr.</td></tr>
      <tr><td data-label="Post">Netto</td><td data-label="Om året">459 988 kr.</td></tr>
    </tbody>
  </table></div>
  <p>Nettolønnen bliver 38 332 kroner om måneden, og den samlede skat og am-bidrag udgør 36,11 procent af bruttolønnen. Mellemskatten alene er 1 590 kroner om året.</p>

  <h2>Når topskatten kommer ind</h2>
  <p>Ved 80 000 kroner om måneden er personlig indkomst 883 200 kroner. Det er 242 000 kroner over mellemskattegrænsen og 105 300 kroner over topskattegrænsen.</p>
  <p>Mellemskatten bliver 18 150 kroner, og topskatten bliver 7 897,50 kroner. Nettolønnen lander på 47 875 kroner om måneden, og den effektive skat bliver 40,16 procent.</p>

  <h2>Skatteloftet på 44,57 procent</h2>
  <p>Skatteloftet sætter en øvre grænse for, hvor meget kommuneskat, bundskat og tillægsskatterne tilsammen kan udgøre af personlig indkomst. Am-bidrag og kirkeskat tæller ikke med i loftet.</p>
  <p>For de fleste lønmodtagere er loftet uden betydning. Det bliver først relevant ved meget høje indkomster, hvor de mange satser ellers ville lægge sig oven på hinanden.</p>

  <h2>Spørgsmål og svar</h2>
  <p><strong>Hvornår begynder mellemskatten?</strong> Ved 641 200 kroner i personlig indkomst efter am-bidrag, hvilket svarer til cirka 697 000 kroner i bruttoløn.</p>
  <p><strong>Hvad er forskellen på mellemskat og topskat?</strong> Mellemskat er den tidligere topskat med ny sats og ny grænse. Topskat er et nyt trin ovenover ved 777 900 kroner.</p>
  <p><strong>Hvorfor står der 7,5 procent to gange?</strong> Fordi der er to trin med samme sats. Først 7,5 procent over 641 200, derefter yderligere 7,5 procent over 777 900.</p>
  <p><strong>Tæller fradrag med i grænsen?</strong> Nej. Grænserne opgøres i personlig indkomst, og fradrag som beskæftigelsesfradrag og personfradrag påvirker kun bundskat og kommuneskat.</p>
  <p><strong>Gælder det også for pensionister?</strong> Nej. Grænserne for pensionister er højere, og beregningen følger andre regler.</p>

  <h2>Det kan du gøre</h2>
  <p>Divider din årsløn med 0,92 og sammenlign med 641 200, hvis du vil vide, om du rammer mellemskatten. Ligger du tæt på grænsen, kan en ekstra pensionsindbetaling flytte dig ned under den.</p>
  <p>Brug beregneren for løn efter skat med din egen kommuneskat for at se nettot før og efter grænsen.</p>

  <section id="sources" class="page">
  <div class="wrap">
    <h2>Kilder</h2>
    <ul>
      <li>Skattestyrelsen, bundskat, mellemskat, topskat og toptopskat: 12,01 procent, 7,5 procent over 641 200 kroner, 7,5 procent over 777 900 kroner og 5 procent over 2 592 700 kroner — <a href="{skat3}" rel="nofollow noopener" target="_blank">skat.dk</a>.</li>
      <li>Skatteministeriet, personskatteloven: satser og beløbsgrænser for 2026, herunder personfradrag 54 100 kroner og skatteloft 44,57 procent — <a href="{svmn}" rel="nofollow noopener" target="_blank">svmn.dk</a>.</li>
      <li>Skatteministeriet, arbejdsmarkedsbidragsloven: am-bidrag 8 procent — <a href="{amlov}" rel="nofollow noopener" target="_blank">svmn.dk</a>.</li>
      <li>Skatteministeriet, kommuneskatter: gennemsnitsprocenten i 2026 er 25,049 procent — <a href="{komm}" rel="nofollow noopener" target="_blank">svmn.dk</a>.</li>
    </ul>
    <p class="reviewed">Kontrolleret 12. december 2026. Generel information, ikke skatterådgivning.</p>
  </div>
  </section>
"""

PERSON = """
  <nav class="crumbs" aria-label="Brødkrummer"><a href="{base}/">Hjem</a> <span>/</span> <a href="{base}/countries/">Lande</a> <span>/</span> <a href="{base}/dk/">Danmark</a> <span>/</span> <span aria-current="page">Personfradrag 2026</span></nav>
  <h1>Personfradrag 2026: 54 100 kroner til dig</h1>
  <div class="byline">Af <a href="{base}/author/mohamed-ahmed/">Mohamed Ahmed</a> &middot; Opdateret <time datetime="2026-12-12">12. december 2026</time> &middot; Kontrolleret mod Skatteministeriets satser og Skattestyrelsens fradragsside</div>
  <p class="lede">Du har et personfradrag på 54 100 kroner, som du ikke betaler bundskat og kommuneskat af. Beløbet gælder alle, uanset alder.</p>

  <h2>Hvad personfradraget er</h2>
  <p>Personfradraget er et fast beløb, som alle får automatisk, uanset alder og indkomst. Det trækkes fra, inden bundskat og kommuneskat beregnes, og det er derfor et fradrag i indkomsten og ikke en skattereduktion.</p>
  <p>I 2026 er beløbet 54 100 kroner om året, ifølge Skatteministeriets oversigt over satser i personskatteloven. I 2025 var beløbet 51 600 kroner.</p>
  <p>Fradraget fordeles over årets tolv måneder på dit skattekort. Det betyder, at du hver måned kan tjene 4 508 kroner uden at betale bundskat og kommuneskat af dem.</p>

  <h2>Sådan virker det på lønsedlen</h2>
  <p>Personfradraget står ikke som en linje på lønsedlen. Det er indbygget i den skattetabel, arbejdsgiveren bruger, og derfor ser du kun resultatet som en lavere trækprocent.</p>
  <p>Har du ét job, bruger du dit hovedkort, hvor hele fradraget ligger. Har du to job, skal det ene være bikort, ellers trækker begge arbejdsgivere for lidt skat, og du får en restskat i årsopgørelsen.</p>
  <p>Tjener du under fradraget, betaler du hverken bundskat eller kommuneskat. Du betaler dog stadig am-bidrag, fordi det beregnes før fradragene.</p>

  <h2>Hvad fradraget ikke dækker</h2>
  <p>Personfradraget påvirker ikke am-bidraget på 8 procent, og det påvirker ikke mellemskat, topskat og toptopskat, som beregnes af personlig indkomst før fradrag.</p>
  <p>Det dækker heller ikke kirkeskatten, som kun betales af medlemmer af Folkekirken og varierer fra sogn til sogn. Den gennemsnitlige kirkeskat er 0,639 procent i 2026.</p>

  <h2>Fradragene ved siden af</h2>
  <p>Personfradraget er det ene af tre fradrag, som næsten alle lønmodtagere får. De to andre er beskæftigelsesfradraget på 12,75 procent, højst 63 300 kroner, og jobfradraget på 4,5 procent, højst 3 100 kroner.</p>
  <p>Tilsammen sænker de grundlaget for bundskat og kommuneskat betydeligt. Ved 45 000 kroner om måneden er de tre fradrag tilsammen 120 500 kroner om året.</p>

  <h2>Regneeksempel ved 45 000 kroner</h2>
  <p>Personlig indkomst er 496 800 kroner efter am-bidrag. Træk de tre fradrag fra, og grundlaget bliver 376 300 kroner, som bundskat og kommuneskat beregnes af.</p>
  <div class="tablewrap"><table data-stack>
    <caption>Kilde: Skattestyrelsen og Skatteministeriets satser for 2026; egen beregning.</caption>
    <thead><tr><th>Post</th><th>Om året</th></tr></thead>
    <tbody>
      <tr><td data-label="Post">Personlig indkomst</td><td data-label="Om året">496 800 kr.</td></tr>
      <tr><td data-label="Post">Beskæftigelsesfradrag</td><td data-label="Om året">63 300 kr.</td></tr>
      <tr><td data-label="Post">Jobfradrag</td><td data-label="Om året">3 100 kr.</td></tr>
      <tr><td data-label="Post">Personfradrag</td><td data-label="Om året">54 100 kr.</td></tr>
      <tr><td data-label="Post">Grundlag for bundskat og kommuneskat</td><td data-label="Om året">376 300 kr.</td></tr>
      <tr><td data-label="Post">Bundskat og kommuneskat</td><td data-label="Om året">139 453 kr.</td></tr>
    </tbody>
  </table></div>
  <p>Uden personfradraget ville grundlaget være 54 100 kroner højere, og skatten cirka 20 000 kroner større om året. Fradraget er altså værd at kende, selv om det aldrig står på lønsedlen.</p>

  <h2>Spørgsmål og svar</h2>
  <p><strong>Hvor stort er personfradraget i 2026?</strong> 54 100 kroner om året, hvilket svarer til 4 508 kroner om måneden.</p>
  <p><strong>Skal jeg selv gøre noget?</strong> Nej. Fradraget ligger automatisk på dit skattekort.</p>
  <p><strong>Får børn og unge også fradraget?</strong> Ja. Personfradraget gælder alle skattepligtige, uanset alder.</p>
  <p><strong>Kan jeg overføre et ubrugt fradrag til min ægtefælle?</strong> Ja, hvis du ikke kan bruge det hele, fordi du ikke har skattepligtig indkomst, kan fradraget overføres.</p>
  <p><strong>Hvorfor passer mit fradrag ikke?</strong> Fordi fradraget fordeles over året og justeres i forskudsopgørelsen, hvis din indkomst ændrer sig.</p>

  <h2>Det kan du gøre</h2>
  <p>Se dit skattekort i TastSelv og kontrollér, at fradraget står på hovedkortet og ikke er delt forkert mellem flere arbejdsgivere.</p>
  <p>Beregn din nettoløn med din egen kommuneskat for at se, hvad fradraget er værd for dig.</p>

  <section id="sources" class="page">
  <div class="wrap">
    <h2>Kilder</h2>
    <ul>
      <li>Skatteministeriet, personskatteloven: personfradrag 54 100 kroner for 2026 og 51 600 kroner for 2025 — <a href="{svmn}" rel="nofollow noopener" target="_blank">svmn.dk</a>.</li>
      <li>Skattestyrelsen, beskæftigelses- og jobfradrag: 12,75 procent og højst 63 300 kroner, 4,5 procent og højst 3 100 kroner i 2026 — <a href="{frad}" rel="nofollow noopener" target="_blank">skat.dk</a>.</li>
      <li>Skattestyrelsen, bundskat, mellemskat, topskat og toptopskat: bundskat 12,01 procent — <a href="{skat3}" rel="nofollow noopener" target="_blank">skat.dk</a>.</li>
      <li>Skatteministeriet, kommuneskatter: gennemsnitsprocenten i 2026 er 25,049 procent — <a href="{komm}" rel="nofollow noopener" target="_blank">svmn.dk</a>.</li>
    </ul>
    <p class="reviewed">Kontrolleret 12. december 2026. Generel information, ikke skatterådgivning.</p>
  </div>
  </section>
"""
FRAD_ART = """
  <nav class="crumbs" aria-label="Brødkrummer"><a href="{base}/">Hjem</a> <span>/</span> <a href="{base}/countries/">Lande</a> <span>/</span> <a href="{base}/dk/">Danmark</a> <span>/</span> <span aria-current="page">Beskæftigelsesfradrag 2026</span></nav>
  <h1>Beskæftigelsesfradrag og jobfradrag 2026</h1>
  <div class="byline">Af <a href="{base}/author/mohamed-ahmed/">Mohamed Ahmed</a> &middot; Opdateret <time datetime="2026-12-12">12. december 2026</time> &middot; Kontrolleret mod Skattestyrelsens fradragsside og Skatteministeriets satser</div>
  <p class="lede">Beskæftigelsesfradraget giver op til 63 300 kroner i fradrag. Det beregnes som 12,75 procent af din løn, og jobfradraget kommer oveni.</p>

  <h2>Beskæftigelsesfradraget</h2>
  <p>Alle, der har løn, der er am-bidragspligtig, får automatisk et beskæftigelsesfradrag. Det beregnes som 12,75 procent af lønindkomsten og kan højst være 63 300 kroner i 2026, ifølge Skattestyrelsen.</p>
  <p>Loftet rammes ved en årsløn på cirka 496 500 kroner. Under det niveau stiger fradraget med lønnen, og over det niveau er fradraget det samme, uanset hvor meget du tjener.</p>
  <p>Fradraget trækkes fra i den personlige indkomst, inden bundskat og kommuneskat beregnes. Det er derfor ikke en skattereduktion, men en lavere indkomst at betale skat af.</p>

  <h2>Jobfradraget</h2>
  <p>Jobfradraget er 4,5 procent af indkomsten over 235 200 kroner og kan højst være 3 100 kroner i 2026. Det rammer loftet ved en årsløn på cirka 304 000 kroner.</p>
  <p>Fradraget er mindre end beskæftigelsesfradraget, men det kommer oveni og gælder de samme indkomster. For en løn på 45 000 kroner om måneden er det 3 100 kroner om året.</p>
  <p>Begge fradrag er automatiske. De står på din forskudsopgørelse og indgår i den skattetabel, arbejdsgiveren bruger, så du behøver ikke søge om dem.</p>

  <h2>Hvad fradragene er værd</h2>
  <p>Tabellen viser fradragene og nettolønnen ved fire lønninger. Beregningen bruger gennemsnitlig kommuneskat på 25,049 procent og personfradraget på 54 100 kroner.</p>
  <div class="tablewrap"><table data-stack>
    <caption>Kilde: Skattestyrelsen og Skatteministeriets satser for 2026; egen beregning.</caption>
    <thead><tr><th>Løn om måneden</th><th>Beskæftigelses- og jobfradrag</th><th>Netto om måneden</th></tr></thead>
    <tbody>
      <tr><td data-label="Løn om måneden">30 000 kr.</td><td data-label="Fradrag i alt">49 000 kr.</td><td data-label="Netto om måneden">20 556 kr.</td></tr>
      <tr><td data-label="Løn om måneden">35 000 kr.</td><td data-label="Fradrag i alt">56 650 kr.</td><td data-label="Netto om måneden">23 687 kr.</td></tr>
      <tr><td data-label="Løn om måneden">45 000 kr.</td><td data-label="Fradrag i alt">66 400 kr.</td><td data-label="Netto om måneden">29 779 kr.</td></tr>
      <tr><td data-label="Løn om måneden">60 000 kr.</td><td data-label="Fradrag i alt">66 400 kr.</td><td data-label="Netto om måneden">38 332 kr.</td></tr>
    </tbody>
  </table></div>
  <p>Ved 30 000 kroner om måneden er de to fradrag 49 000 kroner om året. Ved 45 000 kroner er de 66 400 kroner, fordi begge lofter er nået, og over det niveau ændrer fradragene sig ikke.</p>

  <h2>Fradrag er ikke penge i hånden</h2>
  <p>Et fradrag på 63 300 kroner betyder ikke, at du får 63 300 kroner mere udbetalt. Det betyder, at du ikke betaler bundskat og kommuneskat af de kroner.</p>
  <p>Ved en samlet skattesats på cirka 37 procent er 63 300 kroner i fradrag derfor cirka 23 400 kroner i sparet skat om året. Resten er penge, du aldrig ville have betalt alligevel.</p>
  <p>Det er den forskel, der gør, at en lønstigning på 1 000 kroner brutto kun giver omkring 579 kroner netto, når man ligger under mellemskattegrænsen.</p>

  <h2>Spørgsmål og svar</h2>
  <p><strong>Hvor stort er beskæftigelsesfradraget i 2026?</strong> 12,75 procent af lønindkomsten, højst 63 300 kroner om året.</p>
  <p><strong>Hvor stort er jobfradraget?</strong> 4,5 procent af indkomsten over 235 200 kroner, højst 3 100 kroner i 2026.</p>
  <p><strong>Skal jeg søge om fradragene?</strong> Nej. De beregnes automatisk og indgår i skattetabellen.</p>
  <p><strong>Gælder de også for selvstændige?</strong> Ja, hvis du har overskud af virksomhed, beregnes fradragene efter de samme regler.</p>
  <p><strong>Hvorfor får jeg mindre ud af fradraget end beløbet?</strong> Fordi et fradrag sænker indkomsten, ikke skatten direkte. Værdien er fradraget gange din skattesats.</p>

  <h2>Det kan du gøre</h2>
  <p>Kontrollér på din forskudsopgørelse, at både beskæftigelsesfradrag og jobfradrag står med de beløb, du har ret til. De justeres automatisk, når din indkomst ændrer sig.</p>
  <p>Brug beregneren for løn efter skat med din egen kommuneskat for at se, hvad fradragene er værd i din kommune.</p>

  <section id="sources" class="page">
  <div class="wrap">
    <h2>Kilder</h2>
    <ul>
      <li>Skattestyrelsen, beskæftigelses- og jobfradrag: 12,75 procent og højst 63 300 kroner, 4,5 procent af indkomsten over 235 200 kroner og højst 3 100 kroner i 2026 — <a href="{frad}" rel="nofollow noopener" target="_blank">skat.dk</a>.</li>
      <li>Skatteministeriet, personskatteloven: personfradrag 54 100 kroner og bundskat 12,01 procent for 2026 — <a href="{svmn}" rel="nofollow noopener" target="_blank">svmn.dk</a>.</li>
      <li>Skatteministeriet, kommuneskatter: gennemsnitsprocenten i 2026 er 25,049 procent — <a href="{komm}" rel="nofollow noopener" target="_blank">svmn.dk</a>.</li>
    </ul>
    <p class="reviewed">Kontrolleret 12. december 2026. Generel information, ikke skatterådgivning.</p>
  </div>
  </section>
"""

LON45 = """
  <nav class="crumbs" aria-label="Brødkrummer"><a href="{base}/">Hjem</a> <span>/</span> <a href="{base}/countries/">Lande</a> <span>/</span> <a href="{base}/dk/">Danmark</a> <span>/</span> <span aria-current="page">45 000 kroner i løn</span></nav>
  <h1>45 000 kroner i løn: 29 779 kroner efter skat</h1>
  <div class="byline">Af <a href="{base}/author/mohamed-ahmed/">Mohamed Ahmed</a> &middot; Opdateret <time datetime="2026-12-12">12. december 2026</time> &middot; Kontrolleret mod Skattestyrelsen og Skatteministeriets satser for 2026</div>
  <p class="lede">Du beholder 66 procent af lønnen efter skat. Af 45 000 kroner om måneden bliver det 29 779 kroner med gennemsnitlig kommuneskat.</p>

  <h2>Fra brutto til netto</h2>
  <p>Am-bidraget på 8 procent trækkes først og bliver 43 200 kroner om året. Personlig indkomst er derefter 496 800 kroner, og det er det tal, alle grænserne for tillægsskatter måles imod.</p>
  <p>Beskæftigelsesfradraget rammer loftet på 63 300 kroner, og jobfradraget rammer loftet på 3 100 kroner. Efter personfradraget på 54 100 kroner er grundlaget 376 300 kroner.</p>
  <div class="tablewrap"><table data-stack>
    <caption>Kilde: Skattestyrelsen og Skatteministeriets satser for 2026; egen beregning.</caption>
    <thead><tr><th>Post</th><th>Om måneden</th><th>Om året</th></tr></thead>
    <tbody>
      <tr><td data-label="Post">Bruttoløn</td><td data-label="Om måneden">45 000 kr.</td><td data-label="Om året">540 000 kr.</td></tr>
      <tr><td data-label="Post">Am-bidrag 8 %</td><td data-label="Om måneden">3 600 kr.</td><td data-label="Om året">43 200 kr.</td></tr>
      <tr><td data-label="Post">Personlig indkomst</td><td data-label="Om måneden">41 400 kr.</td><td data-label="Om året">496 800 kr.</td></tr>
      <tr><td data-label="Post">Bundskat 12,01 %</td><td data-label="Om måneden">3 766 kr.</td><td data-label="Om året">45 194 kr.</td></tr>
      <tr><td data-label="Post">Kommuneskat 25,049 %</td><td data-label="Om måneden">7 855 kr.</td><td data-label="Om året">94 259 kr.</td></tr>
      <tr><td data-label="Post">Netto</td><td data-label="Om måneden">29 779 kr.</td><td data-label="Om året">357 347 kr.</td></tr>
    </tbody>
  </table></div>
  <p>Den samlede skat bliver 139 453 kroner om året. Med am-bidraget er det samlede træk 182 653 kroner, og den effektive skatteprocent bliver 33,82.</p>

  <h2>Hvorfor 33,82 og ikke 37</h2>
  <p>De nominelle satser er 12,01 procent bundskat og 25,049 procent kommuneskat, altså 37,06 procent tilsammen. Den effektive sats er lavere, fordi fradragene sænker grundlaget, før skatten beregnes.</p>
  <p>Ved denne løn er fradragene 120 500 kroner om året. Det svarer til 22 procent af bruttolønnen, som slet ikke bliver beskattet med bundskat og kommuneskat.</p>
  <p>Am-bidraget på 8 procent lægges oveni, når man ser på det samlede træk. Derfor er det tal, der betyder noget for lønsedlen, summen af am-bidrag og indkomstskat, ikke skatten alene.</p>

  <h2>Andre lønninger</h2>
  <p>Tabellen viser nettot ved fire lønninger med samme forudsætninger: en lønmodtager under 66 år, gennemsnitlig kommuneskat og ingen andre indtægter.</p>
  <div class="tablewrap"><table data-stack>
    <caption>Kilde: Skattestyrelsen og Skatteministeriets satser for 2026; egen beregning.</caption>
    <thead><tr><th>Bruttoløn om måneden</th><th>Netto om måneden</th><th>Effektiv skat</th></tr></thead>
    <tbody>
      <tr><td data-label="Bruttoløn om måneden">35 000 kr.</td><td data-label="Netto om måneden">23 687 kr.</td><td data-label="Effektiv skat">32,32 %</td></tr>
      <tr><td data-label="Bruttoløn om måneden">45 000 kr.</td><td data-label="Netto om måneden">29 779 kr.</td><td data-label="Effektiv skat">33,82 %</td></tr>
      <tr><td data-label="Bruttoløn om måneden">60 000 kr.</td><td data-label="Netto om måneden">38 332 kr.</td><td data-label="Effektiv skat">36,11 %</td></tr>
      <tr><td data-label="Bruttoløn om måneden">80 000 kr.</td><td data-label="Netto om måneden">47 875 kr.</td><td data-label="Effektiv skat">40,16 %</td></tr>
    </tbody>
  </table></div>
  <p>Den effektive skat stiger med lønnen, men langsommere end de nominelle satser antyder. Springet kommer ved mellemskattegrænsen, hvor personlig indkomst passerer 641 200 kroner.</p>

  <h2>Hvad der ikke er med</h2>
  <p>Kirkeskat er ikke medregnet. Den gælder kun medlemmer af Folkekirken og er i gennemsnit 0,639 procent i 2026, men varierer fra sogn til sogn.</p>
  <p>Pensionsbidrag er heller ikke med, fordi de følger af ansættelseskontrakten. Et højere pensionsbidrag sænker både am-bidrag og indkomstskat og hæver dermed nettot.</p>
  <p>Fradrag for fagforening, A-kasse, renteudgifter og befordring virker først i årsopgørelsen. De ses som en efterregulering, ikke i månedslønnen.</p>

  <h2>Spørgsmål og svar</h2>
  <p><strong>Hvad er 45 000 kroner brutto i netto?</strong> 29 779 kroner om måneden med gennemsnitlig kommuneskat på 25,049 procent.</p>
  <p><strong>Hvor meget betaler man i skat af 45 000?</strong> 139 453 kroner om året i indkomstskat plus 43 200 kroner i am-bidrag.</p>
  <p><strong>Er beløbet præcist?</strong> Det er præcist efter Skattestyrelsens regler for 2026 med den angivne kommuneskat. Din egen kommune ændrer resultatet.</p>
  <p><strong>Hvornår begynder mellemskatten?</strong> Ved personlig indkomst over 641 200 kroner, hvilket svarer til cirka 697 000 kroner i bruttoløn.</p>
  <p><strong>Hvorfor passer min lønseddel ikke?</strong> Fordi lønsedlen bruger din kommunes skattetabel og trækker foreløbig skat, mens eksemplet her bruger gennemsnittet.</p>

  <h2>Det kan du gøre</h2>
  <p>Indtast din egen kommuneskat i beregneren for løn efter skat og sammenlign med din lønseddel. Forskellen skyldes oftest kommuneskatten og kirkeskatten.</p>
  <p>Regn på nettot, før du forhandler løn. Det er nettot, der betaler huslejen, og fradragene gør, at en stigning på 1 000 kroner brutto kun giver omkring 579 kroner netto.</p>

  <section id="sources" class="page">
  <div class="wrap">
    <h2>Kilder</h2>
    <ul>
      <li>Skattestyrelsen, bundskat, mellemskat, topskat og toptopskat: bundskat 12,01 procent, mellemskat over 641 200 kroner, topskat over 777 900 kroner — <a href="{skat3}" rel="nofollow noopener" target="_blank">skat.dk</a>.</li>
      <li>Skattestyrelsen, beskæftigelses- og jobfradrag: 12,75 procent og højst 63 300 kroner, 4,5 procent og højst 3 100 kroner — <a href="{frad}" rel="nofollow noopener" target="_blank">skat.dk</a>.</li>
      <li>Skatteministeriet, personskatteloven: personfradrag 54 100 kroner og skatteloft 44,57 procent for 2026 — <a href="{svmn}" rel="nofollow noopener" target="_blank">svmn.dk</a>.</li>
      <li>Skatteministeriet, kommuneskatter: gennemsnitsprocenten i 2026 er 25,049 procent, og kirkeskatten 0,639 procent — <a href="{komm}" rel="nofollow noopener" target="_blank">svmn.dk</a>.</li>
    </ul>
    <p class="reviewed">Kontrolleret 12. december 2026. Generel information, ikke skatterådgivning.</p>
  </div>
  </section>
"""

PAGES = [
    ("dk/mellemskat-2026", "Mellemskat og topskat 2026: 641 200 og 777 900 kroner",
     "Mellemskatten er ny i 2026: 7,5 procent over 641 200 kroner, topskat 7,5 procent over 777 900 og toptopskat 5 procent over 2 592 700. Grænserne er efter am-bidrag.",
     MELLEM),
    ("dk/personfradrag-2026", "Personfradrag 2026: 54 100 kroner til dig",
     "Personfradraget er 54 100 kroner i 2026, altså 4 508 kroner om måneden. Hvad det dækker, hvad det ikke dækker, og hvordan det bruges på hovedkort og bikort.",
     PERSON),
    ("dk/beskaeftigelsesfradrag-2026", "Beskæftigelsesfradrag og jobfradrag 2026",
     "Beskæftigelsesfradraget er 12,75 procent og højst 63 300 kroner i 2026. Jobfradraget er 4,5 procent og højst 3 100 kroner. Sådan beregnes de, og hvad de er værd.",
     FRAD_ART),
    ("dk/45000-i-loen-efter-skat", "45 000 kroner i løn: 29 779 kroner efter skat",
     "En løn på 45 000 kroner giver 29 779 kroner efter skat i 2026 med gennemsnitlig kommuneskat. Am-bidrag, fradrag og bundskat trin for trin, plus nettot ved andre lønninger.",
     LON45),
]


def head(title, desc, url):
    return """<!doctype html>
<html lang="da">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} | Paycheck Brief</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Paycheck Brief">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="https://paycheckbrief.github.io/assets/icon-32.png" sizes="32x32" type="image/png">
<link rel="icon" href="https://paycheckbrief.github.io/assets/icon-16.png" sizes="16x16" type="image/png">
<link rel="icon" href="https://paycheckbrief.github.io/assets/logo.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="https://paycheckbrief.github.io/assets/icon-180.png">
<meta property="og:image" content="https://paycheckbrief.github.io/assets/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:image" content="https://paycheckbrief.github.io/assets/og.png">
<link rel="stylesheet" href="https://paycheckbrief.github.io/assets/style.css?v=b82b70df">
<script type="application/ld+json">{{"@context": "https://schema.org", "@type": "Article", "headline": "{title}", "url": "{url}", "inLanguage": "da", "author": {{"@type": "Person", "name": "Mohamed Ahmed"}}, "dateModified": "2026-12-12", "isPartOf": {{"@type": "WebSite", "name": "Paycheck Brief", "url": "https://paycheckbrief.github.io/"}}}}</script>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-9898064025317595" crossorigin="anonymous"></script>
<script data-goatcounter="https://paychecknerd.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
<script>(function(){{try{{var t=localStorage.getItem("pb-theme");if(t!=="dark"&&t!=="light"){{t="dark";}}document.documentElement.setAttribute("data-theme",t);}}catch(e){{document.documentElement.setAttribute("data-theme","light");}}}})();</script>
</head><body>
""".format(title=title, desc=desc, url=url)


def main():
    tpl = io.open(os.path.join(ROOT, "dk/index.html"), encoding="utf-8").read()
    header = tpl[tpl.index('<a class="skip"'):tpl.index('<main id="main">')]
    footer = tpl[tpl.index('<footer class="footer">'):]
    links = dict(base=BASE, skat3=SKAT3, frad=FRAD, svmn=SVMN, amlov=AMLOV, komm=KOMM)
    for path, title, desc, body in PAGES:
        url = BASE + "/" + path + "/"
        full = (head(title, desc, url) + header + '<main id="main">\n<section class="page">\n  <div class="wrap">\n'
                + body.format(**links) + "  </div>\n</section>\n</main>\n\n" + footer)
        out = os.path.join(ROOT, path, "index.html")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        if os.path.isfile(out) and io.open(out, encoding="utf-8").read() == full:
            print("unchanged", path)
            continue
        io.open(out, "w", encoding="utf-8").write(full)
        print("wrote", path)


if __name__ == "__main__":
    main()
