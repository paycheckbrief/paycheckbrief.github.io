#!/usr/bin/env python3
"""Five Polish explainers for the Poland section.

Run from the repository root:  python3 scripts/build-pl-articulos.py

Every figure is the 2026 figure checked against the document named in the
sources block: the PIT scale and the tax-free amount from podatki.gov.pl, the
employee contribution rates and the health contribution from ZUS, the 282,600
zloty annual limit from Monitor Polski 1206 of 25 November 2025, the minimum
wage from Dziennik Ustaw 1242 of 15 September 2025, and the young person's
relief from podatki.gov.pl.
"""
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://paycheckbrief.github.io"

PIT = "https://podatki.gov.pl/podatki-firmowe/pit/stawki-i-limity"
PIT2 = ("https://podatki.gov.pl/poradniki-i-informatory/pit-2-pit-2a-pit-3-zasady-skladania-oswiadczen-"
        "o-stosowaniu-pomniejszenia-zaliczki-o-kwote-zmniejszajaca-podatek-112-124-lub-136")
KUP = ("https://podatki.gov.pl/twoj-e-pit-rozlicz-roczny-pit-online/pytania-i-odpowiedzi/"
       "koszty-uzyskania-przychodow/71-ile-wynosza-koszty-uzyskania-przychodow-w-rozliczeniu-pit-za-2026-rok")
ZDROW_ODL = "https://podatki.gov.pl/ulgi-i-odliczenia/odliczenie-skladek-na-ubezpieczenie-zdrowotne-pit"
MLODZI = "https://podatki.gov.pl/ulgi-i-odliczenia/ulga-dla-mlodych-pit"
ZUS_ZDROW = "https://www.zus.pl/firmy/rozliczenia-z-zus/skladki-na-ubezpieczenia/zdrowotne"
ZUS_BAZA = ("https://www.zus.pl/pracujacy/ubezpieczenie-zdrowotne-w-polsce/"
            "podstawa-wymiaru-skladek-na-ubezpieczenie-zdrowotne")
ZUS_SKLADKI = "https://www.zus.pl/firmy/rozliczenia-z-zus/skladki-na-ubezpieczenia/spoleczne"
ZUS_LIMIT = "https://dziennikustaw.gov.pl/M2025000120601.pdf"
ZUS_UMOWY = "https://www.zus.pl/-/umowy-cywilnoprawne-w-ubezpieczeniach-spolecznych"
MINIMUM = "https://dziennikustaw.gov.pl/D2025000124201.pdf"

