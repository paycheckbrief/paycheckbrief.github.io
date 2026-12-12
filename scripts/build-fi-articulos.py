#!/usr/bin/env python3
"""Finnish explainers for the Finland section.

Run from the repository root:  python3 scripts/build-fi-articulos.py

Every figure is the 2026 figure: the state tax scale from laki 1140/2025, the
municipal average 7,57 % from Kuntaliitto, and the employee contributions from
Veronmaksajat and Elo (TyEL 7,30 %, työttömyysvakuutus 0,89 %, sairaanhoitomaksu
1,10 %, päivärahamaksu 0,88 % over 17 255 €). Työtulovähennys and
tulonhankkimisvähennys are the 2026 amounts confirmed by Verohallinto.
"""
import io
import os
from decimal import Decimal as D, ROUND_HALF_UP

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://paycheckbrief.github.io"

FINLEX = "https://www.finlex.fi/fi/lainsaadanto/2025/1140"
VM2026 = "https://www.vero.fi/tietoa-verohallinnosta/tilastot/verotulojen-kehitys/muutokset-veroperusteisiin-verovuosittain/2026/"
YLE = "https://www.vero.fi/tietoa-verohallinnosta/tilastot/verotulojen-kehitys/muutokset-veroperusteisiin-verovuosittain/2025/"
KUNTA = "https://www.kuntaliitto.fi/sites/default/files/media/file/Kuntien%20veroprosentit%202026%20_0.pdf"
VERO = "https://www.vero.fi/syventavat-vero-ohjeet/paatokset/47465/kuntien-ja-seurakuntien-tuloveroprosentit-vuonna-2026"
SAIRAUS = "https://www.veronmaksajat.fi/neuvot/henkiloverotus/tyo-elake-ja-etuudet/ansiotulojen-verot-ja-maksut/2026/sairausvakuutusmaksut-2026/"
VAHENNY = "https://www.veronmaksajat.fi/neuvot/henkiloverotus/tyo-elake-ja-etuudet/verovahennykset/2026/ansiotulosta-tehtavat-vahennykset-2026/"
ELO = "https://www.elo.fi/-/media/files/vakuuttaminen-esitteet/sosiaalivakuutusmaksut_2026.pdf"

KUNNALLISVERO = D("0.0757")
BRACKETS = [
    (D("22000"), D("0"), D("0.1264")),
    (D("32600"), D("2780.80"), D("0.1900")),
    (D("40100"), D("4794.80"), D("0.3025")),
    (D("52100"), D("7063.55"), D("0.3325")),
    (None, D("11053.55"), D("0.3750")),
]


def valtion_vero(tulo):
    prev = D("0")
    for limit, at, rate in BRACKETS:
        if limit is None or tulo <= limit:
            return at + (tulo - prev) * rate
        prev = limit
    return D("0")


def eur(x):
    q = D(x).quantize(D("0.01"), rounding=ROUND_HALF_UP)
    sign = "-" if q < 0 else ""
    whole, cents = ("%s" % abs(q)).split(".")
    groups = []
    while len(whole) > 3:
        groups.insert(0, whole[-3:])
        whole = whole[:-3]
    groups.insert(0, whole)
    return sign + " ".join(groups) + "," + cents


def pct(x):
    return ("%.2f" % D(x)).replace(".", ",")


def pay(monthly, kunn=KUNNALLISVERO, kids=0):
    g = D(monthly) * 12
    tyel = g * D("0.073")
    tv = g * D("0.0089")
    base = g - tyel - tv
    sairaus = base * D("0.011")
    paiv = g * D("0.0088") if g >= D("17255") else D("0")
    tulo = base - D("750")
    valtio = valtion_vero(tulo)
    kunnallis = tulo * kunn
    yle = min(D("160"), max(D("0"), (tulo - D("15150")) * D("0.025")))
    ttv = min(D("3430") + D(105) * kids, g * D("0.18"))
    ttv -= D("0.02") * max(D("0"), min(tulo - D("35000"), D("15550")))
    verot = valtio + kunnallis + yle - ttv
    netto = g - tyel - tv - sairaus - paiv - verot
    return dict(g=g, tyel=tyel, tv=tv, sairaus=sairaus, paiv=paiv, tulo=tulo,
                valtio=valtio, kunnallis=kunnallis, yle=yle, ttv=ttv,
                verot=verot, netto=netto, kk=netto / 12,
                eff=(g - netto) / g * 100)


def head(title, desc, url):
    return """<!doctype html>
<html lang="fi">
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
<script type="application/ld+json">{{"@context": "https://schema.org", "@type": "Article", "headline": "{title}", "url": "{url}", "inLanguage": "fi", "author": {{"@type": "Person", "name": "Mohamed Ahmed"}}, "dateModified": "2026-12-12", "isPartOf": {{"@type": "WebSite", "name": "Paycheck Brief", "url": "https://paycheckbrief.github.io/"}}}}</script>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-9898064025317595" crossorigin="anonymous"></script>
<script data-goatcounter="https://paychecknerd.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
<script>(function(){{try{{var t=localStorage.getItem("pb-theme");if(t!=="dark"&&t!=="light"){{t="dark";}}document.documentElement.setAttribute("data-theme",t);}}catch(e){{document.documentElement.setAttribute("data-theme","light");}}}})();</script>
</head><body>
""".format(title=title, desc=desc, url=url)

