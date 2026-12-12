#!/usr/bin/env python3
"""Four Swedish explainers for the Sweden section.

Run from the repository root:  python3 scripts/build-sv-articulos.py

Every figure is the inkomstår 2026 figure from Skatteverket's Belopp och procent
2026 page or from Teknisk beskrivning SKV 433, utgåva 36 (prisbasbelopp 59 200,
skiktgräns 643 000, brytpunkt 660 400, grundavdragets trappa, jobbskatteavdragets
koefficienter), and the average municipal rate from SCB.
"""
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://paycheckbrief.github.io"

SV = "https://www.skatteverket.se/privat/skatter/beloppochprocent/2026.4.1522bf3f19aea8075ba21.html"
SKV433 = ("https://www.skatteverket.se/download/18.1522bf3f19aea8075ba55c/1766385913260/"
          "teknisk-beskrivning-skv-433-2026-utgava-36.pdf")
SCB = ("https://www.scb.se/hitta-statistik/statistik-efter-amne/offentlig-ekonomi/"
       "finanser-for-den-kommunala-sektorn/kommunalskatterna/pong/statistiknyhet/kommunalskatterna-2026/")
JSA = "https://www4.skatteverket.se/rattsligvagledning/edition/2026.14/2940.html"
STATLIG = """
  <nav class="crumbs" aria-label="Brödsmulor"><a href="{base}/">Hem</a> <span>/</span> <a href="{base}/countries/">Länder</a> <span>/</span> <a href="{base}/sv/">Sverige</a> <span>/</span> <span aria-current="page">Statlig skatt 2026</span></nav>
  <h1>Statlig skatt 2026: brytpunkten är 660 400 kronor</h1>
  <div class="byline">Av <a href="{base}/author/mohamed-ahmed/">Mohamed Ahmed</a> &middot; Uppdaterad <time datetime="2026-12-12">12 december 2026</time> &middot; Kontrollerad mot Skatteverkets belopp och procent 2026 och SKV 433</div>
  <p class="lede">Statlig skatt betalar du först över 643 000 kronor i beskattningsbar inkomst. Det motsvarar en bruttolön på 660 400 kronor för den som inte fyllt 66 år.</p>

  <h2>Vad statlig skatt är</h2>
  <p>Sverige har två inkomstskatter på lön. Den kommunala delen betalas av alla och bestäms av var du bor. Den statliga delen är 20 procent och tas bara ut på den del av inkomsten som ligger över en gräns.</p>
  <p>Gränsen kallas skiktgräns och gäller den beskattningsbara förvärvsinkomsten, alltså lönen efter grundavdraget. För inkomstår 2026 är skiktgränsen 643 000 kronor, enligt Skatteverket.</p>
  <p>Den statliga skatten är inte en högre skattesats på hela lönen. Den läggs ovanpå den kommunala skatten och gäller bara kronorna ovanför gränsen.</p>

  <h2>Skiktgräns och brytpunkt</h2>
  <p>Skillnaden mellan de två begreppen ställer till mest förvirring. Skiktgränsen gäller den beskattningsbara inkomsten, medan brytpunkten gäller bruttolönen före grundavdrag.</p>
  <p>Eftersom grundavdraget är 17 345,60 kronor vid den inkomsten ligger brytpunkten omkring 17 400 kronor högre än skiktgränsen. Det är därför 643 000 och 660 400 är rätt svar på två olika frågor.</p>
  <div class="tablewrap"><table data-stack>
    <caption>Källa: Skatteverket, Belopp och procent 2026.</caption>
    <thead><tr><th>Begrepp</th><th>2026</th><th>Gäller</th></tr></thead>
    <tbody>
      <tr><td data-label="Begrepp">Skiktgräns</td><td data-label="2026">643 000 kr</td><td data-label="Gäller">Beskattningsbar inkomst</td></tr>
      <tr><td data-label="Begrepp">Brytpunkt, under 66 år</td><td data-label="2026">660 400 kr</td><td data-label="Gäller">Bruttolön</td></tr>
      <tr><td data-label="Begrepp">Brytpunkt, fyllda 66 år</td><td data-label="2026">760 500 kr</td><td data-label="Gäller">Bruttolön</td></tr>
      <tr><td data-label="Begrepp">Statlig inkomstskatt</td><td data-label="2026">20 %</td><td data-label="Gäller">Delen över skiktgränsen</td></tr>
    </tbody>
  </table></div>

  <h2>Varför brytpunkten ligger högre</h2>
  <p>Grundavdraget dras av innan skatten räknas, och vid höga inkomster är det som lägst 0,293 prisbasbelopp. Med prisbasbeloppet 59 200 kronor blir det 17 345,60 kronor.</p>
  <p>Lägg det till skiktgränsen och du hamnar strax under 660 400 kronor. Skatteverket rundar brytpunkten uppåt, och vid den lönen börjar den statliga skatten tas ut.</p>
  <p>Det betyder att en person med 660 000 kronor i bruttolön inte betalar någon statlig skatt alls, medan en person med 700 000 kronor betalar 20 procent på knappt 40 000 kronor.</p>

  <h2>Vad det kostar vid olika löner</h2>
  <p>Talen gäller en person under 66 år, en kommun med riksgenomsnittlig skattesats 32,38 procent och lön som enda inkomst. Statlig skatt är uträknad per månad.</p>
  <div class="tablewrap"><table data-stack>
    <caption>Källa: Skatteverket, Belopp och procent 2026 och SKV 433; egen beräkning.</caption>
    <thead><tr><th>Bruttolön per månad</th><th>Statlig skatt per månad</th><th>Netto per månad</th></tr></thead>
    <tbody>
      <tr><td data-label="Bruttolön per månad">55 000 kr</td><td data-label="Statlig skatt per månad">0 kr</td><td data-label="Netto per månad">41 870 kr</td></tr>
      <tr><td data-label="Bruttolön per månad">58 000 kr</td><td data-label="Statlig skatt per månad">594 kr</td><td data-label="Netto per månad">43 304 kr</td></tr>
      <tr><td data-label="Bruttolön per månad">60 000 kr</td><td data-label="Statlig skatt per månad">994 kr</td><td data-label="Netto per månad">44 257 kr</td></tr>
      <tr><td data-label="Bruttolön per månad">70 000 kr</td><td data-label="Statlig skatt per månad">2 994 kr</td><td data-label="Netto per månad">49 019 kr</td></tr>
    </tbody>
  </table></div>
  <p>Vid 58 000 kronor i månaden är den statliga skatten 594 kronor, ungefär som ett månadskort i kollektivtrafiken. Vid 70 000 kronor har den vuxit till knappt 3 000 kronor i månaden.</p>

  <h2>Marginalskatt över brytpunkten</h2>
  <p>Marginalskatten är skatten på nästa intjänade tusenlapp. Under brytpunkten ligger den på 24,66 procent i det här exemplet, eftersom jobbskatteavdraget fortfarande ökar med inkomsten.</p>
  <p>Över brytpunkten försvinner den effekten och kommunalskatten och den statliga skatten läggs ihop. Marginalskatten blir då 52,38 procent, vilket är 32,38 plus 20.</p>
  <p>Det är därför en löneökning på 1 000 kronor över brytpunkten ger omkring 476 kronor netto, medan samma höjning under brytpunkten ger ungefär 753 kronor.</p>

  <h2>Pensionärer och 66-årsgränsen</h2>
  <p>Den som fyllt 66 år vid inkomstårets ingång har en högre brytpunkt, 760 500 kronor, och ett förhöjt grundavdrag. Det högsta förhöjda grundavdraget är 179 100 kronor.</p>
  <p>Det gör att en pensionär kan tjäna betydligt mer innan den statliga skatten slår till. Räknaren på den här sidan gäller personer under 66 år och tar inte med det förhöjda grundavdraget.</p>

  <h2>Så räknas den statliga skatten fram</h2>
  <p>Ta en person med 700 000 kronor i bruttolön. Grundavdraget är 17 345,60 kronor, eftersom inkomsten ligger över 7,88 prisbasbelopp, och den beskattningsbara inkomsten blir 682 654,40 kronor.</p>
  <p>Kommunalskatten räknas på hela det beloppet med 32,38 procent och blir 221 083,50 kronor. Den statliga skatten räknas bara på skillnaden mot skiktgränsen, alltså 39 654,40 kronor, och blir 7 930,88 kronor.</p>
  <p>Jobbskatteavdraget är samtidigt på sin högsta nivå, 50 530,44 kronor, eftersom inkomsten ligger över 8,08 prisbasbelopp. Skatten landar på 178 483,94 kronor och nettot på 43 013 kronor i månaden.</p>

  <h2>Vanliga misstag</h2>
  <p>Det vanligaste misstaget är att lägga 20 procent på hela lönen så snart den passerar brytpunkten. Den statliga skatten gäller bara den del av den beskattningsbara inkomsten som ligger över 643 000 kronor.</p>
  <p>Ett annat är att använda skiktgränsen på bruttolönen. Skillnaden mellan 643 000 och 660 400 kronor är just grundavdraget vid den inkomsten, och den som blandar talen får fel svar på frågan om när skatten börjar.</p>
  <p>Ett tredje är att tro att jobbskatteavdraget gäller även den statliga skatten. Reduktionen räknas bara av mot den kommunala delen, och över brytpunkten fortsätter den inte att växa.</p>

  <h2>Frågor och svar</h2>
  <p><strong>När börjar jag betala statlig skatt?</strong> Vid 660 400 kronor i bruttolön för den som är under 66 år, vilket motsvarar 643 000 kronor i beskattningsbar inkomst.</p>
  <p><strong>Är statlig skatt 20 procent på hela lönen?</strong> Nej. Bara på den del av den beskattningsbara inkomsten som ligger över 643 000 kronor.</p>
  <p><strong>Räknas kapitalinkomster in?</strong> Nej. Kapitalinkomster beskattas separat med 30 procent och påverkar inte den statliga skatten på lön.</p>
  <p><strong>Gäller brytpunkten per år eller per månad?</strong> Per år. En månadslön på 58 000 kronor ger 696 000 kronor om året och ligger därmed över brytpunkten.</p>
  <p><strong>Varför skiljer sig min skatt från tabellen?</strong> Skattetabellen använder din kommuns sats och räknar preliminär skatt, medan exemplet här använder riksgenomsnittet.</p>

  <h2>Vad du kan göra</h2>
  <p>Räkna ut din beskattningsbara inkomst genom att dra grundavdraget från årslönen och jämför med 643 000 kronor. Ligger du strax över kan löneväxling eller ett pensionsavtal flytta ned dig under gränsen.</p>
  <p>Använd räknaren för lön efter skatt med din egen kommunalskatt om du vill se nettot före och efter brytpunkten.</p>

  <section id="sources" class="page">
  <div class="wrap">
    <h2>Källor</h2>
    <ul>
      <li>Skatteverket, Belopp och procent 2026: skiktgräns 643 000 kronor, brytpunkt 660 400 kronor under 66 år och 760 500 kronor från 66 år, statlig inkomstskatt 20 procent, förhöjt grundavdrag högst 179 100 kronor — <a href="{sv}" rel="nofollow noopener" target="_blank">skatteverket.se</a>.</li>
      <li>Skatteverket, Teknisk beskrivning SKV 433, utgåva 36: grundavdragets trappsteg, 0,293 prisbasbelopp vid hög inkomst — <a href="{skv433}" rel="nofollow noopener" target="_blank">skatteverket.se</a>.</li>
      <li>SCB, Kommunalskatterna 2026: genomsnittlig kommunalskatt 32,38 procent — <a href="{scb}" rel="nofollow noopener" target="_blank">scb.se</a>.</li>
    </ul>
    <p class="reviewed">Kontrollerad 12 december 2026. Allmän information, inte skatterådgivning.</p>
  </div>
  </section>
"""
JOBBSKATT = """
  <nav class="crumbs" aria-label="Brödsmulor"><a href="{base}/">Hem</a> <span>/</span> <a href="{base}/countries/">Länder</a> <span>/</span> <a href="{base}/sv/">Sverige</a> <span>/</span> <span aria-current="page">Jobbskatteavdrag 2026</span></nav>
  <h1>Jobbskatteavdrag 2026: så mycket sänks din skatt</h1>
  <div class="byline">Av <a href="{base}/author/mohamed-ahmed/">Mohamed Ahmed</a> &middot; Uppdaterad <time datetime="2026-12-12">12 december 2026</time> &middot; Kontrollerad mot Skatteverkets rättsliga vägledning och SKV 433</div>
  <p class="lede">Jobbskatteavdraget sänker skatten med upp till 50 530 kronor om året. Det räknas av mot kommunalskatten och påverkar inte den statliga skatten.</p>

  <h2>Vad reduktionen är</h2>
  <p>Jobbskatteavdraget är ingen avdragspost i deklarationen, trots namnet. Det är en skattereduktion som dras av från den kommunala inkomstskatten, alltså från den skatt du redan räknat fram.</p>
  <p>Det betyder att reduktionen inte minskar din beskattningsbara inkomst och inte heller påverkar den statliga skatten, begravningsavgiften eller public service-avgiften.</p>
  <p>Skatteverket räknar in reduktionen i skattetabellerna, så den syns aldrig som en egen rad på lönespecifikationen. Du behöver inte ansöka om den.</p>

  <h2>Trappstegen 2026</h2>
  <p>Reduktionen beräknas i fyra steg med prisbasbeloppet 59 200 kronor som måttstock. I varje steg räknas ett underlag fram, och underlaget multipliceras med skattesatsen för kommunal inkomstskatt minus 1,16 procentenheter.</p>
  <div class="tablewrap"><table data-stack>
    <caption>Källa: Skatteverket, rättslig vägledning 2026 och SKV 433, utgåva 36.</caption>
    <thead><tr><th>Arbetsinkomst</th><th>Underlag för reduktionen</th></tr></thead>
    <tbody>
      <tr><td data-label="Arbetsinkomst">Upp till 0,91 prisbasbelopp</td><td data-label="Underlag">Inkomsten minus grundavdraget</td></tr>
      <tr><td data-label="Arbetsinkomst">0,91 till 3,24 prisbasbelopp</td><td data-label="Underlag">0,91 prisbasbelopp plus 38,74 procent av inkomsten därutöver, minus grundavdraget</td></tr>
      <tr><td data-label="Arbetsinkomst">3,24 till 8,08 prisbasbelopp</td><td data-label="Underlag">1,813 prisbasbelopp plus 25,1 procent av inkomsten därutöver, minus grundavdraget</td></tr>
      <tr><td data-label="Arbetsinkomst">Över 8,08 prisbasbelopp</td><td data-label="Underlag">3,027 prisbasbelopp minus grundavdraget</td></tr>
    </tbody>
  </table></div>
  <p>Det sista steget är ett tak. Vid 8,08 prisbasbelopp, 478 336 kronor, slutar reduktionen att växa, och den högsta reduktionen blir 50 530 kronor om året vid riksgenomsnittlig skattesats.</p>

  <h2>Vad det ger vid olika löner</h2>
  <p>Tabellen visar reduktionen per månad för en person under 66 år med kommunalskatt 32,38 procent. Beloppet är det som dras av från skatten, inte ett tillägg till lönen.</p>
  <div class="tablewrap"><table data-stack>
    <caption>Källa: Skatteverket, SKV 433 och rättslig vägledning 2026; egen beräkning.</caption>
    <thead><tr><th>Bruttolön per månad</th><th>Reduktion per månad</th><th>Andel av lönen</th></tr></thead>
    <tbody>
      <tr><td data-label="Bruttolön per månad">20 000 kr</td><td data-label="Reduktion per månad">2 067 kr</td><td data-label="Andel av lönen">10,3 %</td></tr>
      <tr><td data-label="Bruttolön per månad">25 000 kr</td><td data-label="Reduktion per månad">2 614 kr</td><td data-label="Andel av lönen">10,5 %</td></tr>
      <tr><td data-label="Bruttolön per månad">30 000 kr</td><td data-label="Reduktion per månad">3 162 kr</td><td data-label="Andel av lönen">10,5 %</td></tr>
      <tr><td data-label="Bruttolön per månad">35 000 kr</td><td data-label="Reduktion per månad">3 710 kr</td><td data-label="Andel av lönen">10,6 %</td></tr>
      <tr><td data-label="Bruttolön per månad">40 000 kr</td><td data-label="Reduktion per månad">4 211 kr</td><td data-label="Andel av lönen">10,5 %</td></tr>
    </tbody>
  </table></div>
  <p>Reduktionen ligger kring 10 procent av lönen i hela spannet 20 000 till 40 000 kronor. Det är därför en schablon på 30 procents skatt blir fel: den bortser från en reduktion som är värd flera tusen kronor i månaden.</p>

  <h2>Varför 31,22 procent</h2>
  <p>Reduktionen räknas med kommunalskatten exklusive 1,16 procentenheter för begravningsavgift och avgift till trossamfund. Med riksgenomsnittet 32,38 procent blir satsen 31,22 procent.</p>
  <p>Anledningen är att de avgifterna inte får påverkas av skattereduktioner. Skatteverket räknar därför alltid bort dem innan reduktionen beräknas.</p>

  <h2>Vem som inte får den</h2>
  <p>Den som fyllt 66 år vid inkomstårets ingång har egna regler med högre belopp, och den som inte har arbetsinkomst får ingen reduktion alls. Kapitalinkomster och pension räknas inte som arbetsinkomst.</p>
  <p>Den som varit obegränsat skattskyldig bara en del av året får en tolftedel av reduktionen för varje månad. Det gäller till exempel den som flyttat in eller ut ur Sverige under året.</p>

  <h2>Så räknas reduktionen fram</h2>
  <p>Ta 30 000 kronor i månaden, alltså 360 000 kronor om året. Inkomsten ligger mellan 3,24 och 8,08 prisbasbelopp, så underlaget blir 1,813 prisbasbelopp plus 25,1 procent av inkomsten därutöver, minus grundavdraget.</p>
  <p>1,813 prisbasbelopp är 107 329,60 kronor och 25,1 procent av 168 192 kronor blir 42 216,19 kronor. Summan minskad med grundavdraget 27 995,20 kronor ger 121 550,59 kronor.</p>
  <p>Underlaget multipliceras med 31,22 procent, och reduktionen blir 37 948,09 kronor om året, alltså 3 162,34 kronor i månaden. Det är den summa som dras av från kommunalskatten på 107 503 kronor.</p>

  <h2>Reduktionen och marginalskatten</h2>
  <p>Eftersom reduktionen ökar med inkomsten sänker den marginalskatten. I intervallet mellan 3,24 och 8,08 prisbasbelopp ökar reduktionen med 25,1 procent av varje extra krona, och den sänkningen vägs mot kommunalskatten.</p>
  <p>Resultatet blir en marginalskatt på 24,66 procent i stället för 32,38. Över 8,08 prisbasbelopp slutar reduktionen att öka, och marginalskatten blir kommunalskatten i sin helhet.</p>

  <h2>Frågor och svar</h2>
  <p><strong>Hur mycket är jobbskatteavdraget 2026?</strong> Som mest 50 530 kronor om året vid riksgenomsnittlig kommunalskatt, vilket motsvarar 4 211 kronor i månaden.</p>
  <p><strong>Är det ett avdrag eller en reduktion?</strong> En reduktion. Den dras av från den kommunala skatten, inte från inkomsten.</p>
  <p><strong>Måste jag ansöka?</strong> Nej. Skatteverket räknar in den i skattetabellen som arbetsgivaren använder.</p>
  <p><strong>Påverkar den statlig skatt?</strong> Nej. Den räknas bara av mot kommunal inkomstskatt.</p>
  <p><strong>Varför skiljer sig beloppet mellan kommuner?</strong> Därför att reduktionen räknas med kommunens egen skattesats, som varierar mellan kommuner.</p>

  <h2>Vad du kan göra</h2>
  <p>Jämför skatten på din lönespecifikation med räknaren för lön efter skatt. Skillnaden brukar bero på kommunalskatten och på att tabellen använder preliminär skatt.</p>
  <p>Om du planerar att byta kommun, räkna om nettot med den nya kommunens sats innan du bestämmer dig. Några procentenheter slår igenom på hela den beskattningsbara inkomsten.</p>

  <section id="sources" class="page">
  <div class="wrap">
    <h2>Källor</h2>
    <ul>
      <li>Skatteverket, rättslig vägledning 2026: jobbskatteavdragets fyra steg, 0,91, 3,24 och 8,08 prisbasbelopp, 38,74 procent och 25,1 procent, 3,027 prisbasbelopp vid hög inkomst — <a href="{jsa}" rel="nofollow noopener" target="_blank">skatteverket.se</a>.</li>
      <li>Skatteverket, Teknisk beskrivning SKV 433, utgåva 36: reduktionen beräknas med kommunalskatten exklusive 1,16 procentenheter för begravningsavgift och avgift till trossamfund — <a href="{skv433}" rel="nofollow noopener" target="_blank">skatteverket.se</a>.</li>
      <li>Skatteverket, Belopp och procent 2026: prisbasbelopp 59 200 kronor — <a href="{sv}" rel="nofollow noopener" target="_blank">skatteverket.se</a>.</li>
      <li>SCB, Kommunalskatterna 2026: genomsnittlig kommunalskatt 32,38 procent — <a href="{scb}" rel="nofollow noopener" target="_blank">scb.se</a>.</li>
    </ul>
    <p class="reviewed">Kontrollerad 12 december 2026. Allmän information, inte skatterådgivning.</p>
  </div>
  </section>
"""