ZDROWOTNA = """
  <nav class="crumbs" aria-label="Ścieżka"><a href="{base}/">Strona główna</a> <span>/</span> <a href="{base}/countries/">Kraje</a> <span>/</span> <a href="{base}/pl/">Polska</a> <span>/</span> <span aria-current="page">Składka zdrowotna 2026</span></nav>
  <h1>Składka zdrowotna 2026: 9 procent, którego nie odliczysz</h1>
  <div class="byline">Autor: <a href="{base}/author/mohamed-ahmed/">Mohamed Ahmed</a> &middot; Zaktualizowano <time datetime="2026-12-12">12 grudnia 2026</time> &middot; Sprawdzone wobec strony ZUS o składce zdrowotnej i serwisu podatki.gov.pl</div>
  <p class="lede">Z każdej wypłaty idzie 9 procent na składkę zdrowotną. Liczy się ona od kwoty po ZUS i od 2022 roku nie obniża podatku ani o złotówkę.</p>

  <h2>Ile wynosi składka zdrowotna</h2>
  <p>Stawka wynosi 9 procent podstawy wymiaru i jest jednakowa dla wszystkich, którzy płacą ją od umowy o pracę albo od zlecenia. ZUS opisuje ją jako miesięczną i niepodzielną, więc nie da się jej rozłożyć na raty ani zapłacić z góry za kilka miesięcy.</p>
  <p>Wyjątek dotyczy przedsiębiorców na podatku liniowym, którzy płacą 4,9 procent podstawy. Pracownik na etacie i zleceniobiorca bez innych tytułów do ubezpieczenia płacą zawsze pełne 9 procent, niezależnie od tego, ile zarabiają.</p>
  <p>Składka nie ma progu ani kwoty wolnej, bo liczy się od pierwszego złotego pensji. Nawet przy najniższym wynagrodzeniu trzeba ją zapłacić w całości, i to ona, a nie podatek, decyduje o różnicy między brutto a netto przy niskich kwotach.</p>

  <h2>Podstawa to pensja po ZUS</h2>
  <p>Podstawą nie jest kwota brutto z umowy, ale wynagrodzenie pomniejszone o składki emerytalną, rentową i chorobową, czyli o 13,71 procent. Zdrowotna liczy się więc od pieniędzy, które zostały po pierwszym potrąceniu.</p>
  <p>Przy 6 000 zł brutto składki społeczne wynoszą 823 zł, a podstawa spada do 5 177 zł. Dziewięć procent z tej kwoty to 466 zł miesięcznie, czyli mniej, niż wychodzi z prostego rachunku liczbowego od brutto.</p>
  <p>Różnica nie jest kosmetyczna. Kalkulator, który liczy 9 procent od samego brutto, pokaże 540 zł zamiast 466 zł i zaniży netto o 74 zł miesięcznie, a przez rok o prawie 900 zł.</p>
  <p>Przy kilku tytułach do ubezpieczenia każdy płatnik liczy składkę od swojej podstawy i kwoty się nie sumują. Etat i zlecenie u dwóch firm dają więc dwie osobne składki, każdą od własnego przychodu.</p>

  <h2>Ile zostaje z pensji</h2>
  <p>Tabela pokazuje całą ścieżkę przy jednym stosunku pracy, kosztach uzyskania 250 zł miesięcznie i bez żadnych ulg. Kwoty są zaokrąglone do złotówki, żeby porównanie między pensjami było czytelne.</p>
  <div class="tablewrap"><table data-stack>
    <caption>Źródło: stawki ZUS 2026 i skala PIT z podatki.gov.pl; obliczenie własne.</caption>
    <thead><tr><th>Brutto miesięcznie</th><th>ZUS 13,71 %</th><th>Zdrowotna 9 %</th><th>Netto</th></tr></thead>
    <tbody>
      <tr><td data-label="Brutto miesięcznie">4 806 zł</td><td data-label="ZUS 13,71 %">659 zł</td><td data-label="Zdrowotna 9 %">373 zł</td><td data-label="Netto">3 606 zł</td></tr>
      <tr><td data-label="Brutto miesięcznie">6 000 zł</td><td data-label="ZUS 13,71 %">823 zł</td><td data-label="Zdrowotna 9 %">466 zł</td><td data-label="Netto">4 420 zł</td></tr>
      <tr><td data-label="Brutto miesięcznie">8 000 zł</td><td data-label="ZUS 13,71 %">1 097 zł</td><td data-label="Zdrowotna 9 %">621 zł</td><td data-label="Netto">5 784 zł</td></tr>
      <tr><td data-label="Brutto miesięcznie">10 000 zł</td><td data-label="ZUS 13,71 %">1 371 zł</td><td data-label="Zdrowotna 9 %">777 zł</td><td data-label="Netto">7 147 zł</td></tr>
      <tr><td data-label="Brutto miesięcznie">15 000 zł</td><td data-label="ZUS 13,71 %">2 057 zł</td><td data-label="Zdrowotna 9 %">1 165 zł</td><td data-label="Netto">10 017 zł</td></tr>
    </tbody>
  </table></div>
  <p>Przy najniższym wynagrodzeniu składka wynosi 373 zł miesięcznie i jest większa od zaliczki na PIT. Przy 10 000 zł brutto rośnie do 777 zł, a netto zostaje na poziomie 71 procent pensji.</p>
  <p>Składka rośnie wolniej niż pensja, bo podstawa jest pomniejszona o ZUS. Przy 15 000 zł brutto to 1 165 zł, czyli 7,8 procent brutto, a nie pełne 9 procent, i ta różnica rośnie z każdą podwyżką.</p>

  <h2>Dlaczego nie ma jej w odliczeniach</h2>
  <p>Do końca 2021 roku od podatku odejmowało się 7,75 procent podstawy, a pozostałe 1,25 punktu było stratą, której nie dało się odzyskać. Polski Ład zabrał całe odliczenie i zostawił pełne 9 procent po stronie potrąceń.</p>
  <p>Od 2022 roku pracownik płaci więc 9 procent i nie odejmuje nic od podatku. Składka nie jest też kosztem uzyskania przychodu, więc nie zmniejsza dochodu przed opodatkowaniem i nie wraca w rozliczeniu rocznym.</p>
  <p>Odliczają ją tylko przedsiębiorcy: na 19-procentowym podatku liniowym, na ryczałcie i na karcie podatkowej, i tylko od działalności, a nie od etatu. Osoba zatrudniona na umowie o pracę nie ma takiej możliwości.</p>

  <h2>Składka przy dwóch umowach</h2>
  <p>Każdy płatnik liczy składkę od własnej podstawy, więc przy dwóch etatach płacisz 9 procent od każdej umowy osobno. Podstawy się nie sumują i nie ma jednej wspólnej składki, którą można by policzyć raz za cały rok.</p>
  <p>To samo dotyczy etatu i zlecenia u dwóch różnych firm. ZUS dostaje dwie składki, a na pasku widzisz dwa osobne potrącenia, nawet jeśli obie umowy trwają w tym samym miesiącu.</p>

  <h2>Czego składka nie obejmuje</h2>
  <p>Składka zdrowotna nie daje prawa do zasiłku chorobowego ani do emerytury, bo za te świadczenia odpowiadają składki społeczne. Nie zwalnia też z dopłat do leków ani do prywatnej wizyty, bo te koszty zależą od świadczenia.</p>
  <p>To, co pokrywa NFZ, zależy od rodzaju leczenia, a nie od wysokości zapłaconej składki. Wyższa pensja nie daje więc szerszego koszyka świadczeń, tylko większy wkład w system.</p>

  <h2>Jak sprawdzić podstawę na pasku</h2>
  <p>Na pasku wypłaty podstawa zdrowotnej jest zwykle osobnym wierszem, obok składek społecznych. Jeśli widzisz tylko kwotę składki, podziel ją przez 0,09 i porównaj wynik z pensją po ZUS.</p>
  <p>Przy zmianie pracy nowy pracodawca liczy składkę od nowej podstawy i nie dziedziczy żadnych potrąceń z poprzedniego zakładu. Przy przerwie w zatrudnieniu składka jest naliczana tylko za miesiące, w których była wypłata.</p>

  <h2>Pytania i odpowiedzi</h2>
  <p><strong>Czy składka wynosi 9 procent od brutto?</strong> Nie. Podstawa to brutto pomniejszone o składki społeczne pracownika, czyli o 13,71 procent, i dopiero od tej kwoty liczy się 9 procent.</p>
  <p><strong>Czy mogę ją odliczyć od podatku?</strong> Na etacie i na zleceniu nie. Odliczają ją tylko przedsiębiorcy na podatku liniowym, ryczałcie i karcie podatkowej, i tylko od działalności.</p>
  <p><strong>Ile wynosi przy minimalnym wynagrodzeniu?</strong> Przy 4 806 zł brutto składka wynosi 373 zł miesięcznie, a netto 3 606 zł przy jednym etacie i kosztach 250 zł.</p>
  <p><strong>Czy składka ma roczny limit?</strong> Nie ma. Limit 282 600 zł dotyczy tylko składek emerytalnej i rentowej, a zdrowotna jest płacona przez cały rok od każdej wypłaty.</p>
  <p><strong>Czy student do 26 lat płaci składkę?</strong> Przy umowie zlecenia student do 26 lat nie podlega ubezpieczeniu zdrowotnemu, więc składki nie ma. Przy etacie podlega i płaci jak każdy pracownik.</p>
  <p><strong>Co się dzieje przy chorobowym?</strong> Składka jest liczona od faktycznej podstawy miesiąca, więc przy zasiłku z ZUS podstawa i składka są inne niż w pełnym miesiącu pracy.</p>

  <h2>Co zrobić</h2>
  <p>Znajdź na pasku wypłaty wiersz ze składką zdrowotną i porównaj go z 9 procentami kwoty po ZUS. Jeśli wychodzi 9 procent od brutto, poproś kadry o wyjaśnienie, bo potrącenie jest za wysokie.</p>
  <p>Wpisz swoją pensję w kalkulator brutto netto, żeby zobaczyć całą ścieżkę: ZUS, zdrowotną, PIT i kwotę, która faktycznie wpływa na konto.</p>

  <section id="sources" class="page">
  <div class="wrap">
    <h2>Źródła</h2>
    <ul>
      <li>ZUS, składka na ubezpieczenie zdrowotne: 9 procent podstawy wymiaru, miesięczna i niepodzielna, 4,9 procent przy podatku liniowym — <a href="{zus_zdrow}" rel="nofollow noopener" target="_blank">zus.pl</a>.</li>
      <li>ZUS, podstawa wymiaru składki zdrowotnej pracowników: wynagrodzenie pomniejszone o składki emerytalne i rentowe — <a href="{zus_baza}" rel="nofollow noopener" target="_blank">zus.pl</a>.</li>
      <li>ZUS, finansowanie składek: emerytalna 9,76 procent, rentowa 1,5 procent, chorobowa 2,45 procent po stronie pracownika — <a href="{zus_skladki}" rel="nofollow noopener" target="_blank">zus.pl</a>.</li>
      <li>podatki.gov.pl, odliczenie składek na ubezpieczenie zdrowotne: tylko działalność na 19 procent, ryczałt i karta podatkowa, aktualizacja 30 listopada 2026 — <a href="{zdrow_odl}" rel="nofollow noopener" target="_blank">podatki.gov.pl</a>.</li>
      <li>podatki.gov.pl, stawki i limity: skala 12 i 32 procent, kwota zmniejszająca 3 600 zł — <a href="{pit}" rel="nofollow noopener" target="_blank">podatki.gov.pl</a>.</li>
      <li>ZUS, umowy zlecenia i umowy o dzieło w ubezpieczeniach społecznych: student lub uczeń do 26 lat nie jest obejmowany ubezpieczeniami, a zlecenie dla własnego pracodawcy jest oskładkowane jak stosunek pracy — <a href="{zus_umowy}" rel="nofollow noopener" target="_blank">zus.pl</a>.</li>
      <li>Obwieszczenie Ministra Rodziny, Pracy i Polityki Społecznej z 19 listopada 2025 r. w sprawie kwoty ograniczenia rocznej podstawy wymiaru składek: 282 600 zł — <a href="{zus_limit}" rel="nofollow noopener" target="_blank">Monitor Polski poz. 1206</a>.</li>
    </ul>
    <p class="reviewed">Sprawdzone 12 grudnia 2026. Informacja ogólna, nie porada podatkowa.</p>
  </div>
  </section>
"""