VALTIO = """
  <nav class="crumbs" aria-label="Murupolku"><a href="{base}/">Etusivu</a> <span>/</span> <a href="{base}/countries/">Maat</a> <span>/</span> <a href="{base}/fi/">Suomi</a> <span>/</span> <span aria-current="page">Valtion tulovero 2026</span></nav>
  <h1>Valtion tulovero 2026: viisi porrasta</h1>
  <div class="byline">Tekijä: <a href="{base}/author/mohamed-ahmed/">Mohamed Ahmed</a> &middot; Päivitetty <time datetime="2026-12-12">12. joulukuuta 2026</time> &middot; Tarkistettu lakia 1140/2025 vasten</div>
  <p class="lede">Valtion tulovero alkaa 12,64 prosentista ja nousee 37,50 prosenttiin. Portaat menevät 22 000, 32 600, 40 100 ja 52 100 eurossa.</p>

  <h2>Mitä valtion tulovero on</h2>
  <p>Palkasta maksetaan Suomessa kolmea eri veroa. Kunnallisvero menee kunnalle, valtion tulovero valtiolle ja sairausvakuutusmaksut Kelaan. Valtion tulovero on näistä ainoa, joka on progressiivinen.</p>
  <p>Progressiivinen tarkoittaa, että veroaste nousee tulon mukana portaissa. Jokainen porras koskee vain sitä osaa tulosta, joka ylittää portaan rajan. Ylin prosentti ei siis koskaan laske koko palkasta.</p>
  <p>Vuoden 2026 asteikko on säädetty laissa 1140/2025. Samat luvut ovat Verohallinnon vuoden 2026 veroperusteiden muutoslistassa.</p>

  <h2>Portaat vuonna 2026</h2>
  <p>Portaat lasketaan verotettavasta ansiotulosta, ei bruttopalkasta. Verotettava ansiotulo on bruttopalkka, josta on vähennetty työntekijän TyEL- ja työttömyysvakuutusmaksu sekä tulonhankkimisvähennys.</p>
  <div class="tablewrap"><table data-stack>
    <caption>Lähde: laki vuoden 2026 tuloveroasteikosta 1140/2025.</caption>
    <thead><tr><th>Verotettava tulo</th><th>Vero alarajan kohdalla</th><th>Ylittävästä osasta</th></tr></thead>
    <tbody>
      <tr><td data-label="Verotettava tulo">0–22 000 €</td><td data-label="Vero alarajan kohdalla">0 €</td><td data-label="Ylittävästä osasta">12,64 %</td></tr>
      <tr><td data-label="Verotettava tulo">22 000–32 600 €</td><td data-label="Vero alarajan kohdalla">2 780,80 €</td><td data-label="Ylittävästä osasta">19,00 %</td></tr>
      <tr><td data-label="Verotettava tulo">32 600–40 100 €</td><td data-label="Vero alarajan kohdalla">4 794,80 €</td><td data-label="Ylittävästä osasta">30,25 %</td></tr>
      <tr><td data-label="Verotettava tulo">40 100–52 100 €</td><td data-label="Vero alarajan kohdalla">7 063,55 €</td><td data-label="Ylittävästä osasta">33,25 %</td></tr>
      <tr><td data-label="Verotettava tulo">yli 52 100 €</td><td data-label="Vero alarajan kohdalla">11 053,55 €</td><td data-label="Ylittävästä osasta">37,50 %</td></tr>
    </tbody>
  </table></div>

  <h2>Esimerkki: 3 500 euroa kuukaudessa</h2>
  <p>Vuosipalkka on {ex_g} euroa. TyEL-maksu on {ex_tyel} euroa ja työttömyysvakuutusmaksu {ex_tv} euroa, joten verotettava ansiotulo on {ex_base} euroa ennen tulonhankkimisvähennystä.</p>
  <p>Tulonhankkimisvähennyksen 750 euroa jälkeen verotettava ansiotulo on {ex_tulo} euroa. Tulo osuu kolmanteen portaaseen, joten valtion tulovero on 4 794,80 euroa plus 30,25 prosenttia 32 600 euron ylittävästä osasta, yhteensä {ex_valtio} euroa.</p>
  <p>Kunnallisvero 7,57 prosenttia samasta tulosta on {ex_kunn} euroa ja Yle-vero enimmäismääränsä 160 euroa. Kun veroista vähennetään työtulovähennys {ex_ttv} euroa, veroja jää {ex_verot} euroa. Nettopalkka on {ex_netto} euroa vuodessa eli {ex_kk} euroa kuukaudessa.</p>

  <h2>Marginaalivero ei ole sama kuin portaan prosentti</h2>
  <p>Marginaalivero tarkoittaa veroa seuraavasta ansaitusta eurosta. Siihen lasketaan valtion veron lisäksi kunnallisvero 7,57 prosenttia ja päivärahamaksu 0,88 prosenttia, joten kolmannessa portaassa marginaali on noin 38,7 prosenttia.</p>
  <p>Siksi palkankorotus tuottaa eri verran käteen eri tulotasoilla. Laskuri, joka kertoo bruttopalkan yhdellä prosentilla, antaa aina liian ruusuisen kuvan.</p>
  <p>Ylimmässä portaassa marginaali nousee noin 46 prosenttiin. Se koskee kuitenkin vain 52 100 euron ylittävää osaa, ei koko palkkaa.</p>

  <h2>Mitä laskuri ei ota huomioon</h2>
  <p>Laskuri käyttää kunnallisveron kansallista keskiarvoa 7,57 prosenttia. Oman kuntasi prosentti on 4,7 ja 10,9 prosentin väliltä, ja se muuttaa tulosta sadoilla euroilla vuodessa.</p>
  <p>Kirkollisvero, matkakuluvähennys, korot ja kotitalousvähennys eivät sisälly laskelmaan. Ne näkyvät vasta verotuspäätöksessä, eivät kuukausittaisessa ennakonpidätyksessä.</p>

  <h2>Kysymyksiä ja vastauksia</h2>
  <p><strong>Milloin valtion tuloveroa alkaa mennä?</strong> Heti ensimmäisestä eurosta, mutta alimmalla portaalla 12,64 prosenttia. Toinen porras alkaa 22 000 eurossa.</p>
  <p><strong>Lasketaanko vero bruttopalkasta?</strong> Ei. Vero lasketaan verotettavasta ansiotulosta, josta on vähennetty maksut ja tulonhankkimisvähennys.</p>
  <p><strong>Koskeeko 37,50 prosenttia koko palkkaa?</strong> Ei. Se koskee vain 52 100 euron ylittävää osaa.</p>
  <p><strong>Miksi verokortin prosentti on eri kuin taulukossa?</strong> Koska verokortissa on mukana kunnallisvero, sairausvakuutusmaksu ja mahdolliset muut tulot.</p>
  <p><strong>Muuttuuko asteikko vuonna 2027?</strong> Asteikko säädetään vuosittain. Vuoden 2027 luvut kannattaa tarkistaa erikseen.</p>

  <h2>Mitä voit tehdä</h2>
  <p>Laske verotettava ansiotulosi ja katso, mihin portaaseen se osuu. Jos olet lähellä portaan rajaa, lisävähennys voi pudottaa sinut alempaan portaaseen.</p>
  <p>Kokeile palkka verojen jälkeen -laskuria omalla kunnallisveroprosentillasi, niin näet koko ketjun etkä vain valtion veroa.</p>

  <section id="sources" class="page">
  <div class="wrap">
    <h2>Lähteet</h2>
    <ul>
      <li>Laki vuoden 2026 tuloveroasteikosta 1140/2025: viisi porrasta ja niiden prosentit — <a href="{finlex}" rel="nofollow noopener" target="_blank">finlex.fi</a>.</li>
      <li>Verohallinto: muutokset veroperusteisiin vuonna 2026 — <a href="{vm2026}" rel="nofollow noopener" target="_blank">vero.fi</a>.</li>
      <li>Kuntaliitto: kuntien tuloveroprosentit 2026, painotettu keskiarvo 7,57 prosenttia — <a href="{kunta}" rel="nofollow noopener" target="_blank">kuntaliitto.fi</a>.</li>
      <li>Veronmaksajat: sairausvakuutusmaksut 2026, sairaanhoitomaksu 1,10 prosenttia ja päivärahamaksu 0,88 prosenttia — <a href="{sairaus}" rel="nofollow noopener" target="_blank">veronmaksajat.fi</a>.</li>
      <li>Veronmaksajat: ansiotulosta tehtävät vähennykset 2026, tulonhankkimisvähennys 750 euroa ja työtulovähennys 18 prosenttia — <a href="{vahenny}" rel="nofollow noopener" target="_blank">veronmaksajat.fi</a>.</li>
    </ul>
    <p class="reviewed">Tarkistettu 12. joulukuuta 2026. Yleistä tietoa, ei veroneuvontaa.</p>
  </div>
  </section>
"""

