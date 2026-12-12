#!/usr/bin/env python3
"""Four Norwegian explainers for the Norway section.

Run from the repository root:  python3 scripts/build-no-articulos.py

Every figure is the 2026 figure from Skatteetaten: personfradrag 114 540 kroner,
minstefradrag 46 prosent med tak på 95 700, trinnskattens fem trinn, trygdeavgift
7,6 prosent med nedre grense 99 650, og 22 prosent skatt på alminnelig inntekt.
"""
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://paycheckbrief.github.io"

Z2 = "https://www.skatteetaten.no/rettskilder/type/handboker/skatte-abc/gjeldende/z-2-skatte--og-avgiftssatser/Z-2.001/"
TRYGD = "https://www.skatteetaten.no/satser/trygdeavgift/"
TRINN = "https://www.skatteetaten.no/satser/trinnskatt/"
TRINNSKATT = """
  <nav class="crumbs" aria-label="Brødsmuler"><a href="{base}/">Hjem</a> <span>/</span> <a href="{base}/countries/">Land</a> <span>/</span> <a href="{base}/no/">Norge</a> <span>/</span> <span aria-current="page">Trinnskatt 2026</span></nav>
  <h1>Trinnskatt 2026: satsene og grensene</h1>
  <div class="byline">Av <a href="{base}/author/mohamed-ahmed/">Mohamed Ahmed</a> &middot; Oppdatert <time datetime="2026-12-12">12. desember 2026</time> &middot; Kontrollert mot Skatteetatens satser for 2026</div>
  <p class="lede">Trinnskatten beregnes av bruttolønnen, ikke av inntekten etter fradrag. Derfor betaler du den selv om du har høye fradrag.</p>

  <h2>Hva trinnskatt er</h2>
  <p>Trinnskatt er en statlig skatt på personinntekt. Den beregnes av bruttolønnen før minstefradrag og personfradrag, og den kommer i tillegg til skatten på alminnelig inntekt på 22 prosent.</p>
  <p>Fordi grunnlaget er bruttolønn, hjelper det ikke å ha store fradrag. Fradragene senker bare skatten på alminnelig inntekt, ikke trinnskatten.</p>
  <p>Trinnskatten har fem trinn i 2026. Hvert trinn gjelder bare den delen av inntekten som ligger over grensen for trinnet, ikke hele lønnen.</p>

  <h2>Satsene for 2026</h2>
  <p>Grensene og satsene er fastsatt i skattevedtaket for 2026 og publisert av Skatteetaten. Tallene nedenfor er de samme som kalkulatoren på denne siden bruker.</p>
  <div class="tablewrap"><table data-stack>
    <caption>Kilde: Skatteetaten, trinnskatt og skatte- og avgiftssatser for 2026.</caption>
    <thead><tr><th>Trinn</th><th>Grense</th><th>Sats</th></tr></thead>
    <tbody>
      <tr><td data-label="Trinn">Trinn 1</td><td data-label="Grense">226 100 kr</td><td data-label="Sats">1,7 %</td></tr>
      <tr><td data-label="Trinn">Trinn 2</td><td data-label="Grense">318 300 kr</td><td data-label="Sats">4,0 %</td></tr>
      <tr><td data-label="Trinn">Trinn 3</td><td data-label="Grense">725 050 kr</td><td data-label="Sats">13,7 %</td></tr>
      <tr><td data-label="Trinn">Trinn 4</td><td data-label="Grense">980 100 kr</td><td data-label="Sats">16,8 %</td></tr>
      <tr><td data-label="Trinn">Trinn 5</td><td data-label="Grense">1 467 200 kr</td><td data-label="Sats">17,8 %</td></tr>
    </tbody>
  </table></div>

  <h2>Regneeksempel med 50 000 i måneden</h2>
  <p>En årslønn på 600 000 kroner ligger i trinn 2. Trinn 1 gjelder inntekten mellom 226 100 og 318 300 kroner, og trinn 2 gjelder inntekten mellom 318 300 og 600 000 kroner.</p>
  <div class="tablewrap"><table data-stack>
    <caption>Kilde: Skatteetaten, trinnskatt 2026; egen beregning.</caption>
    <thead><tr><th>Beregning</th><th>Beløp</th></tr></thead>
    <tbody>
      <tr><td data-label="Beregning">Trinn 1: 1,7 % av 92 200 kr</td><td data-label="Beløp">1 567 kr</td></tr>
      <tr><td data-label="Beregning">Trinn 2: 4,0 % av 281 700 kr</td><td data-label="Beløp">11 268 kr</td></tr>
      <tr><td data-label="Beregning">Trinnskatt i alt</td><td data-label="Beløp">12 835 kr</td></tr>
    </tbody>
  </table></div>
  <p>Trinnskatten blir 12 835 kroner i året, altså omtrent 1 070 kroner i måneden. Den kommer på toppen av skatten på alminnelig inntekt og trygdeavgiften.</p>

  <h2>Trygdeavgiften kommer i tillegg</h2>
  <p>Trygdeavgiften er 7,6 prosent av lønnsinntekten over 99 650 kroner. Den beregnes også av bruttolønnen, men den er en egen avgift og ikke en del av trinnskatten.</p>
  <p>Ved 600 000 kroner blir trygdeavgiften 38 027 kroner. Den trekkes sammen med skatten på lønnsslippen, men har eget grunnlag og egne regler.</p>

  <h2>Hva trinnskatten betyr for marginalskatten</h2>
  <p>Når du tjener mer, øker trinnskatten bare med satsen i det trinnet du er i. En ekstra tusenlapp i trinn 2 beskattes med 4,0 prosent i trinnskatt, ikke med 13,7 eller 17,8.</p>
  <p>Den samlede marginalskatten er summen av 22 prosent, trinnskattesatsen og trygdeavgiften. I trinn 2 blir den omtrent 33,6 prosent, og i trinn 5 omtrent 47,4 prosent.</p>
  <p>Det er derfor lønnsøkninger gir ulikt utbytte avhengig av hvor i trinnene du ligger, og hvorfor en beregning uten trinnskatt blir for optimistisk.</p>

  <h2>Spørsmål og svar</h2>
  <p><strong>Når begynner trinnskatten?</strong> Ved 226 100 kroner i personinntekt i 2026, altså omtrent 18 842 kroner i måneden.</p>
  <p><strong>Gjelder trinnskatten hele lønnen?</strong> Nei. Hvert trinn gjelder bare inntekten mellom trinnets grense og grensen over.</p>
  <p><strong>Kan fradrag fjerne trinnskatten?</strong> Nei. Trinnskatten beregnes av bruttolønn, mens fradragene virker på skatten på alminnelig inntekt.</p>
  <p><strong>Er trygdeavgift det samme som trinnskatt?</strong> Nei. Det er to forskjellige avgifter med hvert sitt grunnlag, selv om begge beregnes av bruttolønnen.</p>
  <p><strong>Hvorfor skiller tallet seg fra skattemeldingen?</strong> Fordi skattemeldingen regner med alle fradrag du fører selv, og med eventuell formuesskatt.</p>

  <h2>Dette kan du gjøre</h2>
  <p>Finn ut hvilket trinn lønnen din ligger i, og regn ut hvor mye en lønnsøkning faktisk gir etter skatt. Ligger du nær en trinnsgrense, kan det lønne seg å vite hvor grensen går.</p>
  <p>Bruk kalkulatoren for lønn etter skatt med din egen kommune for å se hele bildet, ikke bare trinnskatten.</p>

  <section id="sources" class="page">
  <div class="wrap">
    <h2>Kilder</h2>
    <ul>
      <li>Skatteetaten, trinnskatt: satser og grenser for 2026 — <a href="{trinn}" rel="nofollow noopener" target="_blank">skatteetaten.no</a>.</li>
      <li>Skatteetaten, skatte- og avgiftssatser: personfradrag 114 540 kroner og satser for 2026 — <a href="{z2}" rel="nofollow noopener" target="_blank">skatteetaten.no</a>.</li>
      <li>Skatteetaten, trygdeavgift: 7,6 prosent av lønnsinntekt og nedre grense 99 650 kroner — <a href="{trygd}" rel="nofollow noopener" target="_blank">skatteetaten.no</a>.</li>
    </ul>
    <p class="reviewed">Kontrollert 12. desember 2026. Generell informasjon, ikke skatterådgivning.</p>
  </div>
  </section>
"""