KWOTA = """
  <nav class="crumbs" aria-label="Ścieżka"><a href="{base}/">Strona główna</a> <span>/</span> <a href="{base}/countries/">Kraje</a> <span>/</span> <a href="{base}/pl/">Polska</a> <span>/</span> <span aria-current="page">Kwota wolna od podatku 2026</span></nav>
  <h1>Kwota wolna od podatku 2026: 30 000 zł i 300 zł miesięcznie</h1>
  <div class="byline">Autor: <a href="{base}/author/mohamed-ahmed/">Mohamed Ahmed</a> &middot; Zaktualizowano <time datetime="2026-12-12">12 grudnia 2026</time> &middot; Sprawdzone wobec poradnika PIT-2 i skali podatkowej w serwisie podatki.gov.pl</div>
  <p class="lede">Twoja kwota wolna to 30 000 zł dochodu. W praktyce dostajesz ją jako 300 zł mniej zaliczki co miesiąc, ale tylko wtedy, gdy płatnik wie, że mu przysługuje.</p>

  <h2>Skąd bierze się 30 000 zł</h2>
  <p>Ustawa o PIT nie mówi wprost o kwocie wolnej, tylko o kwocie zmniejszającej podatek, która wynosi 3 600 zł rocznie przy stawce 12 procent. Podziel 3 600 przez 12 procent i dostajesz 30 000 zł, czyli dochód, od którego podatek wynosi zero.</p>
  <p>Tak właśnie liczy to Ministerstwo Finansów w objaśnieniach do PIT-2. Kwota wolna jest więc pochodną dwóch liczb: stawki w pierwszym progu i kwoty zmniejszającej, a nie osobnym przepisem o zwolnieniu.</p>
  <p>Miesięcznie kwota zmniejszająca to jedna dwunasta, czyli 300 zł. Tyle mniej zaliczki płatnik pobiera z twojej wypłaty, i to jest jedyne miejsce, w którym kwota wolna jest widoczna na pasku.</p>

  <h2>Jedna kwota na wszystkie dochody</h2>
  <p>Kwota wolna jest jedna i wspólna dla wszystkich dochodów opodatkowanych według skali. Nie mnoży się przez liczbę umów ani przez liczbę pracodawców, więc dwie umowy nie dają dwóch kwot wolnych.</p>
  <p>Jeśli pracujesz w dwóch miejscach i w obu złożysz PIT-2 na pełne 300 zł, na koniec roku wyjdzie nadpłata. Rozliczenie roczne to wyrówna, ale przez cały rok dostajesz mniejsze wypłaty, niż powinieneś.</p>
  <p>Dlatego 300 zł można podzielić na maksymalnie trzech płatników: po 300, po 150 zł (jedna dwudziesta czwarta) albo po 100 zł (jedna trzydziesta szósta). Suma pomniejszeń nie może przekroczyć 300 zł miesięcznie.</p>

  <h2>PIT-2 i co z niego wynika</h2>
  <p>PIT-2 to oświadczenie, w którym wskazujesz płatnika i część kwoty zmniejszającej. Składasz je raz i działa w kolejnych latach, dopóki czegoś nie zmienisz albo nie wycofasz.</p>
  <p>Płatnik stosuje je najpóźniej od miesiąca następującego po miesiącu, w którym je dostał. Przy ZUS i innych organach rentowych termin jest dłuższy, dwumiesięczny, więc pierwsza wypłata może jeszcze nie być pomniejszona.</p>
  <p>Przy zleceniu złóż PIT-2, jeśli chcesz, żeby zleceniodawca pomniejszał zaliczkę o 300 zł. Bez tego oświadczenia zaliczka jest liczona bez kwoty zmniejszającej, a pieniądze wracają dopiero w zeznaniu rocznym.</p>

  <h2>Ile to daje miesięcznie</h2>
  <p>Różnica jest stała: 300 zł zaliczki mniej w każdym miesiącu, dopóki podatek w ogóle się należy. Tabela pokazuje, jak to wygląda przy czterech pensjach i jednym etacie.</p>
  <div class="tablewrap"><table data-stack>
    <caption>Źródło: skala 12 i 32 procent z podatki.gov.pl, stawki ZUS 2026; obliczenie własne dla jednego etatu i kosztów 250 zł.</caption>
    <thead><tr><th>Brutto miesięcznie</th><th>PIT z kwotą wolną</th><th>PIT bez kwoty wolnej</th><th>Różnica</th></tr></thead>
    <tbody>
      <tr><td data-label="Brutto miesięcznie">4 806 zł</td><td data-label="PIT z kwotą wolną">168 zł</td><td data-label="PIT bez kwoty wolnej">468 zł</td><td data-label="Różnica">300 zł</td></tr>
      <tr><td data-label="Brutto miesięcznie">6 000 zł</td><td data-label="PIT z kwotą wolną">291 zł</td><td data-label="PIT bez kwoty wolnej">591 zł</td><td data-label="Różnica">300 zł</td></tr>
      <tr><td data-label="Brutto miesięcznie">10 000 zł</td><td data-label="PIT z kwotą wolną">705 zł</td><td data-label="PIT bez kwoty wolnej">1 005 zł</td><td data-label="Różnica">300 zł</td></tr>
      <tr><td data-label="Brutto miesięcznie">15 000 zł</td><td data-label="PIT z kwotą wolną">1 762 zł</td><td data-label="PIT bez kwoty wolnej">2 062 zł</td><td data-label="Różnica">300 zł</td></tr>
    </tbody>
  </table></div>
  <p>Przy pensji bliskiej minimalnej podatek i tak schodzi prawie do zera, więc 300 zł nie zawsze widać w całości. Przy 4 806 zł zaliczka z kwotą wynosi 168 zł, a bez niej 468 zł, i to jest różnica, którą zauważysz na koncie.</p>

  <h2>Kiedy kwota przestaje działać</h2>
  <p>Powyżej 120 000 zł dochodu podatek liczy się inaczej: 10 800 zł plus 32 procent nadwyżki. Kwota zmniejszająca jest już wliczona w te 10 800 zł, więc nie odejmujesz jej drugi raz od podatku.</p>
  <p>Oznacza to, że przy wysokich dochodach 300 zł miesięcznie nie pojawia się jako osobna pozycja na pasku. Wraca dopiero w rozliczeniu rocznym, jeśli dochód za cały rok spadnie poniżej progu.</p>

  <h2>Czego kwota wolna nie obejmuje</h2>
  <p>Nie działa przy podatku liniowym 19 procent, przy ryczałcie ani przy karcie podatkowej. Nie obejmuje też dochodów z kapitałów, ze zbycia nieruchomości i z wygranych, bo te mają własne zasady.</p>
  <p>Nie zwalnia z ZUS ani ze składki zdrowotnej. Te potrącenia liczą się od pensji niezależnie od tego, ile podatku zapłacisz, więc kwota wolna zmienia tylko jedną z trzech pozycji na pasku.</p>

  <h2>Kwota wolna przy zmianie pracy</h2>
  <p>Przy zmianie pracodawcy w trakcie roku nowy płatnik stosuje PIT-2 od miesiąca następującego po otrzymaniu oświadczenia, więc pierwsza wypłata może przyjść bez pomniejszenia. Oświadczenie złożone u poprzedniego pracodawcy nie przechodzi automatycznie na nowego, ale u tego samego płatnika nie musisz go ponawiać w kolejnych latach.</p>
  <p>Ulgi zerowe, takie jak ulga dla młodych czy ulga dla rodzin 4+, działają niezależnie od kwoty wolnej. Przy ich limicie 85 528 zł kwota wolna liczy się dopiero od nadwyżki, która podlega opodatkowaniu według skali.</p>

  <h2>Pytania i odpowiedzi</h2>
  <p><strong>Ile wynosi kwota wolna w 2026 roku?</strong> 30 000 zł dochodu, co daje kwotę zmniejszającą podatek 3 600 zł rocznie, czyli 300 zł miesięcznie.</p>
  <p><strong>Czy muszę składać PIT-2 co roku?</strong> Nie. Oświadczenie złożone raz działa w kolejnych latach, dopóki go nie wycofasz lub nie zmienisz jego treści.</p>
  <p><strong>Co jeśli pracuję w dwóch firmach?</strong> Podziel 300 zł między płatników, na przykład po 150 zł. Pełne 300 zł u obu oznacza nadpłatę do wyrównania w zeznaniu rocznym.</p>
  <p><strong>Czy kwota wolna zwalnia z podatku całą pensję?</strong> Nie. Obniża podatek o 3 600 zł rocznie, a nie dochód. Przy pensji 4 806 zł zostaje 168 zł zaliczki miesięcznie.</p>
  <p><strong>Czy PIT-2 działa przy zleceniu?</strong> Tak, ale musisz je złożyć. Zleceniodawca stosuje 300 zł od miesiąca następującego po otrzymaniu oświadczenia.</p>
  <p><strong>Czy kwota wolna przechodzi na następny rok?</strong> Nie. Niewykorzystanej kwoty nie da się przenieść ani odzyskać poza rozliczeniem tego samego roku.</p>

  <h2>Co zrobić</h2>
  <p>Sprawdź na pasku, czy wiersz zaliczki na PIT jest pomniejszony o 300 zł. Jeśli nie, złóż PIT-2 u pracodawcy lub u zleceniodawcy, a pomniejszenie pojawi się od następnego miesiąca.</p>
  <p>Przy dwóch umowach podziel kwotę między płatników i zapisz, ile komu wskazałeś. W kalkulatorze PIT wpisz roczny dochód i porównaj wynik z sumą zaliczek z pasków.</p>

  <section id="sources" class="page">
  <div class="wrap">
    <h2>Źródła</h2>
    <ul>
      <li>podatki.gov.pl, PIT-2, PIT-2A, PIT-3: kwota wolna 30 000 zł, kwota zmniejszająca 3 600 zł, 1/12 czyli 300 zł, podział na maksymalnie trzech płatników, aktualizacja 26 listopada 2026 — <a href="{pit2}" rel="nofollow noopener" target="_blank">podatki.gov.pl</a>.</li>
      <li>podatki.gov.pl, stawki i limity: 12 procent do 120 000 zł, 32 procent od nadwyżki, 10 800 zł plus 32 procent, kwota zmniejszająca 3 600 zł — <a href="{pit}" rel="nofollow noopener" target="_blank">podatki.gov.pl</a>.</li>
      <li>podatki.gov.pl, koszty uzyskania przychodów w rozliczeniu za 2026 rok: 3 000 zł, 4 500 zł i 3 600 zł — <a href="{kup}" rel="nofollow noopener" target="_blank">podatki.gov.pl</a>.</li>
      <li>ZUS, finansowanie składek: emerytalna 9,76 procent, rentowa 1,5 procent, chorobowa 2,45 procent po stronie pracownika — <a href="{zus_skladki}" rel="nofollow noopener" target="_blank">zus.pl</a>.</li>
    </ul>
    <p class="reviewed">Sprawdzone 12 grudnia 2026. Informacja ogólna, nie porada podatkowa.</p>
  </div>
  </section>
"""
MINIMUM_ART = """
  <nav class="crumbs" aria-label="Ścieżka"><a href="{base}/">Strona główna</a> <span>/</span> <a href="{base}/countries/">Kraje</a> <span>/</span> <a href="{base}/pl/">Polska</a> <span>/</span> <span aria-current="page">Minimalne wynagrodzenie 2026</span></nav>
  <h1>Minimalne wynagrodzenie 2026: 4 806 zł brutto, 3 606 zł na rękę</h1>
  <div class="byline">Autor: <a href="{base}/author/mohamed-ahmed/">Mohamed Ahmed</a> &middot; Zaktualizowano <time datetime="2026-12-12">12 grudnia 2026</time> &middot; Sprawdzone wobec rozporządzenia Rady Ministrów z 11 września 2025 r. i stawek ZUS</div>
  <p class="lede">Minimalne wynagrodzenie w Polsce to 4 806 zł brutto miesięcznie. Po potrąceniach zostaje z niego 3 606 zł, jeśli pracujesz na jednym etacie i nie masz ulg.</p>

  <h2>Ile wynosi i od kiedy</h2>
  <p>Minimalne wynagrodzenie za pracę wynosi 4 806 zł miesięcznie od 1 stycznia 2026 roku, a minimalna stawka godzinowa to 31,40 zł. Obie kwoty pochodzą z rozporządzenia Rady Ministrów z 11 września 2025 roku, opublikowanego w Dzienniku Ustaw pod pozycją 1242.</p>
  <p>W całym roku nie ma drugiej podwyżki, więc kwota z stycznia obowiązuje do grudnia. To inna sytuacja niż w latach, w których minimum rosło dwa razy, w styczniu i w lipcu.</p>
  <p>Stawka godzinowa dotyczy nie tylko etatu. Obowiązuje też przy umowach zlecenia i o dzieło, jeśli nie są to umowy z własnym pracownikiem, więc zleceniodawca nie może zapłacić mniej niż 31,40 zł za godzinę.</p>

  <h2>Od brutto do netto, pozycja po pozycji</h2>
  <p>Przy minimalnym wynagrodzeniu potrącenia liczy się tak samo jak przy każdej innej pensji. Różnica jest jedna: podatek jest mały, bo kwota zmniejszająca zabiera prawie całą zaliczkę.</p>
  <div class="tablewrap"><table data-stack>
    <caption>Źródło: stawki ZUS 2026 i skala PIT z podatki.gov.pl; obliczenie własne dla jednego etatu i kosztów 250 zł miesięcznie.</caption>
    <thead><tr><th>Pozycja</th><th>Miesięcznie</th></tr></thead>
    <tbody>
      <tr><td data-label="Pozycja">Wynagrodzenie brutto</td><td data-label="Miesięcznie">4 806 zł</td></tr>
      <tr><td data-label="Pozycja">Składki społeczne 13,71 %</td><td data-label="Miesięcznie">659 zł</td></tr>
      <tr><td data-label="Pozycja">Podstawa składki zdrowotnej</td><td data-label="Miesięcznie">4 147 zł</td></tr>
      <tr><td data-label="Pozycja">Składka zdrowotna 9 %</td><td data-label="Miesięcznie">373 zł</td></tr>
      <tr><td data-label="Pozycja">Zaliczka na PIT 12 %</td><td data-label="Miesięcznie">168 zł</td></tr>
      <tr><td data-label="Pozycja">Netto</td><td data-label="Miesięcznie">3 606 zł</td></tr>
    </tbody>
  </table></div>
  <p>Z 4 806 zł zostaje 3 606 zł, czyli 75 procent brutto. Potrącenia to 1 200 zł miesięcznie: 659 zł do ZUS, 373 zł na zdrowotne i 168 zł zaliczki na podatek.</p>
  <p>Kwoty w tabeli są zaokrąglone do złotówki, a suma zaokrągleń może różnić się od wyniku liczonego na groszach o jeden złoty. Płatnik liczy na groszach i dopiero potem zaokrągla podatek.</p>

  <h2>Dlaczego netto nie rośnie tak szybko</h2>
  <p>Przy najniższej pensji składka zdrowotna jest większa niż podatek, co jest odwrotnością tego, czego ludzie oczekują po stawkach 12 i 32 procent. Powód jest prosty: 9 procent liczy się od podstawy po ZUS i nie ma progu ani kwoty wolnej.</p>
  <p>Podatek ma kwotę zmniejszającą 3 600 zł rocznie, która przy tej pensji zjada prawie całą zaliczkę. Zostaje 168 zł miesięcznie, czyli 3,5 procent brutto, i dlatego minimalne wynagrodzenie jest bardziej obciążone składkami niż podatkiem.</p>

  <h2>Kto dostaje minimum</h2>
  <p>Każdy pracownik na pełny etat ma prawo do co najmniej 4 806 zł brutto miesięcznie, niezależnie od stanowiska i stażu. Niższa kwota jest możliwa przy niepełnym wymiarze czasu pracy, a nie przy pełnym etacie.</p>
  <p>Przy części etatu minimum liczy się proporcjonalnie do liczby godzin. Na pół etatu to 2 403 zł brutto, a stawka godzinowa pozostaje taka sama jak przy pełnym wymiarze.</p>

  <h2>Minimum a zlecenie</h2>
  <p>Przy zleceniu nie ma pensji miesięcznej, jest stawka godzinowa 31,40 zł. Zleceniobiorca rozlicza się z liczby godzin, a nie z gotowej kwoty miesięcznej, więc jego przychód zależy od tego, ile faktycznie przepracował.</p>
  <p>Student do 26 lat na zleceniu nie płaci ZUS ani składki zdrowotnej. Z 4 806 zł brutto zostaje mu wtedy 4 345 zł bez PIT-2 albo 4 645 zł z PIT-2, bo potrącana jest tylko zaliczka na podatek.</p>
  <p>Osoba na zleceniu bez statusu studenta płaci pełne składki. Bez PIT-2 wychodzi jej mniej niż na etacie, bo traci kwotę zmniejszającą, ale koszty 20 procent nadrabiają tę różnicę, gdy złoży oświadczenie.</p>

  <h2>Co się zmienia przy niepełnym miesiącu</h2>
  <p>Przy chorobowym, urlopie bezpłatnym albo późniejszym starcie w pracy wynagrodzenie za miesiąc jest niższe niż minimum, bo liczy się za faktycznie przepracowany czas. Minimum sprawdza się wtedy jako stawka godzinowa pomnożona przez godziny pracy, a nie jako stała kwota na pasku.</p>
  <p>W pierwszym miesiącu pracy pensja jest proporcjonalna do dni, które przepracowałeś, i tak samo proporcjonalne są składki. Netto spada wtedy szybciej niż sama pensja, bo kwota zmniejszająca 300 zł jest stała i przy małej podstawie może przewyższyć cały podatek.</p>

  <h2>Pytania i odpowiedzi</h2>
  <p><strong>Ile wynosi minimalne wynagrodzenie w 2026 roku?</strong> 4 806 zł brutto miesięcznie i 31,40 zł za godzinę, od 1 stycznia 2026 roku, bez drugiej podwyżki w ciągu roku.</p>
  <p><strong>Ile to netto?</strong> 3 606 zł przy jednym etacie, kosztach 250 zł i braku ulg, czyli 75 procent kwoty brutto.</p>
  <p><strong>Czy minimalne wynagrodzenie zależy od regionu?</strong> Nie. W Polsce jest jedna kwota dla całego kraju, inaczej niż w krajach, które ustalają płacę minimalną regionalnie.</p>
  <p><strong>Czy student płaci składki od minimalnej kwoty?</strong> Na zleceniu student do 26 lat nie płaci ZUS ani zdrowotnej, tylko zaliczkę na PIT, więc dostaje ponad 4 300 zł z 4 806 zł brutto.</p>
  <p><strong>Co jeśli pracodawca płaci mniej?</strong> To naruszenie przepisów o minimalnym wynagrodzeniu. Różnicę można dochodzić jak zaległe wynagrodzenie, wraz z odsetkami.</p>

  <h2>Co zrobić</h2>
  <p>Porównaj kwotę brutto w umowie z 4 806 zł i sprawdź, czy etat jest pełny. Przy części etatu przelicz minimum proporcjonalnie do wymiaru, a przy zleceniu sprawdź stawkę za godzinę.</p>
  <p>Wpisz swoją kwotę w kalkulator brutto netto i sprawdź, czy netto zgadza się z paskiem wypłaty. Jeśli różni się o więcej niż złotówkę, zapytaj kadry, jakie koszty i jakie składki przyjęli.</p>

  <section id="sources" class="page">
  <div class="wrap">
    <h2>Źródła</h2>
    <ul>
      <li>Rozporządzenie Rady Ministrów z 11 września 2025 r. w sprawie wysokości minimalnego wynagrodzenia za pracę oraz minimalnej stawki godzinowej w 2026 r.: 4 806 zł i 31,40 zł od 1 stycznia 2026 r. — <a href="{minimum}" rel="nofollow noopener" target="_blank">Dziennik Ustaw poz. 1242</a>.</li>
      <li>ZUS, finansowanie składek: emerytalna 9,76 procent, rentowa 1,5 procent, chorobowa 2,45 procent po stronie pracownika — <a href="{zus_skladki}" rel="nofollow noopener" target="_blank">zus.pl</a>.</li>
      <li>ZUS, składka na ubezpieczenie zdrowotne: 9 procent podstawy wymiaru — <a href="{zus_zdrow}" rel="nofollow noopener" target="_blank">zus.pl</a>.</li>
      <li>ZUS, umowy zlecenia i umowy o dzieło w ubezpieczeniach społecznych: student lub uczeń do 26 lat nie jest obejmowany ubezpieczeniami — <a href="{zus_umowy}" rel="nofollow noopener" target="_blank">zus.pl</a>.</li>
      <li>podatki.gov.pl, stawki i limity: 12 procent do 120 000 zł i kwota zmniejszająca 3 600 zł — <a href="{pit}" rel="nofollow noopener" target="_blank">podatki.gov.pl</a>.</li>
      <li>podatki.gov.pl, dochody z umowy zlecenia: koszty 20 procent od przychodu pomniejszonego o składki — <a href="{zlecenie}" rel="nofollow noopener" target="_blank">podatki.gov.pl</a>.</li>
    </ul>
    <p class="reviewed">Sprawdzone 12 grudnia 2026. Informacja ogólna, nie porada podatkowa.</p>
  </div>
  </section>
"""