KUNNALLIS = """
  <nav class="crumbs" aria-label="Murupolku"><a href="{base}/">Etusivu</a> <span>/</span> <a href="{base}/countries/">Maat</a> <span>/</span> <a href="{base}/fi/">Suomi</a> <span>/</span> <span aria-current="page">Kunnallisvero 2026</span></nav>
  <h1>Kunnallisvero 2026: keskimäärin 7,57 prosenttia</h1>
  <div class="byline">Tekijä: <a href="{base}/author/mohamed-ahmed/">Mohamed Ahmed</a> &middot; Päivitetty <time datetime="2026-12-12">12. joulukuuta 2026</time> &middot; Tarkistettu Kuntaliiton ja Verohallinnon vuoden 2026 tietoja vasten</div>
  <p class="lede">Kunnallisvero on kiinteä prosentti, jonka jokainen kunta päättää itse. Manner-Suomen painotettu keskiarvo on 7,57 prosenttia vuonna 2026.</p>

  <h2>Mistä prosentti tulee</h2>
  <p>Kunnallisvero on tasavero: sama prosentti kaikesta verotettavasta ansiotulosta, ilman portaita. Prosentin päättää kunnanvaltuusto osana talousarviota, ja Verohallinto vahvistaa luettelon vuosittain.</p>
  <p>Vuonna 2026 Manner-Suomen painotettu keskiarvo on 7,57 prosenttia, kertoo Kuntaliiton tilasto. Luku on painotettu asukasluvulla, joten se kuvaa keskivertokuntalaisen prosenttia eikä kuntien keskiarvoa.</p>
  <p>Korkein prosentti on Pomarkussa 10,9 ja matalin Kauniaisissa 4,7. Ero on yli kuusi prosenttiyksikköä, ja se näkyy suoraan nettopalkassa.</p>

  <h2>Mitä ero tarkoittaa rahassa</h2>
  <p>Kunnallisvero lasketaan verotettavasta ansiotulosta eli palkasta, josta on vähennetty TyEL- ja työttömyysvakuutusmaksu sekä tulonhankkimisvähennys. Kolmen tuhannen euron kuukausipalkalla verotettava ansiotulo on {k_tulo} euroa.</p>
  <div class="tablewrap"><table data-stack>
    <caption>Lähde: Kuntaliiton kuntien veroprosentit 2026; oma laskelma 3 000 euron kuukausipalkasta.</caption>
    <thead><tr><th>Kunnallisvero</th><th>Vero vuodessa</th><th>Netto kuukaudessa</th></tr></thead>
    <tbody>
      <tr><td data-label="Kunnallisvero">4,7 %</td><td data-label="Vero vuodessa">{k_low} €</td><td data-label="Netto kuukaudessa">{k_net_low} €</td></tr>
      <tr><td data-label="Kunnallisvero">7,57 %</td><td data-label="Vero vuodessa">{k_mid} €</td><td data-label="Netto kuukaudessa">{k_net_mid} €</td></tr>
      <tr><td data-label="Kunnallisvero">10,9 %</td><td data-label="Vero vuodessa">{k_high} €</td><td data-label="Netto kuukaudessa">{k_net_high} €</td></tr>
    </tbody>
  </table></div>
  <p>Ero alimman ja ylimmän prosentin välillä on {k_diff} euroa kuukaudessa kolmen tuhannen euron palkalla. Vuodessa se on yli kaksi tuhatta euroa.</p>

  <h2>Kunnallisvero ja muut verot</h2>
  <p>Kunnallisvero ei ole ainoa vero, mutta useimmille se on suurin yksittäinen erä. Valtion tulovero on progressiivinen ja alkaa 12,64 prosentista, ja päälle tulevat sairausvakuutusmaksut.</p>
  <p>Kunnallisveroa ei voi vähentää mistään. Se lasketaan samasta verotettavasta ansiotulosta kuin valtion vero, mutta ilman portaita.</p>

  <h2>Kirkollisvero</h2>
  <p>Evankelis-luterilaisen kirkon ja ortodoksisen kirkkokunnan jäsenet maksavat lisäksi kirkollisveroa, joka vaihtelee seurakunnittain. Se ei kuulu kunnallisveroon, vaikka peritään samalla verotuspäätöksellä.</p>
  <p>Eroaminen kirkosta poistaa kirkollisveron, mutta ei vaikuta kunnallisveroon eikä muihin tässä artikkelissa mainittuihin eriin.</p>

  <h2>Kysymyksiä ja vastauksia</h2>
  <p><strong>Paljonko kunnallisvero on vuonna 2026?</strong> Keskimäärin 7,57 prosenttia Manner-Suomessa, mutta jokainen kunta päättää oman prosenttinsa.</p>
  <p><strong>Kuka prosentin päättää?</strong> Kunnanvaltuusto osana talousarviota. Verohallinto vahvistaa luettelon.</p>
  <p><strong>Onko kunnallisvero progressiivinen?</strong> Ei. Se on sama prosentti kaikesta verotettavasta ansiotulosta.</p>
  <p><strong>Vaikuttaako muutto kuntaan veroon?</strong> Kyllä. Veroprosentti määräytyy sen kunnan mukaan, jossa olet verovuoden lopussa kirjoilla.</p>
  <p><strong>Voinko valita kunnan veroprosentin?</strong> Et. Prosentti määräytyy kotikunnan mukaan, ei työpaikan.</p>

  <h2>Mitä voit tehdä</h2>
  <p>Etsi oman kuntasi prosentti Verohallinnon luettelosta ja syötä se palkka verojen jälkeen -laskuriin. Silloin tulos vastaa paremmin palkkalaskelmaa kuin keskiluvulla laskettu.</p>
  <p>Jos harkitset muuttoa, laske nettopalkka molempien kuntien prosentilla ennen päätöstä. Ero näkyy parhaiten vuositasolla.</p>

  <section id="sources" class="page">
  <div class="wrap">
    <h2>Lähteet</h2>
    <ul>
      <li>Kuntaliitto: kuntien veroprosentit 2026, painotettu keskiarvo 7,57 prosenttia, korkein Pomarkussa 10,9 ja matalin Kauniaisissa 4,7 — <a href="{kunta}" rel="nofollow noopener" target="_blank">kuntaliitto.fi</a>.</li>
      <li>Verohallinto: kuntien ja seurakuntien tuloveroprosentit vuonna 2026 — <a href="{vero}" rel="nofollow noopener" target="_blank">vero.fi</a>.</li>
      <li>Veronmaksajat: sairausvakuutusmaksut 2026 — <a href="{sairaus}" rel="nofollow noopener" target="_blank">veronmaksajat.fi</a>.</li>
      <li>Laki vuoden 2026 tuloveroasteikosta 1140/2025 — <a href="{finlex}" rel="nofollow noopener" target="_blank">finlex.fi</a>.</li>
    </ul>
    <p class="reviewed">Tarkistettu 12. joulukuuta 2026. Yleistä tietoa, ei veroneuvontaa.</p>
  </div>
  </section>
"""