KOMMUNAL = """
  <nav class="crumbs" aria-label="Brödsmulor"><a href="{base}/">Hem</a> <span>/</span> <a href="{base}/countries/">Länder</a> <span>/</span> <a href="{base}/sv/">Sverige</a> <span>/</span> <span aria-current="page">Kommunalskatt 2026</span></nav>
  <h1>Kommunalskatt 2026: 32,38 procent i riksgenomsnitt</h1>
  <div class="byline">Av <a href="{base}/author/mohamed-ahmed/">Mohamed Ahmed</a> &middot; Uppdaterad <time datetime="2026-12-12">12 december 2026</time> &middot; Kontrollerad mot SCB:s kommunalskattestatistik och Skatteverkets belopp för 2026</div>
  <p class="lede">Kommunalskatten är 32,38 procent i riksgenomsnitt 2026. Din egen sats står i skattetabellen och skiljer sig mellan kommuner.</p>

  <h2>Vad kommunalskatten består av</h2>
  <p>Satsen är summan av två delar: kommunalskatten och regionskatten. Båda bestäms lokalt och redovisas tillsammans som en procentsats i skattetabellen.</p>
  <p>På lönen betalas den på den beskattningsbara förvärvsinkomsten, alltså efter grundavdraget. Det är därför två personer med samma bruttolön men olika kommun kan få olika netto.</p>
  <p>Kommunalskatten är den största skatten för de flesta löntagare. Den statliga skatten på 20 procent träffar bara inkomster över skiktgränsen.</p>

  <h2>Rikssnittet 2026</h2>
  <p>Statistiska centralbyrån räknar fram den genomsnittliga kommunala skattesatsen varje år. För 2026 är den 32,38 procent, enligt SCB:s statistik över kommunalskatterna.</p>
  <p>Skatteverket anger samma siffra som riksgenomsnitt i sina exempel. Den används också i räknarna på den här sidan när du inte anger din egen kommun.</p>
  <p>Snittet är inte samma sak som en typisk kommun. Satserna varierar mellan kommuner, och skillnaden kan vara flera procentenheter.</p>

  <h2>Vad skillnaden betyder</h2>
  <p>Tabellen visar nettot vid 30 000 kronor i månaden med tre olika kommunalskattesatser. Jobbskatteavdraget räknas om med varje sats, eftersom reduktionen beräknas med kommunens egen procentsats.</p>
  <div class="tablewrap"><table data-stack>
    <caption>Källa: Skatteverket, Belopp och procent 2026 och SKV 433; egen beräkning.</caption>
    <thead><tr><th>Kommunalskatt</th><th>Skatt per månad</th><th>Netto per månad</th></tr></thead>
    <tbody>
      <tr><td data-label="Kommunalskatt">30,38 %</td><td data-label="Skatt per månad">5 446 kr</td><td data-label="Netto per månad">24 555 kr</td></tr>
      <tr><td data-label="Kommunalskatt">32,38 %</td><td data-label="Skatt per månad">5 796 kr</td><td data-label="Netto per månad">24 204 kr</td></tr>
      <tr><td data-label="Kommunalskatt">34,38 %</td><td data-label="Skatt per månad">6 147 kr</td><td data-label="Netto per månad">23 853 kr</td></tr>
    </tbody>
  </table></div>
  <p>Två procentenheter hit eller dit flyttar nettot med omkring 350 kronor i månaden vid den lönen. Över ett år blir det ungefär 4 200 kronor, vilket är mer än en månadslön efter skatt för många.</p>

  <h2>Begravningsavgiften är inte kommunalskatt</h2>
  <p>Begravningsavgiften och avgiften till trossamfund tas ut via skattsedeln men är inte kommunal inkomstskatt. I skattetabellerna räknas de som 1,16 procentenheter ovanpå kommunalskatten.</p>
  <p>Det är därför jobbskatteavdraget räknas med kommunalskatten minus 1,16 procentenheter. Avgifterna får inte påverkas av skattereduktioner.</p>
  <p>Skatteverket anger att den sammanlagda skatte- och avgiftssatsen för inkomstår 2026 har beräknats till 34 procent i sina tabeller, alltså 32,84 procent kommunalskatt plus 1,16 procentenheter.</p>

  <h2>Så hittar du din sats</h2>
  <p>Din kommunalskatt står i skattetabellen på lönespecifikationen, som ett nummer mellan 29 och 42. Numret är den sammanlagda skatte- och avgiftssatsen, inte bara kommunalskatten.</p>
  <p>Skatteverket publicerar kommunala skattesatser per kommun och region. Slå upp din kommun där och lägg ihop kommunens och regionens sats.</p>

  <h2>Vad du betalar över ett år</h2>
  <p>En kommunalskatt på 32,38 procent låter som en siffra i mitten, men på en årslön blir den snabbt den största utgiftsposten i privatekonomin. Vid 30 000 kronor i månaden är den kommunala skatten 107 503 kronor om året.</p>
  <p>Jobbskatteavdraget på 37 948 kronor dras av från den summan, så den skatt du faktiskt betalar blir 69 555 kronor. Det är 19,3 procent av bruttolönen, inte 32,38.</p>
  <p>Skillnaden mellan procentsatsen och det du betalar är anledningen till att en procentsats på skattesedeln inte går att översätta direkt till ett netto.</p>

  <h2>Kommuner med olika sats</h2>
  <p>Sveriges kommuner och regioner sätter sina satser själva, och skillnaden mellan den lägsta och den högsta sammanlagda satsen är flera procentenheter. Skattetabellerna är numrerade från 29 till 42 för att täcka spannet.</p>
  <p>För dig som löntagare är satsen inte valfri. Den bestäms av var du är folkbokförd den 1 november året före inkomståret, inte av var du utför arbetet.</p>

  <h2>Frågor och svar</h2>
  <p><strong>Hur hög är kommunalskatten 2026?</strong> 32,38 procent i riksgenomsnitt enligt SCB. Din egen sats beror på kommun och region.</p>
  <p><strong>Ingår regionskatten?</strong> Ja. Siffran 32,38 procent är kommunalskatt plus regionskatt.</p>
  <p><strong>Varför skiljer sig min skatt från grannens?</strong> Samma lön i två kommuner ger olika netto, eftersom satserna skiljer sig och jobbskatteavdraget räknas om.</p>
  <p><strong>Kan jag välja skattesats?</strong> Nej. Satsen bestäms av var du är folkbokförd, inte av var du arbetar.</p>
  <p><strong>Är kyrkoavgiften med?</strong> Nej. Den är frivillig och betalas bara av den som är medlem i ett trossamfund som tar ut avgift.</p>

  <h2>Vad du kan göra</h2>
  <p>Slå upp din kommuns och din regions sats och skriv in summan i räknaren för lön efter skatt. Då stämmer nettot bättre med lönespecifikationen än med riksgenomsnittet.</p>
  <p>Jämför två kommuner innan du flyttar om nettot spelar roll i beslutet. Skillnaden syns tydligast på årsbasis, inte på en enstaka månadslön.</p>

  <section id="sources" class="page">
  <div class="wrap">
    <h2>Källor</h2>
    <ul>
      <li>SCB, Kommunalskatterna 2026: genomsnittlig kommunal skattesats 32,38 procent — <a href="{scb}" rel="nofollow noopener" target="_blank">scb.se</a>.</li>
      <li>Skatteverket, Belopp och procent 2026: genomsnittlig kommunal skattesats 32,38 procent — <a href="{sv}" rel="nofollow noopener" target="_blank">skatteverket.se</a>.</li>
      <li>Skatteverket, Teknisk beskrivning SKV 433, utgåva 36: begravningsavgift och avgift till trossamfund räknas som 1,16 procentenheter, sammanlagd skatte- och avgiftssats 34 procent — <a href="{skv433}" rel="nofollow noopener" target="_blank">skatteverket.se</a>.</li>
    </ul>
    <p class="reviewed">Kontrollerad 12 december 2026. Allmän information, inte skatterådgivning.</p>
  </div>
  </section>
"""