ZLECENIE = """
  <nav class="crumbs" aria-label="Ścieżka"><a href="{base}/">Strona główna</a> <span>/</span> <a href="{base}/countries/">Kraje</a> <span>/</span> <a href="{base}/pl/">Polska</a> <span>/</span> <span aria-current="page">Umowa zlecenie 2026</span></nav>
  <h1>Umowa zlecenie 2026: ile netto i dlaczego więcej niż na etacie</h1>
  <div class="byline">Autor: <a href="{base}/author/mohamed-ahmed/">Mohamed Ahmed</a> &middot; Zaktualizowano <time datetime="2026-12-12">12 grudnia 2026</time> &middot; Sprawdzone wobec serwisu podatki.gov.pl i stawek ZUS 2026</div>
  <p class="lede">Zlecenie rozlicza się inaczej niż etat, bo koszty uzyskania wynoszą 20 procent przychodu. Na 6 000 zł brutto dostajesz 4 214 zł na rękę.</p>

  <h2>Co potrąca zleceniodawca</h2>
  <p>Zleceniodawca potrąca składki społeczne, składkę zdrowotną i zaliczkę na PIT, w tej samej kolejności co przy etacie: najpierw ZUS, potem zdrowotna, na końcu podatek. Każde z tych potrąceń ma inną podstawę, więc nie da się ich dodać do siebie i podzielić przez jeden procent.</p>
  <p>Składki społeczne to 13,71 procent: emerytalna 9,76, rentowa 1,5 i chorobowa 2,45. Płacisz je wtedy, gdy zlecenie jest twoim jedynym tytułem do ubezpieczenia, a przy drugim tytule składki mogą być naliczone tylko z jednego.</p>
  <p>Składka zdrowotna wynosi 9 procent podstawy, którą jest przychód minus składki społeczne. Nie odliczasz jej od podatku, tak samo jak na etacie, i nie ma znaczenia, czy zlecenie jest twoim głównym źródłem dochodu.</p>

  <h2>Koszty uzyskania 20 procent</h2>
  <p>To najważniejsza różnica wobec etatu. Przy zleceniu koszty wynoszą 20 procent przychodu pomniejszonego o składki społeczne, które zleceniodawca potrącił w danym miesiącu, i liczy je się od każdej wypłaty osobno.</p>
  <p>Na etacie koszty są kwotowe: 250 zł miesięcznie, czyli 3 000 zł rocznie. Przy zleceniu 20 procent rośnie razem z przychodem i nie ma rocznego limitu, więc im wyższa umowa, tym większa korzyść.</p>
  <p>Koszty obniżają dochód, więc obniżają też podatek. Przy 6 000 zł brutto to 1 035 zł miesięcznie, czyli cztery razy więcej niż kwotowe koszty etatu.</p>

  <h2>Ile zostaje z 6 000 zł</h2>
  <p>Przykład bez PIT-2, czyli bez kwoty zmniejszającej 300 zł. Założenia: jedno zlecenie, brak innych tytułów do ubezpieczenia, koszty 20 procent i jedna wypłata w miesiącu.</p>
  <div class="tablewrap"><table data-stack>
    <caption>Źródło: stawki ZUS 2026 i skala PIT z podatki.gov.pl; obliczenie własne.</caption>
    <thead><tr><th>Pozycja</th><th>Miesięcznie</th></tr></thead>
    <tbody>
      <tr><td data-label="Pozycja">Przychód brutto</td><td data-label="Miesięcznie">6 000 zł</td></tr>
      <tr><td data-label="Pozycja">Składki społeczne 13,71 %</td><td data-label="Miesięcznie">823 zł</td></tr>
      <tr><td data-label="Pozycja">Podstawa składki zdrowotnej</td><td data-label="Miesięcznie">5 177 zł</td></tr>
      <tr><td data-label="Pozycja">Składka zdrowotna 9 %</td><td data-label="Miesięcznie">466 zł</td></tr>
      <tr><td data-label="Pozycja">Koszty uzyskania 20 %</td><td data-label="Miesięcznie">1 035 zł</td></tr>
      <tr><td data-label="Pozycja">Dochód</td><td data-label="Miesięcznie">4 142 zł</td></tr>
      <tr><td data-label="Pozycja">Zaliczka na PIT 12 %</td><td data-label="Miesięcznie">497 zł</td></tr>
      <tr><td data-label="Pozycja">Netto</td><td data-label="Miesięcznie">4 214 zł</td></tr>
    </tbody>
  </table></div>
  <p>Netto wynosi 4 214 zł, czyli 70 procent przychodu. Na etacie z tą samą kwotą brutto dostałbyś 4 420 zł, bo etat stosuje kwotę zmniejszającą z mocy ustawy, a zlecenie tylko po złożeniu PIT-2.</p>

  <h2>Z PIT-2 netto rośnie o 300 zł</h2>
  <p>Zleceniodawca pomniejsza zaliczkę o 300 zł miesięcznie, jeśli złożysz mu PIT-2. Bez tego oświadczenia zaliczka jest liczona bez kwoty zmniejszającej, a różnica wraca dopiero w rozliczeniu rocznym.</p>
  <p>Przy 6 000 zł netto rośnie z 4 214 zł do 4 514 zł, czyli o 7 procent. To więcej niż na etacie z tą samą kwotą brutto, właśnie dzięki kosztom 20 procent, które przewyższają kwotowe 250 zł.</p>

  <h2>Student do 26 lat</h2>
  <p>Student do 26 lat na zleceniu nie podlega ubezpieczeniu społecznemu ani zdrowotnemu, więc nie ma ani 13,71 procent ZUS, ani 9 procent zdrowotnej. Zostaje tylko zaliczka na PIT, liczona od przychodu minus koszty 20 procent.</p>
  <p>Przy 3 000 zł brutto netto wynosi 2 712 zł bez PIT-2 albo 3 000 zł z PIT-2, bo podatek spada do zera. Do 26 lat działa też ulga dla młodych, która zwalnia przychody z etatu i zlecenia do 85 528 zł rocznie.</p>

  <h2>Kiedy zlecenie ma składki jak etat</h2>
  <p>Zlecenie zawarte z własnym pracodawcą jest oskładkowane tak jak etat, także od strony pracodawcy. To sytuacja, w której zlecenie nie daje przewagi kosztowej, a różnica sprowadza się do braku urlopu i okresu wypowiedzenia.</p>
  <p>Przy kilku tytułach do ubezpieczenia składki społeczne mogą być naliczone tylko z jednego, ale zdrowotna jest liczona od każdego tytułu osobno. Dlatego druga umowa zwykle nie zwiększa ZUS, a zwiększa zdrowotną.</p>

  <h2>Co jeszcze różni zlecenie od etatu</h2>
  <p>Zlecenie nie daje płatnego urlopu, nie daje wynagrodzenia za czas choroby wypłacanego przez zleceniodawcę i nie ma okresu wypowiedzenia, jeśli umowa nie mówi inaczej. Za czas, w którym nie pracujesz, nie dostajesz pieniędzy, a składki liczą się tylko od faktycznie wypłaconego przychodu.</p>
  <p>Z drugiej strony zlecenie nie ogranicza cię do jednego pracodawcy ani nie wymaga podporządkowania takiego jak stosunek pracy. Przy dwóch zleceniach masz więc dwa przychody, dwie składki zdrowotne i jeden limit składek społecznych, liczony od sumy podstaw.</p>

  <h2>Pytania i odpowiedzi</h2>
  <p><strong>Ile netto z 6 000 zł na zleceniu?</strong> 4 214 zł bez PIT-2 i 4 514 zł z PIT-2, przy braku innych tytułów do ubezpieczenia i kosztach 20 procent.</p>
  <p><strong>Czy zlecenie ma składkę zdrowotną?</strong> Tak, 9 procent podstawy po odjęciu składek społecznych, chyba że jesteś studentem do 26 lat i nie masz innego tytułu do ubezpieczenia.</p>
  <p><strong>Czy koszty 20 procent mają limit?</strong> Nie mają rocznego limitu. Limit 120 000 zł dotyczy 50-procentowych kosztów autorskich, a nie 20-procentowych przy zleceniu.</p>
  <p><strong>Czy mogę odliczyć składkę zdrowotną?</strong> Nie, jeśli rozliczasz się według skali. Odliczają ją przedsiębiorcy na podatku liniowym, ryczałcie i karcie podatkowej.</p>
  <p><strong>Czy zlecenie daje prawo do zasiłku chorobowego?</strong> Składka chorobowa jest obowiązkowa, więc po okresie wyczekiwania zasiłek przysługuje, podobnie jak przy etacie.</p>
  <p><strong>Czy zlecenie daje urlop?</strong> Nie. Zlecenie nie ma prawa do płatnego urlopu ani do wynagrodzenia za czas choroby wypłacanego przez zleceniodawcę.</p>

  <h2>Co zrobić</h2>
  <p>Złóż PIT-2 u zleceniodawcy, jeśli nie masz innego płatnika, który już stosuje 300 zł. To jedna deklaracja i 300 zł więcej co miesiąc, bez zmiany umowy.</p>
  <p>Porównaj ofertę zlecenia z etatem po netto, a nie po brutto. Przy tej samej kwocie brutto zlecenie wygrywa dzięki kosztom 20 procent, ale nie daje płatnego urlopu ani okresu wypowiedzenia.</p>

  <section id="sources" class="page">
  <div class="wrap">
    <h2>Źródła</h2>
    <ul>
      <li>podatki.gov.pl, dochody z umowy zlecenia lub o dzieło: koszty 20 procent od przychodu pomniejszonego o składki społeczne, aktualizacja 3 grudnia 2026 — <a href="{zlecenie}" rel="nofollow noopener" target="_blank">podatki.gov.pl</a>.</li>
      <li>ZUS, finansowanie składek: emerytalna 9,76 procent, rentowa 1,5 procent, chorobowa 2,45 procent po stronie ubezpieczonego — <a href="{zus_skladki}" rel="nofollow noopener" target="_blank">zus.pl</a>.</li>
      <li>ZUS, składka na ubezpieczenie zdrowotne: 9 procent podstawy wymiaru — <a href="{zus_zdrow}" rel="nofollow noopener" target="_blank">zus.pl</a>.</li>
      <li>ZUS, umowy zlecenia i umowy o dzieło w ubezpieczeniach społecznych: student lub uczeń do 26 lat nie jest obejmowany ubezpieczeniami, a zlecenie dla własnego pracodawcy jest oskładkowane jak stosunek pracy — <a href="{zus_umowy}" rel="nofollow noopener" target="_blank">zus.pl</a>.</li>
      <li>podatki.gov.pl, PIT-2: 1/12 kwoty zmniejszającej, czyli 300 zł miesięcznie — <a href="{pit2}" rel="nofollow noopener" target="_blank">podatki.gov.pl</a>.</li>
      <li>podatki.gov.pl, stawki i limity: 12 procent do 120 000 zł i 32 procent od nadwyżki — <a href="{pit}" rel="nofollow noopener" target="_blank">podatki.gov.pl</a>.</li>
      <li>podatki.gov.pl, ulga dla młodych: limit 85 528 zł do 26. roku życia — <a href="{mlodzi}" rel="nofollow noopener" target="_blank">podatki.gov.pl</a>.</li>
    </ul>
    <p class="reviewed">Sprawdzone 12 grudnia 2026. Informacja ogólna, nie porada podatkowa.</p>
  </div>
  </section>
"""
MLODZI_ART = """
  <nav class="crumbs" aria-label="Ścieżka"><a href="{base}/">Strona główna</a> <span>/</span> <a href="{base}/countries/">Kraje</a> <span>/</span> <a href="{base}/pl/">Polska</a> <span>/</span> <span aria-current="page">Ulga dla młodych 2026</span></nav>
  <h1>Ulga dla młodych 2026: 85 528 zł bez PIT do 26 lat</h1>
  <div class="byline">Autor: <a href="{base}/author/mohamed-ahmed/">Mohamed Ahmed</a> &middot; Zaktualizowano <time datetime="2026-12-12">12 grudnia 2026</time> &middot; Sprawdzone wobec strony podatki.gov.pl o uldze dla młodych, aktualizacja 6 października 2026</div>
  <p class="lede">Do 26. urodzin nie płacisz podatku od przychodów z pracy. Limit zwolnienia to 85 528 zł rocznie, a składki społeczne i zdrowotna nadal schodzą z każdej wypłaty.</p>

  <h2>Kto korzysta z ulgi</h2>
  <p>Ulga obejmuje przychody uzyskane do ukończenia 26. roku życia, a jeśli kończysz 26 lat w trakcie roku, zwolnione są przychody do dnia urodzin włącznie. Przy urodzinach 15 czerwca zwolnienie działa do 15 czerwca, a wypłaty od 16 czerwca są już opodatkowane normalnie.</p>
  <p>Nie musisz składać żadnego wniosku ani mieć dokumentów, bo prawo wynika z twojego wieku i rodzaju przychodu. Płatnik stosuje ulgę z urzędu przy każdej wypłacie, chyba że sam poprosisz go o jej niestosowanie.</p>
  <p>Ulga działa niezależnie od liczby umów i liczby płatników. Jeśli w tym samym roku pracujesz na dwóch etatach, oba korzystają ze zwolnienia, ale limit 85 528 zł jest jeden na cały rok.</p>

  <h2>Co obejmuje zwolnienie</h2>
  <p>Lista jest krótka: praca na etacie, umowa zlecenia z firmą, praktyka absolwencka, staż uczniowski i zasiłek macierzyński. Przy zleceniu zwolnienie działa, gdy druga strona prowadzi działalność gospodarczą, wynajmuje nieruchomość albo jest przedsiębiorstwem w spadku.</p>
  <p>Umowa o dzieło nie jest na tej liście, więc jej przychody nie są zwolnione, nawet jeśli masz 22 lata. Działalność gospodarcza też nie jest objęta ulgą, a jeśli prowadzisz firmę i jednocześnie pracujesz na etacie, zwolnienie dotyczy tylko etatu.</p>
  <p>Przychody z zasiłku macierzyńskiego korzystają ze zwolnienia, ale tylko wtedy, gdy wypłaca je płatnik, na przykład pracodawca. Przy zasiłku wypłacanym bezpośrednio przez ZUS trzeba złożyć wniosek, bo ZUS nie stosuje ulgi automatycznie.</p>

  <h2>Limit 85 528 zł</h2>
  <p>Zwolnienie ma roczny limit 85 528 zł przychodu. To jedna kwota na wszystkie ulgi zerowe, więc jeśli korzystasz też z ulgi na powrót, ulgi dla rodzin 4+ albo ulgi dla pracujących seniorów, limit się sumuje, a nie mnoży.</p>
  <p>W przeliczeniu na miesiąc limit odpowiada pensji 7 127 zł. Do tej kwoty brutto nie zapłacisz podatku w ogóle, jeśli cały rok pracujesz w jednym miejscu i nie masz innych przychodów objętych ulgą.</p>
  <div class="tablewrap"><table data-stack>
    <caption>Źródło: limit 85 528 zł z podatki.gov.pl; przeliczenie miesięczne własne, limit podzielony przez 12.</caption>
    <thead><tr><th>Brutto miesięcznie</th><th>Przychód roczny</th><th>Czy mieści się w limicie</th></tr></thead>
    <tbody>
      <tr><td data-label="Brutto miesięcznie">5 000 zł</td><td data-label="Przychód roczny">60 000 zł</td><td data-label="Czy mieści się w limicie">Tak, cały rok</td></tr>
      <tr><td data-label="Brutto miesięcznie">6 000 zł</td><td data-label="Przychód roczny">72 000 zł</td><td data-label="Czy mieści się w limicie">Tak, cały rok</td></tr>
      <tr><td data-label="Brutto miesięcznie">7 127 zł</td><td data-label="Przychód roczny">85 524 zł</td><td data-label="Czy mieści się w limicie">Tak, na granicy</td></tr>
      <tr><td data-label="Brutto miesięcznie">8 000 zł</td><td data-label="Przychód roczny">96 000 zł</td><td data-label="Czy mieści się w limicie">Nie, nadwyżka 10 472 zł</td></tr>
    </tbody>
  </table></div>

  <h2>Co się dzieje z nadwyżką</h2>
  <p>Powyżej limitu nadwyżka jest opodatkowana według skali, czyli 12 procent do 120 000 zł dochodu i 32 procent od nadwyżki ponad ten próg. Koszty uzyskania stosujesz tylko do tej części przychodu, która podlega opodatkowaniu, a nie do całej kwoty.</p>
  <p>Do opodatkowanej części możesz natomiast użyć kwoty wolnej 30 000 zł, czyli kwoty zmniejszającej 3 600 zł rocznie. Dzięki temu podatek od nadwyżki zaczyna się dopiero po przekroczeniu tego progu, a nie od pierwszego złotego ponad limit ulgi.</p>

  <h2>Ile zostaje na rękę</h2>
  <p>Ulga znosi podatek, ale nie składki. Przy 6 000 zł brutto na etacie ZUS wynosi 823 zł, a zdrowotna 466 zł, więc netto to 4 711 zł i to jest kwota, którą dostajesz na konto.</p>
  <p>Bez ulgi to samo wynagrodzenie dałoby 4 420 zł, czyli o 291 zł mniej. Cała różnica to zaliczka na PIT, którą ulga zabiera z wypłaty, a nie dodatkowa składka ani dodatek od pracodawcy.</p>

  <h2>Rezygnacja i wyjątki</h2>
  <p>Jeśli chcesz, żeby zaliczki były liczone bez zwolnienia, złóż u płatnika pisemny wniosek o obliczanie zaliczek bez stosowania ulgi. Płatnik przestanie stosować ulgę najpóźniej od następnego miesiąca po otrzymaniu wniosku.</p>
  <p>Rezygnacja ma sens wtedy, gdy i tak przekroczysz limit w ciągu roku i wolisz płacić podatek równo co miesiąc niż dopłacać na koniec. W rozliczeniu rocznym wynik jest ten sam, różni się tylko moment płatności.</p>

  <h2>Pytania i odpowiedzi</h2>
  <p><strong>Ile wynosi limit ulgi dla młodych?</strong> 85 528 zł przychodu w roku podatkowym, wspólnie z ulgą na powrót, ulgą dla rodzin 4+ i ulgą dla pracujących seniorów.</p>
  <p><strong>Czy ulga zwalnia ze składek?</strong> Nie. ZUS i składka zdrowotna są potrącane normalnie, a ulga dotyczy tylko podatku dochodowego.</p>
  <p><strong>Czy obejmuje umowę o dzieło?</strong> Nie. Lista obejmuje etat, zlecenie z firmą, praktykę absolwencką, staż uczniowski i zasiłek macierzyński.</p>
  <p><strong>Co jeśli mam 26 lat w trakcie roku?</strong> Zwolnione są przychody do dnia 26. urodzin włącznie, a późniejsze wypłaty są opodatkowane normalnie.</p>
  <p><strong>Czy muszę składać PIT-2?</strong> Do samej ulgi nie. PIT-2 dotyczy kwoty zmniejszającej 300 zł i przydaje się dopiero po przekroczeniu limitu ulgi.</p>
  <p><strong>Czy ulga dotyczy pracy za granicą?</strong> Nie. Zwolnienie obejmuje przychody z tytułów wymienionych w ustawie, a dochody zagraniczne rozlicza się według innych zasad.</p>

  <h2>Co zrobić</h2>
  <p>Sprawdź na pasku, czy zaliczka na PIT wynosi zero. Jeśli nie, zapytaj kadry, czy ulga jest stosowana i czy twoje przychody mieszczą się w limicie 85 528 zł.</p>
  <p>Policz swój roczny przychód i porównaj go z limitem. Przy pensji powyżej 7 127 zł miesięcznie zaplanuj podatek na końcówkę roku, żeby dopłata nie była niespodzianką.</p>

  <section id="sources" class="page">
  <div class="wrap">
    <h2>Źródła</h2>
    <ul>
      <li>podatki.gov.pl, ulga dla młodych: wiek do 26 lat, limit 85 528 zł, lista przychodów objętych zwolnieniem, stosowanie przez płatnika z urzędu, wniosek o niestosowanie, aktualizacja 6 października 2026 — <a href="{mlodzi}" rel="nofollow noopener" target="_blank">podatki.gov.pl</a>.</li>
      <li>podatki.gov.pl, stawki i limity: 12 procent do 120 000 zł, 32 procent od nadwyżki, kwota zmniejszająca 3 600 zł — <a href="{pit}" rel="nofollow noopener" target="_blank">podatki.gov.pl</a>.</li>
      <li>podatki.gov.pl, PIT-2: 1/12 kwoty zmniejszającej, czyli 300 zł miesięcznie — <a href="{pit2}" rel="nofollow noopener" target="_blank">podatki.gov.pl</a>.</li>
      <li>ZUS, finansowanie składek: emerytalna 9,76 procent, rentowa 1,5 procent, chorobowa 2,45 procent — <a href="{zus_skladki}" rel="nofollow noopener" target="_blank">zus.pl</a>.</li>
      <li>ZUS, składka na ubezpieczenie zdrowotne: 9 procent podstawy wymiaru — <a href="{zus_zdrow}" rel="nofollow noopener" target="_blank">zus.pl</a>.</li>
    </ul>
    <p class="reviewed">Sprawdzone 12 grudnia 2026. Informacja ogólna, nie porada podatkowa.</p>
  </div>
  </section>
"""
ZLECENIE_URL = ("https://podatki.gov.pl/podatki-osobiste/pit/informacje-podstawowe/co-jest-opodatkowane/"
                "dochody-z-umowy-zlecenia-lub-o-dzielo")