TYOTULO = """
  <nav class="crumbs" aria-label="Murupolku"><a href="{base}/">Etusivu</a> <span>/</span> <a href="{base}/countries/">Maat</a> <span>/</span> <a href="{base}/fi/">Suomi</a> <span>/</span> <span aria-current="page">Työtulovähennys 2026</span></nav>
  <h1>Työtulovähennys 2026: 18 prosenttia, enintään 3 430 euroa</h1>
  <div class="byline">Tekijä: <a href="{base}/author/mohamed-ahmed/">Mohamed Ahmed</a> &middot; Päivitetty <time datetime="2026-12-12">12. joulukuuta 2026</time> &middot; Tarkistettu Verohallinnon vuoden 2026 tietoja vasten</div>
  <p class="lede">Työtulovähennys on 18 prosenttia palkasta, enintään 3 430 euroa vuonna 2026. Se vähennetään veroista, ei tulosta.</p>

  <h2>Mitä vähennys tekee</h2>
  <p>Työtulovähennys on ainoa näistä vähennyksistä, joka ei muuta verotettavaa ansiotuloa lainkaan. Se lasketaan palkasta ja vähennetään valmiista veroista, ensisijaisesti valtion tuloverosta ja sen jälkeen kunnallisverosta ja sairaanhoitomaksusta näiden suhteessa.</p>
  <p>Käytännössä vähennys on jo mukana verokortissa, joten se ei näy palkanpidätyksessä omana rivinään. Se näkyy verotuspäätöksessä ja siinä, että veroja menee vähemmän kuin pelkkä prosenttilasku antaisi ymmärtää.</p>
  <p>Vuonna 2026 enimmäismäärä nousi 205 eurolla 3 430 euroon ja lapsikorotus 55 eurolla 105 euroon lasta kohden, kertoo Verohallinto.</p>

  <h2>Miten määrä lasketaan</h2>
  <p>Vähennys on 18 prosenttia palkkatulosta, kuitenkin enintään 3 430 euroa. Enimmäismäärä saavutetaan noin 19 000 euron vuosipalkalla, joten useimmilla kokoaikatyötä tekevillä vähennys on täysi.</p>
  <p>Puhtaan ansiotulon ylittäessä 35 000 euroa vähennystä pienennetään 2 prosentilla ylittävältä osalta. Pieneneminen päättyy 50 550 eurossa, jolloin vähennys on 3 119 euroa eikä pienene enää sen yläpuolella.</p>
  <div class="tablewrap"><table data-stack>
    <caption>Lähde: Veronmaksajat, ansiotulosta tehtävät vähennykset 2026; oma laskelma.</caption>
    <thead><tr><th>Vuosipalkka</th><th>Puhdas ansiotulo</th><th>Työtulovähennys</th></tr></thead>
    <tbody>
      <tr><td data-label="Vuosipalkka">24 000 €</td><td data-label="Puhdas ansiotulo">{t_a_tulo} €</td><td data-label="Työtulovähennys">{t_a} €</td></tr>
      <tr><td data-label="Vuosipalkka">36 000 €</td><td data-label="Puhdas ansiotulo">{t_b_tulo} €</td><td data-label="Työtulovähennys">{t_b} €</td></tr>
      <tr><td data-label="Vuosipalkka">45 000 €</td><td data-label="Puhdas ansiotulo">{t_c_tulo} €</td><td data-label="Työtulovähennys">{t_c} €</td></tr>
      <tr><td data-label="Vuosipalkka">60 000 €</td><td data-label="Puhdas ansiotulo">{t_d_tulo} €</td><td data-label="Työtulovähennys">{t_d} €</td></tr>
    </tbody>
  </table></div>

  <h2>Lapsikorotus</h2>
  <p>Enimmäismäärää korotetaan 105 eurolla jokaisesta alaikäisestä lapsesta, jonka huoltaja olet verovuoden lopussa. Yksinhuoltajalle korotus myönnetään kaksinkertaisena niistä lapsista, joiden ainoa huoltaja hän on.</p>
  <p>Korotus nostaa enimmäismäärää, ei prosenttia. Kahden lapsen huoltajalla katto on siis 3 640 euroa, ja se saavutetaan hieman korkeammalla palkalla kuin lapsettomalla.</p>

  <h2>Mitä vähennys on arvoltaan</h2>
  <p>Täysi 3 430 euron vähennys pienentää veroja 3 430 eurolla vuodessa eli noin 286 eurolla kuukaudessa. Se on enemmän kuin mikään yksittäinen prosenttiyksikkö veroasteessa.</p>
  <p>Koska vähennys tehdään veroista eikä tulosta, se ei vaikuta kunnallisveron eikä valtion veron perusteeseen. Se ei myöskään vaikuta Yle-veroon, joka lasketaan puhtaasta ansiotulosta ennen tätä vähennystä.</p>

  <h2>Kysymyksiä ja vastauksia</h2>
  <p><strong>Paljonko työtulovähennys on 2026?</strong> 18 prosenttia palkasta, enintään 3 430 euroa.</p>
  <p><strong>Pienentääkö se verotettavaa tuloani?</strong> Ei. Se vähennetään veroista, ei tulosta.</p>
  <p><strong>Milloin vähennys alkaa pienetä?</strong> Kun puhdas ansiotulo ylittää 35 000 euroa, 2 prosentilla ylittävältä osalta.</p>
  <p><strong>Pysähtyykö pieneneminen?</strong> Kyllä, 50 550 eurossa. Sen yläpuolella vähennys on 3 119 euroa.</p>
  <p><strong>Pitääkö vähennystä hakea itse?</strong> Ei. Verohallinto laskee sen automaattisesti.</p>

  <h2>Mitä voit tehdä</h2>
  <p>Jos palkkasi on lähellä 35 000 euron rajaa, lisätyö voi pienentää vähennystä. Laske molemmat vaihtoehdot ennen kuin päätät ylitöistä.</p>
  <p>Kokeile palkka verojen jälkeen -laskuria ja vertaa tulosta palkkalaskelmaan. Ero kertoo, kuinka paljon muita vähennyksiä verokortissasi on.</p>

  <section id="sources" class="page">
  <div class="wrap">
    <h2>Lähteet</h2>
    <ul>
      <li>Veronmaksajat: ansiotulosta tehtävät vähennykset 2026, työtulovähennys 18 prosenttia, enintään 3 430 euroa, pieneneminen 35 000 eurosta 50 550 euroon ja lapsikorotus 105 euroa — <a href="{vahenny}" rel="nofollow noopener" target="_blank">veronmaksajat.fi</a>.</li>
      <li>Verohallinto: muutokset veroperusteisiin vuonna 2026, työtulovähennyksen enimmäismäärä 3 430 euroa — <a href="{vm2026}" rel="nofollow noopener" target="_blank">vero.fi</a>.</li>
      <li>Verohallinto: vähennykset, jotka lasketaan automaattisesti — <a href="{veroauto}" rel="nofollow noopener" target="_blank">vero.fi</a>.</li>
      <li>Laki vuoden 2026 tuloveroasteikosta 1140/2025 — <a href="{finlex}" rel="nofollow noopener" target="_blank">finlex.fi</a>.</li>
    </ul>
    <p class="reviewed">Tarkistettu 12. joulukuuta 2026. Yleistä tietoa, ei veroneuvontaa.</p>
  </div>
  </section>
"""