MINSTE = """
  <nav class="crumbs" aria-label="Brødsmuler"><a href="{base}/">Hjem</a> <span>/</span> <a href="{base}/countries/">Land</a> <span>/</span> <a href="{base}/no/">Norge</a> <span>/</span> <span aria-current="page">Minstefradrag 2026</span></nav>
  <h1>Minstefradrag 2026: 46 prosent, maks 95 700 kroner</h1>
  <div class="byline">Av <a href="{base}/author/mohamed-ahmed/">Mohamed Ahmed</a> &middot; Oppdatert <time datetime="2026-12-12">12. desember 2026</time> &middot; Kontrollert mot Skatteetatens satser for 2026</div>
  <p class="lede">Minstefradraget gir deg 46 prosent av lønnen i fradrag. Over 208 000 kroner stopper det på 95 700 kroner.</p>

  <h2>Hva minstefradraget er</h2>
  <p>Minstefradraget er et standardfradrag som alle med lønnsinntekt får automatisk. Det skal dekke kostnader ved å ha jobb, og du trenger ikke dokumentere noe for å få det.</p>
  <p>Fradraget er 46 prosent av lønnsinntekten, men aldri mer enn 95 700 kroner i 2026. Taket nås ved en årslønn på omtrent 208 000 kroner.</p>
  <p>Det trekkes fra i lønnsinntekten før skatten på alminnelig inntekt beregnes. Det påvirker ikke trinnskatt eller trygdeavgift, som beregnes av bruttolønnen.</p>

  <h2>Minstefradrag og personfradrag</h2>
  <p>Etter minstefradraget trekkes personfradraget på 114 540 kroner i skatteklasse 1. Det er to forskjellige fradrag, og begge må være med for å få riktig skatt.</p>
  <p>Minstefradraget avhenger av hvor mye du tjener, mens personfradraget er likt for alle i samme skatteklasse. Tilsammen bestemmer de grunnlaget for de 22 prosentene.</p>
  <p>Ved 500 000 kroner i lønn er minstefradraget 95 700 kroner og personfradraget 114 540 kroner. Grunnlaget blir da 289 760 kroner, og skatten 63 747 kroner.</p>

  <h2>Slik slår taket inn</h2>
  <p>Under 208 000 kroner vokser fradraget med lønnen. Over det nivået er fradraget fast, og en høyere lønn gir derfor ingen høyere fradrag.</p>
  <p>Det er grunnen til at lave lønninger beskattes mildere enn en flat sats skulle tilsi, og til at forskjellen mellom brutto og netto øker med lønnen.</p>
  <div class="tablewrap"><table data-stack>
    <caption>Kilde: Skatteetaten, satser for 2026; egen beregning.</caption>
    <thead><tr><th>Årslønn</th><th>Minstefradrag</th><th>Netto per måned</th></tr></thead>
    <tbody>
      <tr><td data-label="Årslønn">360 000 kr</td><td data-label="Minstefradrag">95 700 kr</td><td data-label="Netto per måned">25 336 kr</td></tr>
      <tr><td data-label="Årslønn">480 000 kr</td><td data-label="Minstefradrag">95 700 kr</td><td data-label="Netto per måned">31 976 kr</td></tr>
      <tr><td data-label="Årslønn">600 000 kr</td><td data-label="Minstefradrag">95 700 kr</td><td data-label="Netto per måned">38 616 kr</td></tr>
      <tr><td data-label="Årslønn">720 000 kr</td><td data-label="Minstefradrag">95 700 kr</td><td data-label="Netto per måned">45 256 kr</td></tr>
    </tbody>
  </table></div>

  <h2>Hva du ikke får med</h2>
  <p>Minstefradraget er standarden. Har du høye faktiske kostnader til reise mellom hjem og jobb, kan du i stedet føre reisefradrag i skattemeldingen, og det kan gi mer.</p>
  <p>Renter på lån, BSU, foreldrefradrag og fagforeningskontingent kommer i tillegg, men de føres selv og virker først i skattemeldingen, ikke i trekket hver måned.</p>

  <h2>Spørsmål og svar</h2>
  <p><strong>Hvor stort er minstefradraget i 2026?</strong> 46 prosent av lønnsinntekten, maksimalt 95 700 kroner.</p>
  <p><strong>Når når jeg taket?</strong> Ved en årslønn på omtrent 208 000 kroner.</p>
  <p><strong>Får alle minstefradrag?</strong> Alle med lønnsinntekt får det automatisk når de leverer skattemelding.</p>
  <p><strong>Kan jeg få både minstefradrag og reisefradrag?</strong> Du får minstefradraget automatisk, og reisefradrag kommer i tillegg hvis du har krav på det.</p>
  <p><strong>Hvorfor stemmer ikke tallet med lønnsslippen?</strong> Fordi trekket hver måned er et forskudd, og den endelige skatten fastsettes i skattemeldingen.</p>

  <h2>Dette kan du gjøre</h2>
  <p>Sjekk skattemeldingen og se at minstefradraget er beregnet av hele lønnsinntekten din. Har du hatt høye reisekostnader, før reisefradrag i stedet.</p>
  <p>Bruk kalkulatoren for lønn etter skatt for å se hva fradraget er verdt i din kommune.</p>

  <section id="sources" class="page">
  <div class="wrap">
    <h2>Kilder</h2>
    <ul>
      <li>Skatteetaten, skatte- og avgiftssatser: minstefradrag 46 prosent med tak på 95 700 kroner og personfradrag 114 540 kroner for 2026 — <a href="{z2}" rel="nofollow noopener" target="_blank">skatteetaten.no</a>.</li>
      <li>Skatteetaten, trygdeavgift: 7,6 prosent av lønnsinntekt og nedre grense 99 650 kroner — <a href="{trygd}" rel="nofollow noopener" target="_blank">skatteetaten.no</a>.</li>
      <li>Skatteetaten, trinnskatt: satser og grenser for 2026 — <a href="{trinn}" rel="nofollow noopener" target="_blank">skatteetaten.no</a>.</li>
    </ul>
    <p class="reviewed">Kontrollert 12. desember 2026. Generell informasjon, ikke skatterådgivning.</p>
  </div>
  </section>
"""
PAGES = [
    ("no/trinnskatt-2026", "Trinnskatt 2026: satsene og grensene",
     "Trinnskatten i 2026: fem trinn fra 226 100 til 1 467 200 kroner, 1,7 til 17,8 prosent, regnet av bruttolønnen. Med regneeksempel for 50 000 i måneden.",
     TRINNSKATT),
    ("no/minstefradrag-2026", "Minstefradrag 2026: 46 prosent, maks 95 700 kroner",
     "Minstefradraget er 46 prosent av lønnen og høyst 95 700 kroner i 2026. Slik virker taket, slik henger det sammen med personfradraget på 114 540 kroner.",
     MINSTE),
]