PAGES = [
    ("pl/skladka-zdrowotna-2026", "Składka zdrowotna 2026: 9 procent od podstawy po ZUS",
     "Składka zdrowotna w 2026 roku: 9 procent podstawy po odjęciu ZUS, bez odliczenia od podatku. Ile zabiera z pensji 4 806, 6 000, 8 000, 10 000 i 15 000 zł brutto.",
     ZDROWOTNA),
    ("pl/kwota-wolna-od-podatku-2026", "Kwota wolna od podatku 2026: 30 000 zł i 300 zł miesięcznie",
     "Kwota wolna 30 000 zł w 2026 roku, kwota zmniejszająca 3 600 zł i 300 zł miesięcznie. Jak działa PIT-2, jak podzielić kwotę między płatników i ile to daje na pasku.",
     KWOTA),
    ("pl/minimalne-wynagrodzenie-2026-netto", "Minimalne wynagrodzenie 2026: 4 806 zł brutto i 3 606 zł netto",
     "Minimalne wynagrodzenie w 2026 roku: 4 806 zł brutto i 31,40 zł za godzinę. Ile zostaje netto, jak liczą się składki i co z minimum przy zleceniu i części etatu.",
     MINIMUM_ART),
    ("pl/umowa-zlecenie-netto-2026", "Umowa zlecenie 2026: ile netto, składki i koszty 20 procent",
     "Umowa zlecenie w 2026 roku: 13,71 procent ZUS, 9 procent zdrowotnej, koszty 20 procent i zaliczka na PIT. Ile netto z 6 000 zł, z PIT-2 i u studenta do 26 lat.",
     ZLECENIE),
    ("pl/ulga-dla-mlodych-2026", "Ulga dla młodych 2026: 85 528 zł bez PIT do 26 lat",
     "Ulga dla młodych w 2026 roku: 85 528 zł przychodu bez PIT do 26. urodzin. Co obejmuje, czego nie, co się dzieje z nadwyżką i jak wygląda wypłata bez podatku.",
     MLODZI_ART),
]