PALKKA = """
  <nav class="crumbs" aria-label="Murupolku"><a href="{base}/">Etusivu</a> <span>/</span> <a href="{base}/countries/">Maat</a> <span>/</span> <a href="{base}/fi/">Suomi</a> <span>/</span> <span aria-current="page">3 500 euron palkka</span></nav>
  <h1>3 500 euron palkka: 2 646 euroa käteen</h1>
  <div class="byline">Tekijä: <a href="{base}/author/mohamed-ahmed/">Mohamed Ahmed</a> &middot; Päivitetty <time datetime="2026-12-12">12. joulukuuta 2026</time> &middot; Tarkistettu Finlexiä, Kuntaliittoa ja Veronmaksajia vasten</div>
  <p class="lede">Kolmen tuhannen viidensadan euron kuukausipalkasta jää käteen {ex_kk} euroa vuonna 2026. Ero bruttoon on {ex_diff} euroa kuukaudessa.</p>

  <h2>Näin laskelma etenee</h2>
  <p>Vuosipalkka on {ex_g} euroa. Ensin vähennetään työntekijän TyEL-maksu 7,30 prosenttia ja työttömyysvakuutusmaksu 0,89 prosenttia, jotka molemmat pienentävät verotettavaa ansiotuloa.</p>
  <p>Sitten lasketaan sairaanhoitomaksu 1,10 prosenttia verotettavasta ansiotulosta ja päivärahamaksu 0,88 prosenttia palkasta. Kumpaakaan ei vähennetä verotettavasta tulosta, joten ne tulevat maksettavaksi sellaisenaan.</p>
  <div class="tablewrap"><table data-stack>
    <caption>Lähde: Finlex 1140/2025, Kuntaliitto, Veronmaksajat; oma laskelma 42 000 euron vuosipalkasta.</caption>
    <thead><tr><th>Erä</th><th>Euroa vuodessa</th></tr></thead>
    <tbody>
      <tr><td data-label="Erä">Bruttopalkka</td><td data-label="Euroa vuodessa">{ex_g}</td></tr>
      <tr><td data-label="Erä">TyEL 7,30 %</td><td data-label="Euroa vuodessa">{ex_tyel}</td></tr>
      <tr><td data-label="Erä">Työttömyysvakuutus 0,89 %</td><td data-label="Euroa vuodessa">{ex_tv}</td></tr>
      <tr><td data-label="Erä">Verotettava ansiotulo ennen vähennystä</td><td data-label="Euroa vuodessa">{ex_base}</td></tr>
      <tr><td data-label="Erä">Tulonhankkimisvähennys</td><td data-label="Euroa vuodessa">750,00</td></tr>
      <tr><td data-label="Erä">Verotettava ansiotulo</td><td data-label="Euroa vuodessa">{ex_tulo}</td></tr>
      <tr><td data-label="Erä">Valtion tulovero</td><td data-label="Euroa vuodessa">{ex_valtio}</td></tr>
      <tr><td data-label="Erä">Kunnallisvero 7,57 %</td><td data-label="Euroa vuodessa">{ex_kunn}</td></tr>
      <tr><td data-label="Erä">Yle-vero</td><td data-label="Euroa vuodessa">{ex_yle}</td></tr>
      <tr><td data-label="Erä">Työtulovähennys</td><td data-label="Euroa vuodessa">-{ex_ttv}</td></tr>
      <tr><td data-label="Erä">Verot yhteensä</td><td data-label="Euroa vuodessa">{ex_verot}</td></tr>
      <tr><td data-label="Erä">Sairaanhoitomaksu</td><td data-label="Euroa vuodessa">{ex_sairaus}</td></tr>
      <tr><td data-label="Erä">Päivärahamaksu</td><td data-label="Euroa vuodessa">{ex_paiv}</td></tr>
      <tr><td data-label="Erä">Nettopalkka</td><td data-label="Euroa vuodessa">{ex_netto}</td></tr>
    </tbody>
  </table></div>
  <p>Nettopalkka on {ex_netto} euroa vuodessa eli {ex_kk} euroa kuukaudessa. Efektiivinen veroaste on {ex_eff} prosenttia, kun mukaan lasketaan sekä maksut että verot.</p>

  <h2>Miksi efektiivinen aste on alle 30 prosenttia</h2>
  <p>Vaikka marginaalivero tässä tuloluokassa on noin 38,7 prosenttia, koko palkasta maksetaan {ex_eff} prosenttia. Ero syntyy kahdesta asiasta: ensimmäiset 22 000 euroa verotetaan vain 12,64 prosentilla, ja työtulovähennys pienentää veroja {ex_ttv} eurolla.</p>
  <p>Siksi efektiivinen veroaste ja marginaalivero kannattaa pitää erillään. Ensin mainittu kertoo, paljonko koko palkasta menee. Jälkimmäinen kertoo, paljonko seuraavasta eurosta menee.</p>

  <h2>Sama palkka eri tulotasoilla</h2>
  <p>Vertailu auttaa näkemään, miten veroaste nousee portaiden mukana. Kaikki luvut on laskettu samalla mallilla: TyEL, työttömyysvakuutus, sairaanhoitomaksu, päivärahamaksu, valtion vero, kunnallisvero 7,57 prosenttia, Yle-vero ja työtulovähennys.</p>
  <div class="tablewrap"><table data-stack>
    <caption>Lähde: vuoden 2026 säännökset; oma laskelma.</caption>
    <thead><tr><th>Brutto kuukaudessa</th><th>Netto kuukaudessa</th><th>Efektiivinen veroaste</th></tr></thead>
    <tbody>
{rows}
    </tbody>
  </table></div>

  <h2>Mitä laskelma ei sisällä</h2>
  <p>Kunnallisvero on kansallinen keskiarvo 7,57 prosenttia. Jos kuntasi prosentti on korkeampi, netto on pienempi; jos matalampi, netto on suurempi. Ero on kymmeniä euroja kuukaudessa.</p>
  <p>Laskelmassa ei ole kirkollisveroa, lapsikorotusta, matkakuluvähennystä, korkovähennystä eikä muita itse tehtäviä vähennyksiä. Ne muuttavat lopullista veroa, mutta näkyvät vasta verotuspäätöksessä.</p>
  <p>Palkkalaskelman luku voi poiketa tästä muutamalla eurolla, koska ennakonpidätys tehdään verokortin prosentilla ja pyöristetään kokonaisiin euroihin.</p>

  <h2>Kysymyksiä ja vastauksia</h2>
  <p><strong>Paljonko 3 500 euron palkasta jää käteen?</strong> {ex_kk} euroa kuukaudessa vuonna 2026 keskimääräisellä kunnallisverolla.</p>
  <p><strong>Paljonko veroja menee?</strong> Maksut ja verot yhteensä {ex_total} euroa vuodessa eli {ex_eff} prosenttia palkasta.</p>
  <p><strong>Miksi netto on eri kuin palkkalaskelmassa?</strong> Koska palkkalaskelma käyttää oman kuntasi prosenttia ja verokortin ennakonpidätystä, ei kansallista keskiarvoa.</p>
  <p><strong>Vaikuttaako lapsi nettoon?</strong> Kyllä, 105 euron lapsikorotus jokaisesta alaikäisestä lapsesta nostaa työtulovähennystä ja siten nettoa.</p>
  <p><strong>Onko tämä veroneuvontaa?</strong> Ei. Luvut ovat yleinen laskelma vuoden 2026 säännöillä.</p>

  <h2>Mitä voit tehdä</h2>
  <p>Syötä oman kuntasi kunnallisveroprosentti palkka verojen jälkeen -laskuriin, niin saat tarkemman nettopalkan kuin keskiarvolla laskettu.</p>
  <p>Jos neuvottelet palkasta, laske tarjous nettona. Bruttoluku kertoo vain osan siitä, mitä tilille jää.</p>

  <section id="sources" class="page">
  <div class="wrap">
    <h2>Lähteet</h2>
    <ul>
      <li>Laki vuoden 2026 tuloveroasteikosta 1140/2025: viisi porrasta ja niiden prosentit — <a href="{finlex}" rel="nofollow noopener" target="_blank">finlex.fi</a>.</li>
      <li>Kuntaliitto: kuntien veroprosentit 2026, painotettu keskiarvo 7,57 prosenttia — <a href="{kunta}" rel="nofollow noopener" target="_blank">kuntaliitto.fi</a>.</li>
      <li>Veronmaksajat: sairausvakuutusmaksut 2026, sairaanhoitomaksu 1,10 prosenttia, päivärahamaksu 0,88 prosenttia yli 17 255 euron palkkatulosta — <a href="{sairaus}" rel="nofollow noopener" target="_blank">veronmaksajat.fi</a>.</li>
      <li>Veronmaksajat: ansiotulosta tehtävät vähennykset 2026, tulonhankkimisvähennys 750 euroa ja työtulovähennys 18 prosenttia — <a href="{vahenny}" rel="nofollow noopener" target="_blank">veronmaksajat.fi</a>.</li>
      <li>Elo: sosiaalivakuutusmaksut 2026, TyEL 7,30 prosenttia ja työnantajan eläkemaksu 24,85 prosenttia — <a href="{elo}" rel="nofollow noopener" target="_blank">elo.fi</a>.</li>
      <li>Verohallinto: Yle-vero 2,5 prosenttia 15 150 euron ylittävästä osasta, enintään 160 euroa — <a href="{yle}" rel="nofollow noopener" target="_blank">vero.fi</a>.</li>
    </ul>
    <p class="reviewed">Tarkistettu 12. joulukuuta 2026. Yleistä tietoa, ei veroneuvontaa.</p>
  </div>
  </section>
"""