LON30 = """
  <nav class="crumbs" aria-label="Brödsmulor"><a href="{base}/">Hem</a> <span>/</span> <a href="{base}/countries/">Länder</a> <span>/</span> <a href="{base}/sv/">Sverige</a> <span>/</span> <span aria-current="page">30 000 i lön efter skatt</span></nav>
  <h1>30 000 kronor i lön: 24 204 kronor efter skatt</h1>
  <div class="byline">Av <a href="{base}/author/mohamed-ahmed/">Mohamed Ahmed</a> &middot; Uppdaterad <time datetime="2026-12-12">12 december 2026</time> &middot; Kontrollerad mot Skatteverkets belopp och procent 2026 och SKV 433</div>
  <p class="lede">Du behåller 81 procent av lönen efter skatt. På en månadslön på 30 000 kronor blir det 24 204 kronor med riksgenomsnittlig kommunalskatt.</p>

  <h2>Från brutto till netto</h2>
  <p>Utgångspunkten är 360 000 kronor om året. Grundavdraget blir 27 995,20 kronor, eftersom inkomsten ligger i intervallet där avdraget är 0,77 prisbasbelopp minus 10 procent av inkomsten över 3,11 prisbasbelopp.</p>
  <p>Den beskattningsbara inkomsten blir 332 004,80 kronor. Därifrån räknas kommunalskatten med 32,38 procent, och jobbskatteavdraget dras av från skatten. Ingen statlig skatt tillkommer, eftersom inkomsten ligger under skiktgränsen.</p>
  <div class="tablewrap"><table data-stack>
    <caption>Källa: Skatteverket, Belopp och procent 2026 och SKV 433; egen beräkning.</caption>
    <thead><tr><th>Post</th><th>Per månad</th><th>Per år</th></tr></thead>
    <tbody>
      <tr><td data-label="Post">Bruttolön</td><td data-label="Per månad">30 000 kr</td><td data-label="Per år">360 000 kr</td></tr>
      <tr><td data-label="Post">Grundavdrag</td><td data-label="Per månad">2 333 kr</td><td data-label="Per år">27 995 kr</td></tr>
      <tr><td data-label="Post">Beskattningsbar inkomst</td><td data-label="Per månad">27 667 kr</td><td data-label="Per år">332 005 kr</td></tr>
      <tr><td data-label="Post">Kommunalskatt 32,38 %</td><td data-label="Per månad">8 959 kr</td><td data-label="Per år">107 503 kr</td></tr>
      <tr><td data-label="Post">Jobbskatteavdrag</td><td data-label="Per månad">3 162 kr</td><td data-label="Per år">37 948 kr</td></tr>
      <tr><td data-label="Post">Skatt att betala</td><td data-label="Per månad">5 796 kr</td><td data-label="Per år">69 555 kr</td></tr>
      <tr><td data-label="Post">Netto</td><td data-label="Per månad">24 204 kr</td><td data-label="Per år">290 445 kr</td></tr>
    </tbody>
  </table></div>
  <p>Skattetrycket blir 19,3 procent av bruttolönen. Det är lägre än de 30 procent som många räknar med, och förklaringen är jobbskatteavdraget på nästan 3 200 kronor i månaden.</p>

  <h2>Vad som händer om lönen ändras</h2>
  <p>Marginalskatten vid den här lönen är 24,66 procent. En höjning på 1 000 kronor i månaden ger därför 753 kronor mer netto, inte 700 och inte 660.</p>
  <p>Höjningen påverkar också grundavdraget, som sjunker när inkomsten stiger i intervallet mellan 3,11 och 7,88 prisbasbelopp. Det är en del av förklaringen till att marginaleffekten inte är exakt kommunalskatten.</p>
  <p>Vid 35 000 kronor i månaden blir nettot 27 971 kronor, och vid 40 000 kronor 31 727 kronor. Skillnaden mellan 30 000 och 40 000 är alltså 7 523 kronor netto för 10 000 kronor mer i bruttolön.</p>

  <h2>Andra löner</h2>
  <p>Samma beräkning för fyra lönenivåer, med riksgenomsnittlig kommunalskatt och utan kyrkoavgift eller andra avdrag.</p>
  <div class="tablewrap"><table data-stack>
    <caption>Källa: Skatteverket, Belopp och procent 2026 och SKV 433; egen beräkning.</caption>
    <thead><tr><th>Bruttolön per månad</th><th>Netto per månad</th><th>Andel av lönen</th></tr></thead>
    <tbody>
      <tr><td data-label="Bruttolön per månad">25 000 kr</td><td data-label="Netto per månad">20 437 kr</td><td data-label="Andel av lönen">81,7 %</td></tr>
      <tr><td data-label="Bruttolön per månad">30 000 kr</td><td data-label="Netto per månad">24 204 kr</td><td data-label="Andel av lönen">80,7 %</td></tr>
      <tr><td data-label="Bruttolön per månad">35 000 kr</td><td data-label="Netto per månad">27 971 kr</td><td data-label="Andel av lönen">79,9 %</td></tr>
      <tr><td data-label="Bruttolön per månad">40 000 kr</td><td data-label="Netto per månad">31 727 kr</td><td data-label="Andel av lönen">79,3 %</td></tr>
    </tbody>
  </table></div>
  <p>Andelen netto sjunker långsamt när lönen stiger. Den stora förändringen kommer först vid brytpunkten för statlig skatt, där marginaleffekten går från 24,66 till 52,38 procent.</p>

  <h2>Vad som inte ingår</h2>
  <p>Kyrkoavgift, begravningsavgift och public service-avgift är inte med i siffrorna. Inte heller förmåner som tjänstebil eller bostadsförmån, som höjer den beskattningsbara inkomsten utan att synas i kontantlönen.</p>
  <p>Avdrag du gör i deklarationen, som resor till arbetet och ränteavdrag, påverkar skatten först i efterhand. De syns som återbäring eller kvarskatt, inte i månadslönen.</p>

  <h2>Så räknas de 5 796 kronorna fram</h2>
  <p>Först dras grundavdraget från årslönen på 360 000 kronor. Avdraget är 27 995,20 kronor, och kvar blir 332 004,80 kronor i beskattningsbar inkomst.</p>
  <p>Sedan räknas kommunalskatten på det beloppet med 32,38 procent, vilket ger 107 503,15 kronor om året. Ingen statlig skatt tillkommer, eftersom inkomsten ligger under skiktgränsen 643 000 kronor.</p>
  <p>Till sist dras jobbskatteavdraget på 37 948,09 kronor av, och kvar blir 69 555,06 kronor i skatt, alltså 5 796,26 kronor i månaden. Nettolönen blir 24 203,74 kronor.</p>

  <h2>Om du har flera inkomster</h2>
  <p>Grundavdraget räknas en gång per person och år, inte en gång per arbetsgivare. Har du två jobb läggs inkomsterna ihop i deklarationen, och avdraget fördelas efter den sammanlagda inkomsten.</p>
  <p>Jobbskatteavdraget räknas på den sammanlagda arbetsinkomsten. Två deltidsjobb ger därför inte dubbelt avdrag, men de kan ge högre reduktion än ett jobb med samma totala lön, eftersom reduktionen trappas av.</p>
  <p>Under året drar varje arbetsgivare skatt enligt sin tabell. Om fördelningen blir fel syns det först i deklarationen, som återbäring eller kvarskatt.</p>

  <h2>Frågor och svar</h2>
  <p><strong>Hur mycket skatt betalar man på 30 000 i månaden?</strong> 5 796 kronor i månaden med riksgenomsnittlig kommunalskatt, alltså 69 555 kronor om året.</p>
  <p><strong>Är 24 204 kronor exakt?</strong> Det är exakt enligt Skatteverkets regler för 2026 med den angivna kommunalskatten. Din egen kommuns sats ändrar beloppet.</p>
  <p><strong>Hur mycket ger 1 000 kronor mer i lön?</strong> 753 kronor mer netto i månaden vid den här lönen.</p>
  <p><strong>När börjar jag betala statlig skatt?</strong> Vid 660 400 kronor i bruttolön, alltså en bit över 55 000 kronor i månaden.</p>
  <p><strong>Varför skiljer sig summan från lönespecifikationen?</strong> Tabellen räknar preliminär skatt och använder din kommuns sats, medan exemplet här använder riksgenomsnittet.</p>

  <h2>Vad du kan göra</h2>
  <p>Skriv in din egen kommunalskatt i räknaren för lön efter skatt och jämför med lönespecifikationen. Skillnaden brukar vara några hundra kronor i månaden.</p>
  <p>Räkna på nettot före ett lönesamtal, inte på bruttot. Det är nettot som betalar hyran, och marginaleffekten avgör vad en höjning faktiskt är värd.</p>

  <section id="sources" class="page">
  <div class="wrap">
    <h2>Källor</h2>
    <ul>
      <li>Skatteverket, Belopp och procent 2026: prisbasbelopp 59 200 kronor, skiktgräns 643 000 kronor, brytpunkt 660 400 kronor, statlig inkomstskatt 20 procent — <a href="{sv}" rel="nofollow noopener" target="_blank">skatteverket.se</a>.</li>
      <li>Skatteverket, Teknisk beskrivning SKV 433, utgåva 36: grundavdragets trappsteg och jobbskatteavdragets koefficienter — <a href="{skv433}" rel="nofollow noopener" target="_blank">skatteverket.se</a>.</li>
      <li>Skatteverket, rättslig vägledning 2026: jobbskatteavdragets fyra steg — <a href="{jsa}" rel="nofollow noopener" target="_blank">skatteverket.se</a>.</li>
      <li>SCB, Kommunalskatterna 2026: genomsnittlig kommunalskatt 32,38 procent — <a href="{scb}" rel="nofollow noopener" target="_blank">scb.se</a>.</li>
    </ul>
    <p class="reviewed">Kontrollerad 12 december 2026. Allmän information, inte skatterådgivning.</p>
  </div>
  </section>
"""