def head(title, desc, url):
    return """<!doctype html>
<html lang="no">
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
<script type="application/ld+json">{{"@context": "https://schema.org", "@type": "Article", "headline": "{title}", "url": "{url}", "inLanguage": "no", "author": {{"@type": "Person", "name": "Mohamed Ahmed"}}, "dateModified": "2026-12-12", "isPartOf": {{"@type": "WebSite", "name": "Paycheck Brief", "url": "https://paycheckbrief.github.io/"}}}}</script>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-9898064025317595" crossorigin="anonymous"></script>
<script data-goatcounter="https://paychecknerd.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
<script>(function(){{try{{var t=localStorage.getItem("pb-theme");if(t!=="dark"&&t!=="light"){{t="dark";}}document.documentElement.setAttribute("data-theme",t);}}catch(e){{document.documentElement.setAttribute("data-theme","light");}}}})();</script>
</head><body>
""".format(title=title, desc=desc, url=url)


def main():
    tpl = io.open(os.path.join(ROOT, "no/index.html"), encoding="utf-8").read()
    header = tpl[tpl.index('<a class="skip"'):tpl.index('<main id="main">')]
    footer = tpl[tpl.index('<footer class="footer">'):]
    links = dict(base=BASE, z2=Z2, trygd=TRYGD, trinn=TRINN)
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
