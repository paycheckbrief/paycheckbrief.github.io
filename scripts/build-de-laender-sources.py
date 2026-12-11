#!/usr/bin/env python3
"""Give each Bundesland page its own state's document, not another state's.

Run from the repository root:  python3 scripts/build-de-laender-sources.py

Every one of the sixteen state pages carried the same block, including Hamburg's
service page on the Bavaria page and Baden-Wurttemberg's Kirchensteuerbeschluss
everywhere. The federal documents apply to all sixteen and stay; the state-specific
line becomes that state's own finance ministry, or an honest sentence where no
state document could be verified.
"""
import io
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join(ROOT, "de/bundeslaender")

OWN = {
    "baden-wuerttemberg": ("Ministerium f&uuml;r Finanzen Baden-W&uuml;rttemberg, Finanz&auml;mter", "https://fm.baden-wuerttemberg.de/de/steuern/steuerverwaltung/finanzaemter"),
    "bayern": ("Bayerisches Staatsministerium der Finanzen und f&uuml;r Heimat", "https://www.stmfh.bayern.de/"),
    "berlin": ("Senatsverwaltung f&uuml;r Finanzen Berlin, Steuern", "https://www.berlin.de/sen/finanzen/steuern/"),
    "brandenburg": ("Ministerium der Finanzen und f&uuml;r Europa des Landes Brandenburg", "https://mdfe.brandenburg.de/"),
    "bremen": ("Der Senator f&uuml;r Finanzen Bremen", "https://www.finanzen.bremen.de/"),
    "hamburg": ("Freie und Hansestadt Hamburg, Beh&ouml;rdenservice Kirchensteuer", "https://www.hamburg.de/service/info/11364180/"),
    "hessen": ("Verwaltungsportal Hessen, Kirchensteuer Festsetzung", "https://verwaltungsportal.hessen.de/leistung?leistung_id=L100001_9018800"),
    "mecklenburg-vorpommern": ("Finanzministerium Mecklenburg-Vorpommern", "https://www.regierung-mv.de/Landesregierung/fm/"),
    "niedersachsen": ("Nieders&auml;chsisches Finanzministerium", "https://www.mf.niedersachsen.de/"),
    "nordrhein-westfalen": ("Finanzverwaltung des Landes Nordrhein-Westfalen", "https://www.finanzverwaltung.nrw.de/"),
    "rheinland-pfalz": ("Ministerium der Finanzen Rheinland-Pfalz", "https://fm.rlp.de/"),
    "saarland": ("Serviceportal Saarland, Kirchensteuer Festsetzung", "https://service.saarland.de/detail?areaId=&pstCatId=100048524&pstGroupId=&pstId=100071915"),
    "sachsen": ("Steuerverwaltung Sachsen, Kirchensteuer", "https://www.steuern.sachsen.de/kirchensteuer-4004.html"),
    "sachsen-anhalt": ("Ministerium der Finanzen des Landes Sachsen-Anhalt", "https://mf.sachsen-anhalt.de/"),
    "schleswig-holstein": ("Finanz&auml;mter Schleswig-Holstein", "https://www.schleswig-holstein.de/DE/landesregierung/ministerien-behoerden/FinanzaemterSH"),
    "thueringen": ("Th&uuml;ringer Finanz&auml;mter, Kirchensteuer", "https://finanzamt.thueringen.de/service/aktuell/kist"),
}
NAME = {
    "baden-wuerttemberg": "Baden-Wurttemberg", "bayern": "Bayern", "berlin": "Berlin",
    "brandenburg": "Brandenburg", "bremen": "Bremen", "hamburg": "Hamburg", "hessen": "Hessen",
    "mecklenburg-vorpommern": "Mecklenburg-Vorpommern", "niedersachsen": "Niedersachsen",
    "nordrhein-westfalen": "Nordrhein-Westfalen", "rheinland-pfalz": "Rheinland-Pfalz",
    "saarland": "Saarland", "sachsen": "Sachsen", "sachsen-anhalt": "Sachsen-Anhalt",
    "schleswig-holstein": "Schleswig-Holstein", "thueringen": "Thuringen",
}
FEDERAL = ("bmg.bund.de", "bundesgesundheitsministerium.de", "bmas.de", "gesetze-im-internet.de",
           "bundesfinanzministerium.de", "bzst.de")


def main():
    changed = 0
    for slug, land in NAME.items():
        path = os.path.join(BASE, slug, "index.html")
        if not os.path.isfile(path):
            continue
        html = io.open(path, encoding="utf-8").read()
        m = re.search(r'(<h2 id="sources">Quellen</h2>\s*<ul>)(.*?)(</ul>)', html, re.S)
        if not m:
            print("no Quellen block on", slug)
            continue
        items = re.findall(r"<li>.*?</li>", m.group(2), re.S)
        keep = [li for li in items if any(d in li for d in FEDERAL)]
        if slug in OWN:
            label, url = OWN[slug]
            own = ('<li>%s: die Landesfinanzverwaltung, deren Angaben zu Kirchensteuer und Steuersatz auf dieser Seite gelten &mdash; '
                   '<a href="%s" rel="nofollow" target="_blank">%s</a></li>' % (label, url, url.split("//")[1].split("/")[0]))
        else:
            own = ('<li>Fur %s konnte keine eigene Veroffentlichung der Landesfinanzverwaltung zu diesem Satz gepruft werden. '
                   'Der Kirchensteuersatz dieses Landes stammt aus dem Kirchensteuerbeschluss des Landes und ist hier bewusst nicht durch die Quelle eines anderen Bundeslandes ersetzt.</li>' % land)
        new_ul = m.group(1) + own + "".join(keep) + m.group(3)
        html = html[:m.start()] + new_ul + html[m.end():]
        io.open(path, "w", encoding="utf-8").write(html)
        changed += 1
    print("state source blocks rebuilt: %d pages, %d with their own document, %d honest about having none"
          % (changed, len(OWN), changed - len(OWN)))


if __name__ == "__main__":
    main()