PAGES = [
    ("sv/statlig-skatt-2026", "Statlig skatt 2026: brytpunkten är 660 400 kronor",
     "Statlig skatt 2026: skiktgräns 643 000 kronor, brytpunkt 660 400 kronor, 20 procent över gränsen och marginalskatt 52,38 procent. Vad det kostar vid olika löner.",
     STATLIG),
    ("sv/jobbskatteavdrag-2026", "Jobbskatteavdrag 2026: så mycket sänks din skatt",
     "Jobbskatteavdraget 2026: de fyra trappstegen, 0,91, 3,24 och 8,08 prisbasbelopp, 31,22 procents sats och upp till 50 530 kronor om året i sänkt skatt.",
     JOBBSKATT),
    ("sv/kommunalskatt-2026", "Kommunalskatt 2026: 32,38 procent i riksgenomsnitt",
     "Kommunalskatten 2026 är 32,38 procent i snitt enligt SCB. Vad satsen består av, vad två procentenheter betyder för nettot och varför jobbskatteavdraget räknas med 31,22 procent.",
     KOMMUNAL),
    ("sv/lon-30000-efter-skatt", "30 000 kronor i lön: 24 204 kronor efter skatt",
     "Vad en lön på 30 000 kronor ger efter skatt 2026: grundavdrag, kommunalskatt, jobbskatteavdrag och netto 24 204 kronor. Plus nettot vid 25 000, 35 000 och 40 000.",
     LON30),
]