def head(title, desc, url):
    return """<!doctype html>
<html lang="pl">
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
<script type="application/ld+json">{{"@context": "https://schema.org", "@type": "Article", "headline": "{title}", "url": "{url}", "inLanguage": "pl", "author": {{"@type": "Person", "name": "Mohamed Ahmed"}}, "dateModified": "2026-12-12", "isPartOf": {{"@type": "WebSite", "name": "Paycheck Brief", "url": "https://paycheckbrief.github.io/"}}}}</script>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-9898064025317595" crossorigin="anonymous"></script>
<script data-goatcounter="https://paychecknerd.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
<script>(function(){{try{{var t=localStorage.getItem("pb-theme");if(t!=="dark"&&t!=="light"){{t="dark";}}document.documentElement.setAttribute("data-theme",t);}}catch(e){{document.documentElement.setAttribute("data-theme","light");}}}})();</script>
</head><body>
""".format(title=title, desc=desc, url=url)


def main():
    tpl = io.open(os.path.join(ROOT, "pl/index.html"), encoding="utf-8").read()
    header = tpl[tpl.index('<a class="skip"'):tpl.index('<main id="main">')]
    footer = tpl[tpl.index('<footer class="footer">'):]
    links = dict(base=BASE, pit=PIT, pit2=PIT2, kup=KUP, zdrow_odl=ZDROW_ODL, mlodzi=MLODZI,
                 zus_zdrow=ZUS_ZDROW, zus_baza=ZUS_BAZA, zus_skladki=ZUS_SKLADKI,
                 zus_limit=ZUS_LIMIT, zus_umowy=ZUS_UMOWY, minimum=MINIMUM, zlecenie=ZLECENIE_URL)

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
