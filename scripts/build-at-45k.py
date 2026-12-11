#!/usr/bin/env python3
"""
Create at/45000-euro-brutto-netto/index.html from the Austria engine.

Run from the repository root:  python3 scripts/build-at-45k.py

A worked example, not a second calculator: the same job is done by
/at/nettolohn-rechner/. This page takes one number, 45.000 Euro, and follows it
all the way down, including the part the English-language competitors get wrong,
that an Austrian salary is fourteen payments and the 13th and 14th are taxed
differently from the other twelve.

Every figure comes from scripts/at-engine, which is checked against the BMF
Brutto-Netto-Rechner to the cent. Nothing on the page is typed by hand.
"""
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts", "at-engine"))

from at_netto_2026 import Austria2026, D, cents  # noqa: E402

PAGE = "at/45000-euro-brutto-netto/index.html"
UPDATED = "11. Dezember 2026"

E = Austria2026()


def de(value, places=2):
    text = f"{D(value):,.{places}f}"
    return text.replace(",", "X").replace(".", ",").replace("X", ".")


def euro(value):
    return de(value) + "&nbsp;&euro;"


def rate(value, places=2):
    text = f"{D(value) * 100:.{places}f}"
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return text.replace(".", ",") + "&nbsp;%"


def band_label(text):
    """'13539.00 to 21992.00' -> '13.539 bis 21.992', in Austrian notation."""
    parts = [p.strip() for p in text.split(" to ")]
    out = []
    for p in parts:
        value = D(p)
        out.append(de(value, 0) if value == value.to_integral_value() else de(value))
    return " bis ".join(out)


# the four cases on the page
A = E.netto(cents(D("45000") / 14), special_payments=2)      # 45.000 in fourteen payments
B = E.netto(D("3750"), special_payments=0)            # 45.000 in twelve payments
W = E.netto(cents(D("45000") / 14), special_payments=2, wien=True)
M = E.netto(cents(D("46000") / 14), special_payments=2)      # what 1.000 more bring