def head(title, desc, url):
    return """<!doctype html>
<html lang="sv">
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
<script type="application/ld+json">{{"@context": "https://schema.org", "@type": "Article", "headline": "{title}", "url": "{url}", "inLanguage": "sv", "author": {{"@type": "Person", "name": "Mohamed Ahmed"}}, "dateModified": "2026-12-12", "isPartOf": {{"@type": "WebSite", "name": "Paycheck Brief", "url": "https://paycheckbrief.github.io/"}}}}</script>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-9898064025317595" crossorigin="anonymous"></script>
<script data-goatcounter="https://paychecknerd.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
<script>(function(){{try{{var t=localStorage.getItem("pb-theme");if(t!=="dark"&&t!=="light"){{t="dark";}}document.documentElement.setAttribute("data-theme",t);}}catch(e){{document.documentElement.setAttribute("data-theme","light");}}}})();</script>
</head><body>
""".format(title=title, desc=desc, url=url)


def main():
    tpl = io.open(os.path.join(ROOT, "sv/index.html"), encoding="utf-8").read()
    header = tpl[tpl.index('<a class="skip"'):tpl.index('<main id="main">')]
    footer = tpl[tpl.index('<footer class="footer">'):]
    links = dict(base=BASE, sv=SV, skv433=SKV433, scb=SCB, jsa=JSA)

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