VERO_AUTO = "https://www.vero.fi/henkiloasiakkaat/vahennykset/mita-voi-vahentaa/verohallinto-laskee-nama-vahennykset-automaattisesti/"


def main():
    ex = pay(3500)
    k_mid = pay(3000)
    k_low = pay(3000, kunn=D("0.047"))
    k_high = pay(3000, kunn=D("0.109"))
    rows = []
    for m in (2500, 3000, 3500, 4000, 4500, 5000):
        p = pay(m)
        rows.append('      <tr><td data-label="Brutto kuukaudessa">%s &euro;</td>'
                    '<td data-label="Netto kuukaudessa">%s &euro;</td>'
                    '<td data-label="Efektiivinen veroaste">%s %%</td></tr>'
                    % (eur(m), eur(p["kk"]), pct(p["eff"])))
    t_a, t_b, t_c, t_d = (pay(D(w) / 12) for w in (24000, 36000, 45000, 60000))
    nums = dict(
        ex_g=eur(ex["g"]), ex_tyel=eur(ex["tyel"]), ex_tv=eur(ex["tv"]),
        ex_base=eur(ex["g"] - ex["tyel"] - ex["tv"]), ex_tulo=eur(ex["tulo"]),
        ex_valtio=eur(ex["valtio"]), ex_kunn=eur(ex["kunnallis"]),
        ex_yle=eur(ex["yle"]), ex_ttv=eur(ex["ttv"]), ex_verot=eur(ex["verot"]),
        ex_sairaus=eur(ex["sairaus"]), ex_paiv=eur(ex["paiv"]),
        ex_netto=eur(ex["netto"]), ex_kk=eur(ex["kk"]),
        ex_eff=pct(ex["eff"]), ex_diff=eur(D("3500") - ex["kk"]),
        ex_total=eur(ex["g"] - ex["netto"]), rows="\n".join(rows),
        k_tulo=eur(k_mid["tulo"]), k_low=eur(k_low["kunnallis"]),
        k_mid=eur(k_mid["kunnallis"]), k_high=eur(k_high["kunnallis"]),
        k_net_low=eur(k_low["kk"]), k_net_mid=eur(k_mid["kk"]),
        k_net_high=eur(k_high["kk"]), k_diff=eur(k_low["kk"] - k_high["kk"]),
        t_a=eur(t_a["ttv"]), t_a_tulo=eur(t_a["tulo"]),
        t_b=eur(t_b["ttv"]), t_b_tulo=eur(t_b["tulo"]),
        t_c=eur(t_c["ttv"]), t_c_tulo=eur(t_c["tulo"]),
        t_d=eur(t_d["ttv"]), t_d_tulo=eur(t_d["tulo"]),
    )
    links = dict(base=BASE, finlex=FINLEX, vm2026=VM2026, yle=YLE, kunta=KUNTA,
                 vero=VERO, sairaus=SAIRAUS, vahenny=VAHENNY, elo=ELO,
                 veroauto=VERO_AUTO)
    links.update(nums)
    pages = [
        ("fi/valtion-tulovero-2026", "Valtion tulovero 2026: viisi porrasta",
         "Valtion tuloveron viisi porrasta vuonna 2026: 12,64, 19,00, 30,25, 33,25 ja 37,50 prosenttia. Portaat 22 000, 32 600, 40 100 ja 52 100 eurossa, sekä laskuesimerkki 3 500 euron palkasta.", VALTIO),
        ("fi/kunnallisvero-2026", "Kunnallisvero 2026: keskimäärin 7,57 prosenttia",
         "Kunnallisvero on 7,57 prosenttia vuonna 2026 Manner-Suomessa. Kuntien prosentit vaihtelevat 4,7 ja 10,9 välillä, ja ero näkyy nettopalkassa satoja euroja vuodessa.", KUNNALLIS),
        ("fi/tyotulovahennys-2026", "Työtulovähennys 2026: 18 prosenttia, enintään 3 430 euroa",
         "Työtulovähennys on 18 prosenttia palkasta, enintään 3 430 euroa vuonna 2026. Vähennys pienenee 2 prosentilla 35 000 euron ylittävästä osasta ja pysähtyy 50 550 eurossa.", TYOTULO),
        ("fi/3500-euron-palkka-verojen-jalkeen", "3 500 euron palkka: 2 646 euroa käteen",
         "Kolmen tuhannen viidensadan euron kuukausipalkasta jää käteen 2 645,59 euroa vuonna 2026. TyEL, työttömyysvakuutus, sairaanhoitomaksu, päivärahamaksu ja verot rivi riviltä.", PALKKA),
    ]
    tpl = io.open(os.path.join(ROOT, "fi/index.html"), encoding="utf-8").read()
    header = tpl[tpl.index('<a class="skip"'):tpl.index('<main id="main">')]
    footer = tpl[tpl.index('<footer class="footer">'):]
    for path, title, desc, body in pages:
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