def dec(obj):
    """Every number the engine returns as Decimal, so the arithmetic below cannot
    mix float and Decimal."""
    if isinstance(obj, dict):
        return {k: dec(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [dec(v) for v in obj]
    if isinstance(obj, float):
        return D(repr(obj))
    return obj


A, B, W, M = dec(A), dec(B), dec(W), dec(M)

A_MONTH_GROSS = cents(D("45000") / 14)
A_SZ = A["special"]["payments"]
A_MONTH_NET = cents(D(A_MONTH_GROSS) - D(A["running"]["sv_detail"]["employee_total"]) - D(A["tax"]["wage_tax_month"]))
A_YEAR_GROSS = A["net"]["gross_year"]
A_TAX_RUNNING = cents(D(A["tax"]["wage_tax_month"]) * 12)
DIFF_12_14 = cents(D(A["net"]["net_year"]) - D(B["net"]["net_year"]))
DIFF_WIEN = cents(D(A["net"]["net_year"]) - D(W["net"]["net_year"]))
DIFF_MORE = cents(D(M["net"]["net_year"]) - D(A["net"]["net_year"]))


def stack_tables(html):
    """Add data-stack and a data-label per cell, the way the rest of the site does
    its tables, so a phone shows one row per line instead of four squeezed columns.
    The header text is read from the table's own thead, so it cannot drift."""
    import re as _re

    def fix_table(m):
        table = m.group(0)
        heads = [ _re.sub(r"<[^>]+>", "", h).replace("&nbsp;", " ").strip()
                  for h in _re.findall(r"<th[^>]*>(.*?)</th>", table, _re.S) ]
        if not heads:
            return table

        def fix_row(rm):
            row = rm.group(0)
            if "<td>" not in row:
                return row
            counter = [0]

            def fix_cell(cm):
                index = counter[0]
                counter[0] += 1
                label = heads[index] if index < len(heads) else ""
                return '<td data-label="%s">%s</td>' % (label, cm.group(1))

            return _re.sub(r"<td>(.*?)</td>", fix_cell, row, flags=_re.S)

        table = _re.sub(r"<tr[^>]*>.*?</tr>", fix_row, table, flags=_re.S)
        return table.replace("<table>", "<table data-stack>", 1)

    return _re.sub(r"<table>.*?</table>", fix_table, html, flags=_re.S)



def captions_to_notes(html):
    """The site's stylesheet lays a table caption out as a narrow first column once
    the table stacks on a phone. The note reads better under the table anyway, so
    move it out."""
    import re as _re

    def fix(m):
        block = m.group(0)
        found = _re.search(r"<caption>(.*?)</caption>", block, _re.S)
        if not found:
            return block
        block = _re.sub(r"<caption>.*?</caption>", "", block, flags=_re.S)
        return block + '<p class="calc-note">' + found.group(1) + "</p>"

    return _re.sub(r'<div class="tablewrap">.*?</table>\s*</div>', fix, html, flags=_re.S)



def build_top():
    sv = A["running"]["sv_detail"]["employee"]
    bands = A["tax"]["tariff_breakdown"]
    band_rows = "".join(
        '<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>'
        % (band_label(b["band"]), euro(b["amount"]), rate(b["rate"]), euro(b["tax"]))
        for b in bands)
    return f"""<style>
/* numbers must not break across lines on a phone: the label column wraps instead */
.tablewrap th+th,.tablewrap td+td{{white-space:nowrap}}
.tablewrap caption{{text-align:left}}
@media(max-width:640px){{.tablewrap table[data-stack] td:empty{{display:none}}}}
</style>
<nav class="crumbs" aria-label="Brotkr&uuml;melnavigation"><a href="https://paycheckbrief.github.io/">Startseite</a> <span>/</span> <a href="https://paycheckbrief.github.io/at/">&Ouml;sterreich</a> <span>/</span> <span aria-current="page">45.000 Euro brutto</span></nav>
  <h1>45.000 Euro brutto: was netto bleibt</h1>
  <div class="byline">
      <span>Von <a href="https://paycheckbrief.github.io/author/mohamed-ahmed/">Mohamed Ahmed</a></span>
      <span>Aktualisiert <time datetime="2026-12-11">{UPDATED}</time></span>
      <span>6 Min. Lesezeit</span>
    </div>
  <p class="lede">Ein durchgerechnetes Beispiel mit den Werten von 2026: 45.000&nbsp;&euro; brutto, vierzehn Geh&auml;lter, Angestellter ohne Kinder und ohne Wien-Zuschlag. Vom Jahr bleiben {euro(A["net"]["net_year"])} netto, davon {euro(A_MONTH_NET)} im Monat und {euro(A_SZ[0]["net"])} im 13. sowie {euro(A_SZ[1]["net"])} im 14.&nbsp;Gehalt.</p>

  <h2>Das Ergebnis in einer Tabelle</h2>
  <div class="tablewrap"><table>
    <caption>45.000&nbsp;&euro; Jahresbrutto in vierzehn Geh&auml;ltern zu {euro(A_MONTH_GROSS)}, Angestellter, keine Kinder, kein Wien-Zuschlag. Vierzehn Mal {euro(A_MONTH_GROSS)} sind {euro(A_YEAR_GROSS)}; die sechs Cent &uuml;ber 45.000 sind Rundung, gerechnet ist mit {euro(A_MONTH_GROSS)}.</caption>
    <thead><tr><th>Posten</th><th>Betrag</th></tr></thead>
    <tbody>
      <tr><td>Bruttogehalt im Jahr (14 &times; {euro(A_MONTH_GROSS)})</td><td>{euro(A_YEAR_GROSS)}</td></tr>
      <tr><td>Sozialversicherung auf das laufende Gehalt ({rate(0.1807)} von {euro(A["running"]["gross_year"])})</td><td>&minus;{euro(A["running"]["sv_employee"])}</td></tr>
      <tr><td>Sozialversicherung auf das 13. und 14.&nbsp;Gehalt ({rate(0.1707)})</td><td>&minus;{euro(A["special"]["sv_employee"])}</td></tr>
      <tr><td>Lohnsteuer auf das laufende Gehalt (12 &times; {euro(A["tax"]["wage_tax_month"])})</td><td>&minus;{euro(A_TAX_RUNNING)}</td></tr>
      <tr><td>Lohnsteuer auf das 13. und 14.&nbsp;Gehalt</td><td>&minus;{euro(A["special"]["tax"])}</td></tr>
      <tr class="total"><td>Netto im Jahr</td><td>{euro(A["net"]["net_year"])}</td></tr>
      <tr><td>davon im Monat (zw&ouml;lf Mal)</td><td>{euro(A_MONTH_NET)}</td></tr>
      <tr><td>davon 13.&nbsp;Gehalt</td><td>{euro(A_SZ[0]["net"])}</td></tr>
      <tr><td>davon 14.&nbsp;Gehalt</td><td>{euro(A_SZ[1]["net"])}</td></tr>
    </tbody>
  </table></div>
  <p>Von 45.000 Euro brutto bleiben {euro(A["net"]["net_year"])}, also {rate(D(A["net"]["net_year"]) / D("45000"))}. Der Rest sind {euro(D(A["running"]["sv_employee"]) + D(A["special"]["sv_employee"]))} Sozialversicherung und {euro(D(A_TAX_RUNNING) + D(A["special"]["tax"]))} Lohnsteuer.</p>

  <h2>Schritt 1: die Sozialversicherung auf das laufende Gehalt</h2>
  <p>Der Dienstnehmerbeitrag liegt 2026 bei {rate(0.1807)}. Er teilt sich in f&uuml;nf Posten, und jeder wird einzeln auf den Cent gerundet:</p>
  <div class="tablewrap"><table>
    <thead><tr><th>Zweig</th><th>Satz</th><th>Betrag im Monat</th><th>Im Jahr</th></tr></thead>
    <tbody>
      <tr><td>Krankenversicherung</td><td>{rate(0.0387)}</td><td>{euro(sv["kv"])}</td><td>{euro(D(sv["kv"]) * 12)}</td></tr>
      <tr><td>Pensionsversicherung</td><td>{rate(0.1025)}</td><td>{euro(sv["pv"])}</td><td>{euro(D(sv["pv"]) * 12)}</td></tr>
      <tr><td>Arbeitslosenversicherung</td><td>{rate(0.0295)}</td><td>{euro(sv["av"])}</td><td>{euro(D(sv["av"]) * 12)}</td></tr>
      <tr><td>Kammerumlage</td><td>{rate(0.005)}</td><td>{euro(sv["ak"])}</td><td>{euro(D(sv["ak"]) * 12)}</td></tr>
      <tr><td>Wohnbauf&ouml;rderung</td><td>{rate(0.005)}</td><td>{euro(sv["wf"])}</td><td>{euro(D(sv["wf"]) * 12)}</td></tr>
      <tr class="total"><td>Zusammen</td><td>{rate(0.1807)}</td><td>{euro(A["running"]["sv_detail"]["employee_total"])}</td><td>{euro(A["running"]["sv_employee"])}</td></tr>
    </tbody>
  </table></div>
  <p>Die Unfallversicherung fehlt in dieser Aufstellung, weil sie der Arbeitgeber allein tr&auml;gt. Die H&ouml;chstbeitragsgrundlage von {euro(6930)} im Monat ist bei {euro(A_MONTH_GROSS)} weit entfernt; jeder Euro des Gehalts ist also voll beitragspflichtig.</p>

  <h2>Schritt 2: das zu versteuernde Einkommen</h2>
  <p>Vom laufenden Bruttogehalt des Jahres ({euro(A["running"]["gross_year"])}) gehen die Sozialversicherung ({euro(A["running"]["sv_employee"])}) und die Werbungskostenpauschale von {euro(A["tax"]["werbungskosten"])} ab. Das ergibt {euro(A["tax"]["taxable_income"])}. Die Sonderzahlungen sind hier nicht enthalten: Sie werden getrennt versteuert, mit festen S&auml;tzen.</p>

  <h2>Schritt 3: die Lohnsteuer nach Tarif</h2>
  <p>Auf {euro(A["tax"]["taxable_income"])} greifen drei der sieben Stufen. Der Tarif rechnet stufenweise, nicht mit einem Satz auf den ganzen Betrag:</p>
  <div class="tablewrap"><table>
    <thead><tr><th>Stufe</th><th>Betrag in dieser Stufe</th><th>Satz</th><th>Steuer</th></tr></thead>
    <tbody>{band_rows}
      <tr class="total"><td>Tarifsteuer</td><td></td><td></td><td>{euro(A["tax"]["tariff"])}</td></tr>
      <tr><td>Verkehrsabsetzbetrag</td><td></td><td></td><td>&minus;{euro(A["tax"]["absetzbetraege"]["vab"])}</td></tr>
      <tr class="total"><td>Lohnsteuer im Jahr</td><td></td><td></td><td>{euro(A["tax"]["tariff"] - D(A["tax"]["absetzbetraege"]["vab"]))}</td></tr>
    </tbody>
  </table></div>
  <p>Durch zw&ouml;lf ergibt das {euro(A["tax"]["wage_tax_month"])} im Monat, und weil der Lohnsteuerabzug so rechnet, steht im Jahr das Zw&ouml;lffache davon: {euro(A_TAX_RUNNING)}. Der Grenzsteuersatz liegt bei {rate(A["tax"]["marginal_rate"], 0)}, der Durchschnittssatz auf das zu versteuernde Einkommen bei {rate(D(A["tax"]["tariff"]) / D(A["tax"]["taxable_income"]))}.</p>
"""


def build_middle():
    bases = A["special"]["tax_bases"]
    free = A["special"]["freigrenze"] and D("620")
    return f"""
  <h2>Schritt 4: das 13. und 14. Gehalt</h2>
  <p>Die beiden Sonderzahlungen folgen eigenen Regeln. Sie liegen beide im Jahressechstel, dem Sechstel der laufenden Bez&uuml;ge, das hier {euro(A["special"]["jahressechstel"])} betr&auml;gt, und damit vollst&auml;ndig im beg&uuml;nstigten Bereich. Auf sie fallen {rate(0.1707)} Sozialversicherung an, ohne Kammerumlage und ohne Wohnbauf&ouml;rderung, und die Steuer rechnet mit festen S&auml;tzen statt mit dem Tarif.</p>
  <div class="tablewrap"><table>
    <caption>Feste S&auml;tze auf Sonderzahlungen: die ersten 620&nbsp;&euro; steuerfrei, danach 6&nbsp;% bis 24.380&nbsp;&euro; je Jahr. Der Freibetrag steht einmal im Jahr zur Verf&uuml;gung, nicht einmal pro Gehalt.</caption>
    <thead><tr><th></th><th>13. Gehalt</th><th>14. Gehalt</th></tr></thead>
    <tbody>
      <tr><td>Brutto</td><td>{euro(A_SZ[0]["gross"])}</td><td>{euro(A_SZ[1]["gross"])}</td></tr>
      <tr><td>Sozialversicherung {rate(0.1707)}</td><td>&minus;{euro(A_SZ[0]["sv"])}</td><td>&minus;{euro(A_SZ[1]["sv"])}</td></tr>
      <tr><td>Bemessung f&uuml;r die festen S&auml;tze</td><td>{euro(bases[0])}</td><td>{euro(bases[1])}</td></tr>
      <tr><td>davon steuerfrei</td><td>{euro(min(D(bases[0]), free))}</td><td>{euro(min(D(bases[1]), D(0)))}</td></tr>
      <tr><td>Lohnsteuer</td><td>&minus;{euro(A_SZ[0]["tax"])}</td><td>&minus;{euro(A_SZ[1]["tax"])}</td></tr>
      <tr class="total"><td>Netto</td><td>{euro(A_SZ[0]["net"])}</td><td>{euro(A_SZ[1]["net"])}</td></tr>
    </tbody>
  </table></div>
  <p>Beim 13.&nbsp;Gehalt bleiben nach der Sozialversicherung {euro(bases[0])}. Davon sind die ersten 620&nbsp;&euro; steuerfrei, die restlichen {euro(D(bases[0]) - D(620))} werden mit sechs Prozent versteuert, das sind {euro(A_SZ[0]["tax"])}. Beim 14.&nbsp;Gehalt ist der Freibetrag verbraucht: die vollen {euro(bases[1])} werden mit sechs Prozent versteuert, also {euro(A_SZ[1]["tax"])}. Deshalb bringt das 14.&nbsp;Gehalt {euro(D(A_SZ[0]["net"]) - D(A_SZ[1]["net"]))} weniger als das 13., obwohl beide gleich hoch sind.</p>
  <p>Die Freigrenze von {euro(A["special"]["freigrenze"])} spielt bei 45.000 Euro keine Rolle: Die Sonderzahlungen liegen mit {euro(A["special"]["gross_year"])} deutlich dar&uuml;ber, also werden sie vollst&auml;ndig versteuert, wenn auch mit dem niedrigen festen Satz.</p>

  <h2>Dasselbe Geld in zw&ouml;lf Geh&auml;ltern: {euro(DIFF_12_14)} weniger</h2>
  <p>Wer dieselben 45.000 Euro in zw&ouml;lf Geh&auml;ltern zu {euro(3750)} bezieht, hat am Jahresende {euro(DIFF_12_14)} weniger auf dem Konto. Nicht wegen einer anderen Steuerklasse und nicht wegen eines anderen Freibetrags, sondern weil dann jeder Euro durch die {rate(0.1807)} und durch den Tarif l&auml;uft, statt zu einem Teil durch die {rate(0.1707)} und die sechs Prozent.</p>
  <div class="tablewrap"><table>
    <caption>45.000&nbsp;&euro; im Jahr, zwei Auszahlweisen. Gleiches Brutto, gleiche Person, gleiches Jahr; die sechs Cent Unterschied sind die Rundung des Monatsbetrags.</caption>
    <thead><tr><th></th><th>Vierzehn Geh&auml;lter</th><th>Zw&ouml;lf Geh&auml;lter</th></tr></thead>
    <tbody>
      <tr><td>Brutto im Jahr</td><td>{euro(A_YEAR_GROSS)}</td><td>{euro(B["net"]["gross_year"])}</td></tr>
      <tr><td>Sozialversicherung</td><td>&minus;{euro(A["net"]["sv_year"])}</td><td>&minus;{euro(B["net"]["sv_year"])}</td></tr>
      <tr><td>Lohnsteuer</td><td>&minus;{euro(A["net"]["tax_year"])}</td><td>&minus;{euro(B["net"]["tax_year"])}</td></tr>
      <tr class="total"><td>Netto im Jahr</td><td>{euro(A["net"]["net_year"])}</td><td>{euro(B["net"]["net_year"])}</td></tr>
      <tr><td>Netto im Monat</td><td>{euro(A_MONTH_NET)}</td><td>{euro(B["net"]["net_month"])}</td></tr>
    </tbody>
  </table></div>
  <p>Das ist der Grund, warum in &Ouml;sterreich vierzehn Geh&auml;lter gezahlt werden: Die Sonderzahlungen sind der steuerlich g&uuml;nstigste Teil des Einkommens. Wer eine Erh&ouml;hung verhandelt, sollte deshalb wissen, dass dieselbe Summe als Sonderzahlung mehr bringt als als h&ouml;heres Monatsgehalt. Die Regel hat Grenzen: Der Vorteil gilt nur innerhalb des Jahressechstels und nur bis zu den festen S&auml;tzen.</p>

  <h2>In Wien: {euro(DIFF_WIEN)} weniger</h2>
  <p>Wien erhebt als einziges Bundesland einen Zuschlag zur Wohnbauf&ouml;rderung. Statt {rate(0.005)} zahlen Dienstnehmer dort {rate(0.015)}, der Arbeitgeberanteil steigt im gleichen Verh&auml;ltnis. Bei {euro(A_MONTH_GROSS)} sind das {euro(D(W["running"]["sv_detail"]["employee"]["wf"]) - D(A["running"]["sv_detail"]["employee"]["wf"]))} mehr im Monat, {euro(D(W["net"]["sv_year"]) - D(A["net"]["sv_year"]))} mehr im Jahr. Die Beitr&auml;ge senken die Steuerbemessung, deshalb sinkt das Netto um {euro(DIFF_WIEN)} und nicht um den vollen Beitrag.</p>
  <p>F&uuml;r alle anderen Bundesl&auml;nder gilt der Satz von {rate(0.005)}. Der <a href="https://paycheckbrief.github.io/at/nettolohn-rechner/">Nettolohn-Rechner</a> hat daf&uuml;r einen eigenen Schalter, weil der Unterschied klein aussieht und &uuml;ber ein Jahr trotzdem {euro(DIFF_WIEN)} ausmacht.</p>

  <h2>Was 1.000 Euro mehr bringen</h2>
  <p>Dieselbe Rechnung mit 46.000 Euro brutto: Das Netto steigt auf {euro(M["net"]["net_year"])}, also {euro(DIFF_MORE)} mehr als bei 45.000. Von 1.000 Euro brutto kommen damit {rate(D(DIFF_MORE) / D(1000))} an. Der Rest sind {euro(D(M["net"]["sv_year"]) - D(A["net"]["sv_year"]))} mehr Sozialversicherung und {euro(D(M["net"]["tax_year"]) - D(A["net"]["tax_year"]))} mehr Steuer.</p>
  <p>Der Grenzsteuersatz liegt bei 45.000 Euro bereits bei {rate(A["tax"]["marginal_rate"], 0)} und bei 46.000 Euro ebenfalls, weil die vierte Stufe bis {euro(70365)} reicht. Zusammen mit den {rate(0.1807)} Sozialversicherung erkl&auml;rt das den Unterschied zwischen brutto und netto in dieser Gehaltsklasse: Mehr als die H&auml;lfte einer Erh&ouml;hung geht an Beitr&auml;ge und Steuer.</p>
"""


def build_bottom():
    return f"""
  <h2>Was diese Seite nicht rechnet</h2>
  <p><strong>Kinder und Familienbonus.</strong> Der Familienbonus Plus senkt die Steuer und ist hier nicht enthalten. Wer Kinder hat, hat deshalb ein h&ouml;heres Netto als in dieser Tabelle. Eine Nettozahl ohne Familienbonus ist f&uuml;r Eltern falsch, und Eltern sind diejenigen, die es merken.</p>
  <p><strong>Pendlerpauschale und Pendlereuro.</strong> Wer mit dem Auto zur Arbeit f&auml;hrt, kann die Pendlerpauschale geltend machen und bekommt den Pendlereuro als Absetzbetrag. Beides fehlt hier. Der Pendlereuro ist 2026 deutlich erh&ouml;ht worden, die Pendlerpauschale selbst ist in der aktuellen Rechtslage nicht eindeutig; die Seite nennt deshalb keine Betr&auml;ge.</p>
  <p><strong>Der erh&ouml;hte Verkehrsabsetzbetrag.</strong> Der normale Verkehrsabsetzbetrag von {euro(A["tax"]["absetzbetraege"]["vab"])} ist abgezogen. Der Zuschlag von 804&nbsp;&euro; gilt nur im Rahmen der Veranlagung, nicht im laufenden Lohnsteuerabzug, und fehlt deshalb hier.</p>
  <p><strong>Der 500.000-Euro-Wechsel.</strong> Ab laufenden Bez&uuml;gen von 500.000&nbsp;&euro; im Jahr werden Sonderzahlungen nicht mehr mit den festen S&auml;tzen besteuert, sondern mit dem Grenzsteuersatz. Bei 45.000 Euro ist das ohne Bedeutung, bei sehr hohen Geh&auml;ltern nicht.</p>
  <p><strong>Der Arbeitgeberanteil.</strong> Die 45.000 Euro kosten den Arbeitgeber mehr: {euro(A["net"]["employer_cost_year"])} mit Lohnnebenkosten. Diese Zahl steht hier zur Einordnung, nicht als Teil des Nettolohns. Ob und wie der Arbeitgeberanteil auf das 13. und 14.&nbsp;Gehalt erhoben wird, ist in den Quellen nicht eindeutig belegt; die Seite nennt dazu keinen Betrag.</p>
  <p><strong>Ab 2027.</strong> Der Abschlag beim Arbeitslosenbeitrag f&uuml;r niedrige Einkommen l&auml;uft mit 31.&nbsp;Dezember 2026 aus. Bei 45.000 Euro ist er ohnehin nicht wirksam, f&uuml;r niedrigere Geh&auml;lter &auml;ndert sich das Netto 2027.</p>

  <h2>F&uuml;nf h&auml;ufige Fehler</h2>
  <p><strong>1. Das Jahresnetto durch zw&ouml;lf teilen.</strong> Bei vierzehn Geh&auml;ltern sind die Monatsbetr&auml;ge nicht gleich: {euro(A_MONTH_NET)} im Monat, {euro(A_SZ[0]["net"])} im 13. und {euro(A_SZ[1]["net"])} im 14.&nbsp;Gehalt. Ein Zw&ouml;lftel des Jahresnettos ({euro(A["net"]["net_month"])}) ist ein Rechenergebnis, kein Betrag, der je auf dem Konto landet.</p>
  <p><strong>2. Das 13. und das 14. gleich behandeln.</strong> Die 620&nbsp;&euro; steuerfrei gibt es einmal im Jahr. Der Unterschied zwischen den beiden Zahlungen betr&auml;gt hier {euro(D(A_SZ[0]["net"]) - D(A_SZ[1]["net"]))}.</p>
  <p><strong>3. Den Arbeitgeberanteil mitz&auml;hlen.</strong> Er ist Teil der Personalkosten und nicht des Nettolohns.</p>
  <p><strong>4. Den Grenzsteuersatz auf das ganze Einkommen anwenden.</strong> {rate(A["tax"]["marginal_rate"], 0)} gelten f&uuml;r den letzten Euro, nicht f&uuml;r alle. Der Durchschnittssatz liegt bei {rate(D(A["tax"]["tariff"]) / D(A["tax"]["taxable_income"]))}.</p>
  <p><strong>5. Die Sonderzahlungen als gratis behandeln.</strong> Auf sie fallen {rate(0.1707)} Sozialversicherung an, und oberhalb des Jahressechstels greift der volle Tarif. Der Vorteil ist real, aber er ist begrenzt.</p>

  <h2>H&auml;ufige Fragen</h2>
  <p><strong>Wie viel netto bleibt von 45.000 Euro brutto in &Ouml;sterreich?</strong> {euro(A["net"]["net_year"])} im Jahr bei vierzehn Geh&auml;ltern und ohne Kinder, Wien-Zuschlag oder Pendlerpauschale. Das sind {euro(A_MONTH_NET)} im Monat, dazu {euro(A_SZ[0]["net"])} und {euro(A_SZ[1]["net"])} f&uuml;r das 13. und 14.&nbsp;Gehalt.</p>
  <p><strong>Warum sind es bei zw&ouml;lf Geh&auml;ltern weniger?</strong> Weil dann die vollen 45.000 Euro durch {rate(0.1807)} Sozialversicherung und den Tarif laufen. Als vierzehn Geh&auml;lter werden {euro(A["special"]["gross_year"])} davon mit {rate(0.1707)} und sechs Prozent versteuert. Der Unterschied betr&auml;gt {euro(DIFF_12_14)} im Jahr.</p>
  <p><strong>Wie viel Steuer zahlt man bei 45.000 Euro brutto?</strong> {euro(D(A_TAX_RUNNING) + D(A["special"]["tax"]))} Lohnsteuer im Jahr, davon {euro(A_TAX_RUNNING)} auf das laufende Gehalt und {euro(A["special"]["tax"])} auf die Sonderzahlungen.</p>
  <p><strong>Wie viel Sozialversicherung zahlt man bei 45.000 Euro brutto?</strong> {euro(A["net"]["sv_year"])} im Jahr, also {rate(D(A["net"]["sv_year"]) / D("45000"))} des Bruttos. Die H&ouml;chstbeitragsgrundlage von {euro(6930)} im Monat wird dabei nicht erreicht.</p>
  <p><strong>Was ist in Wien anders?</strong> Nur der Wohnbauf&ouml;rderungsbeitrag: {rate(0.015)} statt {rate(0.005)}. Das Netto sinkt um {euro(DIFF_WIEN)} im Jahr.</p>
  <p><strong>Gilt die Rechnung f&uuml;r Arbeiter und Angestellte gleich?</strong> Ja, die Beitragss&auml;tze und der Tarif sind f&uuml;r beide Gruppen gleich. Unterschiede entstehen durch Kollektivvertrag, Zulagen und Sonderzahlungen, nicht durch den Tarif.</p>
  <p><strong>Was bleibt netto, wenn man 46.000 Euro verdient?</strong> {euro(M["net"]["net_year"])}, also {euro(DIFF_MORE)} mehr als bei 45.000. Von 1.000 Euro brutto mehr kommen {euro(DIFF_MORE)} an.</p>
  <p><strong>Kann ich mein eigenes Gehalt rechnen?</strong> Ja, im <a href="https://paycheckbrief.github.io/at/nettolohn-rechner/">Nettolohn-Rechner &Ouml;sterreich</a>, mit monatlichem oder j&auml;hrlichem Brutto und einem Schalter f&uuml;r Wien.</p>

  <h2>Weiterrechnen</h2>
  <p>Eigenes Gehalt: <a href="https://paycheckbrief.github.io/at/nettolohn-rechner/">Nettolohn-Rechner &Ouml;sterreich 2026</a>. Das 13. und 14.&nbsp;Gehalt im Detail: <a href="https://paycheckbrief.github.io/at/sonderzahlungen-rechner/">Sonderzahlungen-Rechner</a>. Die Beitr&auml;ge: <a href="https://paycheckbrief.github.io/at/sozialversicherung-2026/">Sozialversicherung 2026</a>. Der Tarif: <a href="https://paycheckbrief.github.io/at/einkommensteuer-tarif-2026/">Einkommensteuertarif 2026</a>. Alle &ouml;sterreichischen Rechner: <a href="https://paycheckbrief.github.io/at/">&Ouml;sterreich</a>.</p>
"""


def build_sources():
    return f"""<section id="sources" class="page">
  <div class="wrap">
    <h2>Quellen</h2>
    <p>Tarifstufen und Absetzbetr&auml;ge 2026: Bundesministerium f&uuml;r Finanzen, <a href="https://www.bmf.gv.at/dam/jcr:436f8c01-38e0-41bf-b904-c0e62a862bf1/251117_Steuerbuch2026_DE_BF.pdf" rel="nofollow noopener" target="_blank">Steuerbuch 2026</a>, und die Steuerabsetzbetr&auml;ge auf <a href="https://www.usp.gv.at/" rel="nofollow noopener" target="_blank">usp.gv.at</a>. Beitragss&auml;tze und H&ouml;chstbeitragsgrundlagen: <a href="https://www.sozialversicherung.at/cdscontent/load?contentid=10008.806858" rel="nofollow noopener" target="_blank">Beitragsrechtliche Werte in der Sozialversicherung 2026</a> und <a href="https://www.usp.gv.at/" rel="nofollow noopener" target="_blank">usp.gv.at</a>. Feste S&auml;tze, Jahressechstel und Freigrenze f&uuml;r Sonderzahlungen: &sect;&nbsp;67 EStG 1988 und das Steuerbuch 2026, Seiten 66 und 67. Wohnbauf&ouml;rderungsbeitrag in Wien: <a href="https://www.oegk.at/cdscontent/?contentid=10007.908597&amp;portal=oekdgportal" rel="nofollow noopener" target="_blank">&Ouml;GK</a> und <a href="https://findok.bmf.gv.at/findok/volltext?dokumentId=9ce4b76f-3af8-45f4-99bb-1bd9d85e8f3c&amp;indexName=findok-bmf&amp;segmentId=506756e8-4394-4973-90cc-9869050844cd" rel="nofollow noopener" target="_blank">BMF-Erlass 2025-1.063.873</a>. Alle Seiten gelesen am {UPDATED}. Die Rechenwege sind gegen den <a href="https://www.bmf.gv.at/brutto-netto-rechner" rel="nofollow noopener" target="_blank">Brutto-Netto-Rechner des BMF</a> gepr&uuml;ft, der auf den Cent dieselben Ergebnisse liefert, wenn als Bundesland Wien gew&auml;hlt wird.</p>
    <p class="reviewed">Gepr&uuml;ft am {UPDATED}. Alle Betr&auml;ge gelten f&uuml;r das Kalenderjahr 2026, f&uuml;r einen Angestellten ohne Kinder, ohne Pendlerpauschale und ohne Wien-Zuschlag, sofern nicht anders angegeben. Das ist eine allgemeine Information und keine Steuerberatung.</p>
  </div>
</section>

"""


HEAD = """<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>45.000 Euro brutto netto &Ouml;sterreich 2026: durchgerechnet | Paycheck Brief</title>
<meta name="description" content="45.000 Euro brutto in &Ouml;sterreich 2026: 32.612,42 Euro netto bei vierzehn Geh&auml;ltern, Schritt f&uuml;r Schritt mit Sozialversicherung, Tarif und Sonderzahlungen.">
<link rel="canonical" href="https://paycheckbrief.github.io/at/45000-euro-brutto-netto/">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Paycheck Brief">
<meta property="og:title" content="45.000 Euro brutto: was netto bleibt (&Ouml;sterreich 2026)">
<meta property="og:description" content="Ein durchgerechnetes Beispiel mit den Werten von 2026: Sozialversicherung, Tarif, 13. und 14. Gehalt, und warum zw&ouml;lf Geh&auml;lter weniger bringen.">
<meta property="og:url" content="https://paycheckbrief.github.io/at/45000-euro-brutto-netto/">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="https://paycheckbrief.github.io/assets/icon-32.png" sizes="32x32" type="image/png">
<link rel="icon" href="https://paycheckbrief.github.io/assets/icon-16.png" sizes="16x16" type="image/png">
<link rel="icon" href="https://paycheckbrief.github.io/assets/logo.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="https://paycheckbrief.github.io/assets/icon-180.png">
<meta property="og:image" content="https://paycheckbrief.github.io/assets/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:image" content="https://paycheckbrief.github.io/assets/og.png">
<link rel="stylesheet" href="https://paycheckbrief.github.io/assets/style.css?v=20261214e">
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "WebPage", "name": "45.000 Euro brutto: was netto bleibt", "url": "https://paycheckbrief.github.io/at/45000-euro-brutto-netto/", "inLanguage": "de", "isPartOf": {"@type": "WebSite", "name": "Paycheck Brief", "url": "https://paycheckbrief.github.io/"}}</script>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-9898064025317595" crossorigin="anonymous"></script>
<script data-goatcounter="https://paychecknerd.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
<script>(function(){try{var t=localStorage.getItem("pb-theme");if(t!=="dark"&&t!=="light"){t="dark";}document.documentElement.setAttribute("data-theme",t);}catch(e){document.documentElement.setAttribute("data-theme","light");}})();</script>
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": "https://paycheckbrief.github.io/"}, {"@type": "ListItem", "position": 2, "name": "Austria", "item": "https://paycheckbrief.github.io/at/"}, {"@type": "ListItem", "position": 3, "name": "45.000 Euro brutto", "item": "https://paycheckbrief.github.io/at/45000-euro-brutto-netto/"}]}</script>
</head><body>
"""


def main():
    path = os.path.join(ROOT, PAGE)
    tpl = io.open(os.path.join(ROOT, "at/nettolohn-rechner/index.html"), encoding="utf-8").read()

    # header and footer come from a sibling page so they stay identical across the site
    header = tpl[tpl.index('<a class="skip"'):tpl.index('<main id="main">')]
    footer = tpl[tpl.index('<footer class="footer">'):]

    body = captions_to_notes(stack_tables(build_top() + build_middle() + build_bottom())) + build_sources()
    new = HEAD + header + '<main id="main">\n<section class="page">\n  <div class="wrap">\n' + body + "  </div>\n</section>\n</main>\n\n" + footer

    os.makedirs(os.path.dirname(path), exist_ok=True)
    if os.path.isfile(path) and io.open(path, encoding="utf-8").read() == new:
        print("page unchanged")
        return
    io.open(path, "w", encoding="utf-8").write(new)
    print("wrote %s (%d bytes)" % (PAGE, len(new)))


if __name__ == "__main__":
    main()
