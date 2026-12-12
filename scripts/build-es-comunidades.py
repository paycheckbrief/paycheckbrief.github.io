#!/usr/bin/env python3
"""The fifteen common-regime regional income tax scales, and the pages for them.

Run from the repository root:  python3 scripts/build-es-comunidades.py

Every figure comes from one official document: Ministerio de Hacienda,
"Tributación Autonómica. Medidas 2026. Capítulo IV", updated 23 September 2026,
which transcribes each community's scale and the article it comes from. The
scale is stored as the upper bound of each band and the rate that applies
inside it; the cumulative quota is computed here, so a page can never print a
quota that disagrees with its own table.

Navarra and the Basque Country are not here: they have foral regimes with their
own income tax, and the hub page says so instead of inventing a scale for them.
"""
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://paycheckbrief.github.io"
UPDATED = "12 December 2026"
DOC = "https://www.hacienda.gob.es/sgfal/financiacionterritorial/autonomica/capitulo-iv-tributacion-autonomica-2026.pdf"

# The state scale, art. 63 Ley 35/2006, for the combined marginal rate.
STATE = [(12450, 9.50), (20200, 12.00), (35200, 15.00), (60000, 18.50), (300000, 22.50), (None, 24.50)]

# name, slug, law reference, minimum, bands (upper bound, rate), what changed in 2026
CCAA = [
    ("Andalucía", "andalucia", "art. 23 de la Ley 5/2021, en la redacción del Decreto-ley 7/2022", 5550,
     [(13000, 9.50), (21100, 12.00), (35200, 15.00), (60000, 18.50), (None, 22.50)], "repite la escala de 2025"),
    ("Aragón", "aragon", "art. 110-1 del texto refundido aprobado por el Decreto Legislativo 1/2005, en la redacción del art. 64 de la Ley 17/2023", 5550,
     [(13072.50, 9.50), (21210, 12.00), (36960, 15.00), (52500, 18.50), (60000, 20.50), (80000, 23.00), (90000, 24.00), (130000, 25.00), (None, 25.50)], "repite la escala de 2025"),
    ("Principado de Asturias", "asturias", "art. 2 del texto refundido aprobado por el Decreto Legislativo 2/2014, en la redacción de la Ley 3/2025", 6105,
     [(12450, 9.00), (17707.20, 12.00), (33007.20, 14.00), (53407.20, 19.20), (70000, 21.50), (90000, 22.50), (175000, 25.00), (None, 26.00)], "repite la escala de 2025"),
    ("Illes Balears", "illes-balears", "art. 1 del texto refundido aprobado por el Decreto Legislativo 1/2014, en la redacción de la Ley 12/2023", 5956.65,
     [(10000, 9.00), (18000, 11.25), (30000, 14.25), (48000, 17.50), (70000, 19.00), (90000, 21.75), (120000, 22.75), (175000, 23.75), (None, 24.75)], "repite la escala de 2025"),
    ("Canarias", "canarias", "art. 1 del texto refundido aprobado por el Decreto Legislativo 1/2009, en la redacción de la Ley 9/2025", 5606,
     [(13748, 9.00), (19422, 11.50), (35924, 14.00), (57566, 18.50), (93268, 23.50), (123745, 25.00), (None, 26.00)], "repite la escala de 2025"),
    ("Cantabria", "cantabria", "art. 1 del texto refundido aprobado por el Decreto Legislativo 62/2008, en la redacción de la Ley 3/2023", 5550,
     [(13000, 8.50), (21000, 11.00), (35200, 14.50), (60000, 18.00), (90000, 22.50), (None, 24.50)], "repite la escala de 2025"),
    ("Castilla-La Mancha", "castilla-la-mancha", "art. 13 bis de la Ley 8/2013, introducido por la Ley 9/2014", 5550,
     [(12450, 9.50), (20200, 12.00), (35200, 15.00), (60000, 18.50), (None, 22.50)], "repite la escala de 2025"),
    ("Castilla y León", "castilla-y-leon", "art. 1 del texto refundido aprobado por el Decreto Legislativo 1/2013, en la redacción de la Ley 2/2022", 5550,
     [(12450, 9.00), (20200, 12.00), (35200, 14.00), (53407.20, 18.50), (None, 21.50)], "repite la escala de 2025"),
    ("Cataluña", "cataluna", "art. 611-1 del Libro sexto del Código tributario, en la redacción del Decreto ley 5/2025", 5550,
     [(12500, 9.50), (22000, 12.50), (33000, 16.00), (53000, 19.00), (90000, 21.50), (120000, 23.50), (175000, 24.50), (None, 25.50)], "repite la escala de 2025"),
    ("Comunitat Valenciana", "comunitat-valenciana", "art. 2 de la Ley 13/1997, en la redacción del art. 18 de la Ley 5/2026", 6105,
     [(12000, 8.80), (22000, 11.70), (32000, 14.60), (42000, 17.00), (52000, 19.40), (62000, 21.90), (72000, 24.40), (100000, 26.10), (150000, 27.35), (200000, 28.35), (None, 29.35)], "estrena escala en 2026"),
    ("Extremadura", "extremadura", "art. 1 del texto refundido aprobado por el Decreto Legislativo 1/2018, en la redacción de la Ley 2/2026", 5550,
     [(12450, 7.75), (20200, 9.75), (24200, 16.00), (35200, 17.50), (60000, 21.00), (80200, 23.50), (99200, 24.00), (120200, 24.50), (None, 25.00)], "estrena escala en 2026"),
    ("Galicia", "galicia", "art. 4 del texto refundido aprobado por el Decreto Legislativo 1/2011, en la redacción de la Ley 7/2022", 5789,
     [(12985.35, 9.00), (21068.60, 11.65), (35200, 14.90), (60000, 18.40), (None, 22.50)], "repite la escala de 2025"),
    ("Comunidad de Madrid", "madrid", "art. 1 del texto refundido aprobado por el Decreto Legislativo 1/2010, en la redacción de la Ley 13/2023", 5550,
     [(13362.22, 8.50), (19004.63, 10.70), (35425.68, 12.80), (57320.40, 17.40), (None, 20.50)], "repite la escala de 2025"),
    ("Región de Murcia", "murcia", "art. 2 del texto refundido aprobado por el Decreto Legislativo 1/2010, en la redacción de la Ley 14/2018", 5550,
     [(12450, 9.50), (20200, 11.20), (34000, 13.30), (60000, 17.90), (None, 22.50)], "repite la escala de 2025"),
    ("La Rioja", "la-rioja", "art. 31 de la Ley 10/2017, en la redacción de la Ley 13/2023", 5550,
     [(12450, 8.00), (20200, 10.60), (35200, 13.60), (40000, 17.80), (50000, 18.30), (60000, 19.00), (120000, 24.50), (None, 27.00)], "repite la escala de 2025"),
]


NUMWORDS = {2: "dos", 3: "tres", 4: "cuatro", 5: "cinco", 6: "seis", 7: "siete", 8: "ocho",
            9: "nueve", 10: "diez", 11: "once"}

PROSE = {
    "Andalucía": "Andalucía", "Aragón": "Aragón", "Principado de Asturias": "Asturias",
    "Illes Balears": "Illes Balears", "Canarias": "Canarias", "Cantabria": "Cantabria",
    "Castilla-La Mancha": "Castilla-La Mancha", "Castilla y León": "Castilla y León",
    "Cataluña": "Cataluña", "Comunitat Valenciana": "la Comunitat Valenciana",
    "Extremadura": "Extremadura", "Galicia": "Galicia", "Comunidad de Madrid": "Madrid",
    "Región de Murcia": "la Región de Murcia", "La Rioja": "La Rioja",
}


def cuota(base, scale):
    """Cumulative quota for a base, band by band, in euros."""
    total = 0.0
    low = 0.0
    for upper, rate in scale:
        if base <= low:
            break
        top = base if upper is None else min(base, upper)
        total += (top - low) * rate / 100.0
        low = upper if upper is not None else base
    return total


def marginal(base, scale):
    low = 0.0
    for upper, rate in scale:
        if upper is None or base <= upper:
            return rate
        low = upper
    return scale[-1][1]


def esc(x):
    return ("%.2f" % x).replace(".", ",")


def whole(x):
    return "{:,.0f}".format(x).replace(",", ".")


def money(x):
    return whole(x) + " &euro;"


def pct(x):
    return esc(x) + " %"


def table_rows(scale):
    out = []
    low = 0.0
    for upper, rate in scale:
        if upper is None:
            out.append('<tr><td data-label="Base hasta">En adelante</td><td data-label="Tipo">%s</td></tr>' % pct(rate))
        else:
            out.append('<tr><td data-label="Base hasta">%s</td><td data-label="Tipo">%s</td></tr>' % (money(upper), pct(rate)))
        low = upper
    return "\n      ".join(out)


def page(name, slug, law, minimo, scale, note):
    url = BASE + "/es/irpf-por-comunidad/" + slug + "/"
    law = law.replace("art. ", "art\u00edculo ")
    top = scale[-1][1]
    combined = top + STATE[-1][1]
    ex_base = 25000.0
    ex = cuota(ex_base, scale) - cuota(minimo, scale)
    ex_state = cuota(ex_base, STATE) - cuota(5550, STATE)
    diff = ex - ex_state
    m25 = marginal(ex_base, scale) + marginal(ex_base, STATE)
    table = table_rows(scale)

    if diff > 0:
        cmp_txt = ("Con una base de 25.000 &euro; pagas %s en la parte auton&oacute;mica, unos %s m&aacute;s que con la escala estatal supletoria." % (money(ex), money(diff)))
    elif diff < 0:
        cmp_txt = ("Con una base de 25.000 &euro; pagas %s en la parte auton&oacute;mica, unos %s menos que con la escala estatal supletoria." % (money(ex), money(-diff)))
    else:
        cmp_txt = ("Con una base de 25.000 &euro; pagas %s en la parte auton&oacute;mica, la misma cifra que con la escala estatal." % money(ex))

    body = """  <nav class="crumbs" aria-label="Migas de pan"><a href="{base}/">Inicio</a> <span>/</span> <a href="{base}/countries/">Pa&iacute;ses</a> <span>/</span> <a href="{base}/es/">Espa&ntilde;a</a> <span>/</span> <a href="{base}/es/irpf-por-comunidad/">IRPF por comunidad</a> <span>/</span> <span aria-current="page">{name}</span></nav>
  <h1>IRPF en {name} 2026: la escala auton&oacute;mica</h1>
  <div class="byline">
      <span>Por <a href="{base}/author/mohamed-ahmed/">Mohamed Ahmed</a></span>
      <span>Actualizado el <time datetime="2026-12-12">12 de diciembre de 2026</time></span>
    </div>
  <p class="lede">En {prose} la mitad auton&oacute;mica del IRPF arranca en el {first}. Su escala tiene {nw} tramos y termina en el {top}, el tipo m&aacute;s alto que se aplica dentro de la comunidad.</p>
{calc}
  <h2>La escala auton&oacute;mica de 2026</h2>
  <p>La escala se aplica a la base liquidable general, no al salario bruto ni a la retribuci&oacute;n &iacute;ntegra. Esa base sale despu&eacute;s de restar las cotizaciones, los 2.000 &euro; de gastos deducibles y la reducci&oacute;n por rendimientos del trabajo.</p>
  <p>Cada tramo se grava solo por la parte de renta que cae dentro de &eacute;l, nunca por el total del a&ntilde;o que declaras.</p>
  <p>La escala no es el impuesto.</p>
  <div class="tablewrap"><table data-stack>
    <thead><tr><th>Base liquidable hasta</th><th>Tipo aplicable</th></tr></thead>
    <tbody>
      {table}
    </tbody>
  </table></div>
  <p class="calc-hint">Fuente: Ministerio de Hacienda, <em>Tributaci&oacute;n Auton&oacute;mica. Medidas 2026</em>, actualizado a 23 de septiembre de 2026. La escala est&aacute; en {law}.</p>

  <h2>El m&iacute;nimo personal</h2>
  <p>La cuota no se calcula solo con la escala. Primero se aplica a la base. Despu&eacute;s se resta la cuota que saldr&iacute;a de aplicar esa misma escala al m&iacute;nimo personal, que en {prose} es {minimo} &euro;.</p>
  <p>La cuota auton&oacute;mica no se calcula solo aplicando la escala a la base. Despu&eacute;s hay que restar la cuota del m&iacute;nimo, y eso hace que no empiece a contar desde el primer euro.</p>
  <p>Los primeros euros de renta no tributan en la parte auton&oacute;mica de tu declaraci&oacute;n, y tampoco en la estatal. Y cuanto m&aacute;s alto es el m&iacute;nimo de la comunidad, m&aacute;s baja la cuota que sale de la escala.</p>

  <h2>Cu&aacute;nto sale en la pr&aacute;ctica</h2>
  <p>{cmp}</p>
  <p>El tipo marginal es otra cosa: se aplica solo al siguiente euro que ganas, no a toda la renta del a&ntilde;o. En el tramo de 25.000 &euro; pagas el {marg} entre las dos administraciones por cada euro extra que ganas. En el tramo m&aacute;s alto la suma de las dos escalas llega al {comb}.</p>

  <h2>Qu&eacute; decide la comunidad y qu&eacute; no</h2>
  <p>La retenci&oacute;n es nacional. La retenci&oacute;n que aparece en tu n&oacute;mina cada mes no depende de la comunidad donde vivas. El art&iacute;culo 101 de la Ley del IRPF fija una escala de retenci&oacute;n &uacute;nica para toda Espa&ntilde;a, sin tramos auton&oacute;micos. Es la misma escala que usa tu empresa para calcular la retenci&oacute;n de cada mes en la n&oacute;mina.</p>
  <p>La escala auton&oacute;mica entra en la declaraci&oacute;n, cuando se reparte el impuesto entre la parte estatal y la auton&oacute;mica. Por eso dos personas con el mismo sueldo en comunidades distintas acaban pagando cantidades distintas al a&ntilde;o, aunque su n&oacute;mina sea id&eacute;ntica.</p>
  <p>La retenci&oacute;n no se toca.</p>
  <p>Cambiar de comunidad a mitad de a&ntilde;o no cambia la escala que te toca al presentar la declaraci&oacute;n del ejercicio. Se aplica la de la comunidad donde hayas vivido m&aacute;s d&iacute;as del a&ntilde;o, sin prorratear por meses y sin poder elegir la que m&aacute;s te conviene.</p>

  <h2>Preguntas frecuentes</h2>
  <p><strong>&iquest;Puedo elegir la comunidad que me conviene?</strong> No, aunque la diferencia entre unas comunidades y otras sea de cientos de euros al a&ntilde;o. La escala que se aplica es siempre la de tu residencia habitual.</p>
  <p>La fija tu certificado de empadronamiento, el mismo que figura en el padr&oacute;n municipal. Y el modelo 145 que entregas a la empresa se la comunica al pagador.</p>
  <p><strong>&iquest;Esto cambia lo que me retienen cada mes?</strong> No: la retenci&oacute;n se calcula con la escala estatal de retenciones del art&iacute;culo 101, que no depende de la comunidad. La escala auton&oacute;mica se nota al presentar la declaraci&oacute;n, cuando se separa la cuota estatal de la auton&oacute;mica.</p>
  <p><strong>&iquest;Qu&eacute; pasa si vivo en {name} y trabajo en otra comunidad?</strong> Tributas donde vives. El lugar de trabajo no decide la escala auton&oacute;mica, solo el lugar de residencia.</p>
  <p><strong>&iquest;D&oacute;nde est&aacute;n las deducciones auton&oacute;micas?</strong> Son otra cosa distinta de la escala. Cada comunidad tiene las suyas, con requisitos de renta y de situaci&oacute;n familiar, y se restan despu&eacute;s de la cuota.</p>
  <p>Est&aacute;n en el mismo documento del Ministerio de Hacienda y en la web de la hacienda de {prose}.</p>

  <h2>Qu&eacute; hacer con este n&uacute;mero</h2>
  <p>Mira tu &uacute;ltima declaraci&oacute;n y comprueba la base liquidable general, que aparece en la primera p&aacute;gina. Mete esa cifra en la calculadora de arriba y compara el resultado con la cuota auton&oacute;mica que te cobraron. Si la diferencia es grande, revisa si te aplicaron la escala de otra comunidad por error.</p>

  <section id="sources" class="page">
  <div class="wrap">
    <h2>Fuentes</h2>
    <p>Tres documentos sostienen esta p&aacute;gina. El primero fija la escala de {name}; los otros dos, la escala estatal y la de retenciones.</p>
    <ul>
      <li>Escala auton&oacute;mica de {prose} para 2026: Ministerio de Hacienda, <a href="{doc}" rel="nofollow noopener" target="_blank">Tributaci&oacute;n Auton&oacute;mica. Medidas 2026, cap&iacute;tulo IV</a>, actualizado a 23 de septiembre de 2026, que transcribe {law}.</li>
      <li>Escala estatal y m&iacute;nimo personal: art&iacute;culos 56 y 63 de la <a href="https://www.boe.es/buscar/act.php?id=BOE-A-2006-20764" rel="nofollow noopener" target="_blank">Ley 35/2006 del IRPF</a>.</li>
      <li>Escala de retenciones: art&iacute;culo 101 de la misma ley y el <a href="https://sede.agenciatributaria.gob.es/Sede/ayuda/descarga-programas-ayuda/retenciones/ejercicio-2026/ejercicio-2026__.html" rel="nofollow noopener" target="_blank">algoritmo de retenciones de 2026</a> de la Agencia Tributaria.</li>
    </ul>
    <p class="reviewed">Revisado el 12 de diciembre de 2026. Informaci&oacute;n general, no asesoramiento fiscal: tu caso depende de la base liquidable, de las reducciones y de las deducciones que puedas aplicar.</p>
  </div>
  </section>
""".format(base=BASE, name=name, prose=PROSE[name], first=pct(scale[0][1]), n=len(scale), nw=NUMWORDS.get(len(scale), str(len(scale))), top=pct(top),
           calc=CALC_BLOCK.replace("__SCALE__", js_scale(scale)).replace("__MIN__", js_num(minimo)),
           table=table, law=law, minimo=whole(minimo), cmp=cmp_txt, marg=pct(m25), comb=pct(combined),
           doc=DOC, updated=UPDATED)
    return url, body, ("IRPF en %s 2026: la escala autonómica" % name), (
        "La escala autonómica del IRPF en %s para 2026, tramo por tramo, con el mínimo personal y una calculadora de la cuota autonómica." % name)


def js_num(x):
    s = ("%.2f" % x).rstrip("0").rstrip(".")
    return s


def js_scale(scale):
    parts = []
    for upper, rate in scale:
        parts.append("[%s,%s]" % ("null" if upper is None else js_num(upper), js_num(rate)))
    return "[" + ",".join(parts) + "]"


CALC_BLOCK = """  <div class="calc" id="calc">
  <form id="calcform" autocomplete="off">
    <div class="calc-grid">
      <label>Base liquidable general (&euro;)
        <input type="number" id="base" inputmode="decimal" min="0" step="500" value="25000">
      </label>
    </div>
    <button type="submit" class="calc-go">Calcular la cuota auton&oacute;mica</button>
    <div class="calc-steps">
      <strong>Qu&eacute; hace</strong>
      <ol>
        <li>Aplica la escala de la comunidad a la base que escribes.</li>
        <li>Aplica la misma escala al m&iacute;nimo personal y resta esa cuota.</li>
        <li>El resultado es la parte auton&oacute;mica, antes de deducciones.</li>
      </ol>
    </div>
  </form>
  <div id="out" class="calc-out" hidden></div>
</div>
<script>
var RES='Tu cuota auton&oacute;mica';
(function(){
  var S=__SCALE__, MIN=__MIN__;
  function eur(x){var p=Math.abs(x).toFixed(2).split('.');p[0]=p[0].replace(/\B(?=(\d{3})+(?!\d))/g,".");return (x<0?'&minus;':'')+p[0]+','+p[1]+' \u20AC';}
  function row(k,v){return '<tr><th>'+k+'</th><td class="amt">'+v+'</td></tr>';}
  function esc(x){var t=0,low=0;for(var i=0;i<S.length;i++){var h=S[i][0],r=S[i][1];if(x<=low)break;var top=(h===null)?x:Math.min(x,h);t+=(top-low)*r/100;low=(h===null)?x:h;}return t;}
  function marg(x){for(var i=0;i<S.length;i++){var h=S[i][0],r=S[i][1];if(h===null||x<=h)return r;}return S[S.length-1][1];}
  var f=document.getElementById('calcform'),out=document.getElementById('out');
  function run(ev){
    if(ev) ev.preventDefault();
    var b=parseFloat(document.getElementById('base').value);
    if(!isFinite(b)||b<=0){out.innerHTML='<p class="calc-error" role="alert">Escribe una base mayor que cero.</p>';out.hidden=false;return;}
    var cuota=Math.max(esc(b)-esc(MIN),0);
    var h='<h2>'+RES+'</h2><div class="tablewrap"><table><tbody>';
    h+=row('Base liquidable general',eur(b));
    h+=row('Cuota de la escala',eur(esc(b)));
    h+=row('Cuota del m&iacute;nimo personal ('+eur(MIN)+')',eur(-esc(MIN)));
    h+='<tr class="total"><th>Cuota auton&oacute;mica</th><td class="amt">'+eur(cuota)+'</td></tr>';
    h+=row('Tipo medio',(100*cuota/b).toFixed(2)+' %');
    h+=row('Tipo marginal de la comunidad',marg(b).toFixed(2)+' %');
    h+='</tbody></table></div>';
    out.innerHTML=h;out.hidden=false;
  }
  f.addEventListener('submit',run); run();
})();
</script>
"""


def main():
    tpl = io.open(os.path.join(ROOT, "es/index.html"), encoding="utf-8").read()
    header = tpl[tpl.index('<a class="skip"'):tpl.index('<main id="main">')]
    footer = tpl[tpl.index('<footer class="footer">'):]

    written = 0
    for name, slug, law, minimo, scale, note in CCAA:
        url, body, title, desc = page(name, slug, law, minimo, scale, note)
        path = os.path.join(ROOT, "es/irpf-por-comunidad", slug, "index.html")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        html = head(title, desc, url) + header + '<main id="main">\n<section class="page">\n  <div class="wrap">\n' + body + "  </div>\n</section>\n</main>\n\n" + footer
        if not os.path.isfile(path) or io.open(path, encoding="utf-8").read() != html:
            io.open(path, "w", encoding="utf-8").write(html)
            written += 1
    written += build_hub(header, footer)
    print("wrote %d pages" % written)


def head(title, desc, url):
    return """<!doctype html>
<html lang="es">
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
<link rel="stylesheet" href="https://paycheckbrief.github.io/assets/style.css?v=e6bf05fc">
<script type="application/ld+json">{{"@context": "https://schema.org", "@type": "WebPage", "name": "{title}", "url": "{url}", "inLanguage": "es", "isPartOf": {{"@type": "WebSite", "name": "Paycheck Brief", "url": "https://paycheckbrief.github.io/"}}}}</script>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-9898064025317595" crossorigin="anonymous"></script>
<script data-goatcounter="https://paychecknerd.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
<script>(function(){{try{{var t=localStorage.getItem("pb-theme");if(t!=="dark"&&t!=="light"){{t="dark";}}document.documentElement.setAttribute("data-theme",t);}}catch(e){{document.documentElement.setAttribute("data-theme","light");}}}})();</script>
</head><body>
""".format(title=title, desc=desc, url=url)




def build_hub(header, footer):
    """The hub: all fifteen scales in one table, with a picker."""
    url = BASE + "/es/irpf-por-comunidad/"
    rows = []
    for name, slug, law, minimo, scale, note in CCAA:
        q25 = cuota(25000, scale) - cuota(minimo, scale)
        q40 = cuota(40000, scale) - cuota(minimo, scale)
        rows.append((name, slug, scale[0][1], scale[-1][1], q25, q40))
    rows_by_25 = sorted(rows, key=lambda r: r[4])
    lowest, highest = rows_by_25[0], rows_by_25[-1]
    table = "\n      ".join(
        '<tr><td data-label="Comunidad"><a href="%s/es/irpf-por-comunidad/%s/">%s</a></td>'
        '<td data-label="Tipo mínimo">%s</td><td data-label="Tipo máximo">%s</td>'
        '<td data-label="Cuota con 25.000">%s</td><td data-label="Cuota con 40.000">%s</td></tr>'
        % (BASE, r[1], r[0], pct(r[2]), pct(r[3]), money(r[4]), money(r[5])) for r in rows)

    data = ",".join('["%s",%s,%s]' % (r[0], js_scale([(u, t) for u, t in dict(
        (c[0], c[4]) for c in CCAA)[r[0]]]), js_num(dict((c[0], c[3]) for c in CCAA)[r[0]])) for r in rows)

    body = """  <nav class="crumbs" aria-label="Migas de pan"><a href="{base}/">Inicio</a> <span>/</span> <a href="{base}/countries/">Pa&iacute;ses</a> <span>/</span> <a href="{base}/es/">Espa&ntilde;a</a> <span>/</span> <span aria-current="page">IRPF por comunidad</span></nav>
  <h1>IRPF por comunidad aut&oacute;noma 2026: las 15 escalas</h1>
  <div class="byline">
      <span>Por <a href="{base}/author/mohamed-ahmed/">Mohamed Ahmed</a></span>
      <span>Actualizado el <time datetime="2026-12-12">12 de diciembre de 2026</time></span>
    </div>
  <p class="lede">El tipo auton&oacute;mico m&aacute;s alto va del 20,50 % de Madrid al 29,35 % de la Comunitat Valenciana. La escala que te toca depende de donde vivas, no de donde trabajes.</p>
{calc}
  <h2>Las 15 escalas, con la misma base</h2>
  <p>La tabla usa una base liquidable de 25.000 &euro; y otra de 40.000 &euro;, con el m&iacute;nimo personal de cada comunidad ya restado. As&iacute; se ve lo que cuesta la parte auton&oacute;mica en cada sitio, sin depender de la situaci&oacute;n familiar.</p>
  <div class="tablewrap"><table data-stack>
    <thead><tr><th>Comunidad</th><th>Tipo m&iacute;nimo</th><th>Tipo m&aacute;ximo</th><th>Cuota con 25.000 &euro;</th><th>Cuota con 40.000 &euro;</th></tr></thead>
    <tbody>
      {table}
    </tbody>
  </table></div>
  <p class="calc-hint">Fuente: Ministerio de Hacienda, <em>Tributaci&oacute;n Auton&oacute;mica. Medidas 2026</em>, actualizado a 23 de septiembre de 2026. Comunidades de r&eacute;gimen com&uacute;n.</p>

  <h2>Por qu&eacute; cambia la factura</h2>
  <p>El IRPF se reparte en dos mitades. La estatal es igual en toda Espa&ntilde;a y se calcula con la escala del art&iacute;culo 63 de la Ley del IRPF. La auton&oacute;mica la fija cada comunidad, y por eso dos sueldos id&eacute;nticos pagan cosas distintas seg&uacute;n el padr&oacute;n.</p>
  <p>La diferencia no es peque&ntilde;a. Con 25.000 &euro; de base, la cuota auton&oacute;mica va de {q_low} en {n_low} a {q_high} en {n_high}: {spread} de diferencia por el mismo sueldo.</p>
  <p>La retenci&oacute;n de la n&oacute;mina no cambia con la comunidad, porque tu empresa aplica la escala estatal de retenciones del art&iacute;culo 101, que es la misma en toda Espa&ntilde;a. La comunidad entra al presentar la declaraci&oacute;n, y ah&iacute; se nota en la cuenta.</p>

  <h2>Navarra y Pa&iacute;s Vasco: otro impuesto</h2>
  <p>Las dos tienen r&eacute;gimen foral y su propio IRPF, con escala, m&iacute;nimo y deducciones aprobadas por su hacienda. No son una variante de la escala estatal: son impuestos distintos, y por eso no est&aacute;n en la tabla.</p>
  <p>Si vives en Navarra, la referencia es la hacienda foral navarra. Si vives en &Aacute;lava, Bizkaia o Gipuzkoa, cada territorio hist&oacute;rico tiene la suya. Ninguna de las dos se puede calcular con las escalas de esta p&aacute;gina.</p>

  <h2>Ceuta y Melilla</h2>
  <p>No tienen escala propia: se aplica la estatal, con una deducci&oacute;n sobre la cuota auton&oacute;mica que fija la disposici&oacute;n adicional decimocuarta de la Ley del IRPF para quienes residen all&iacute;. Es una ventaja real, y no est&aacute; incluida en la tabla.</p>

  <h2>Preguntas frecuentes</h2>
  <p><strong>&iquest;Qu&eacute; escala se aplica si me mud&eacute; de comunidad?</strong> La de la comunidad donde hayas vivido m&aacute;s d&iacute;as del a&ntilde;o, sin prorratear por meses y sin poder elegir entre las dos. Si el a&ntilde;o queda repartido, decide el &uacute;ltimo domicilio.</p>
  <p><strong>&iquest;La comunidad cambia lo que me retienen?</strong> No, porque la retenci&oacute;n es nacional y sale de una &uacute;nica escala estatal. La comunidad se aplica en la declaraci&oacute;n, cuando el impuesto se separa en cuota estatal y cuota auton&oacute;mica.</p>
  <p><strong>&iquest;Por qu&eacute; Madrid sale m&aacute;s barata que Catalu&ntilde;a?</strong> Porque su escala termina en el 20,50 % y la catalana en el 25,50 %. Con 25.000 &euro; de base, la cuota auton&oacute;mica es de {madrid25} en Madrid y de {cat25} en Catalu&ntilde;a.</p>
  <p><strong>&iquest;Esto incluye las deducciones auton&oacute;micas?</strong> No: la tabla es solo la escala. Las deducciones de cada comunidad se restan despu&eacute;s de la cuota y dependen de la renta, de la vivienda, de los hijos o de la discapacidad, as&iacute; que pueden cambiar el resultado final.</p>

  <h2>Qu&eacute; hacer con este n&uacute;mero</h2>
  <p>Busca tu base liquidable general en tu &uacute;ltima declaraci&oacute;n. Elige tu comunidad en la calculadora y compara la cuota con lo que pagaste. Si no cuadra, revisa primero la base y despu&eacute;s las deducciones que aplicaste.</p>

  <section id="sources" class="page">
  <div class="wrap">
    <h2>Fuentes</h2>
    <p>Todo sale de un documento del Ministerio de Hacienda, con la escala estatal y la de retenciones en la ley del impuesto.</p>
    <ul>
      <li>Las quince escalas auton&oacute;micas de 2026: Ministerio de Hacienda, <a href="{doc}" rel="nofollow noopener" target="_blank">Tributaci&oacute;n Auton&oacute;mica. Medidas 2026, cap&iacute;tulo IV</a>, actualizado a 23 de septiembre de 2026, con el art&iacute;culo de cada comunidad junto a su tabla.</li>
      <li>Escala estatal y m&iacute;nimo personal: art&iacute;culos 56 y 63 de la <a href="https://www.boe.es/buscar/act.php?id=BOE-A-2006-20764" rel="nofollow noopener" target="_blank">Ley 35/2006 del IRPF</a>. Retenciones: art&iacute;culo 101 de la misma ley.</li>
      <li>R&eacute;gimen foral: <a href="https://www.navarra.es/es/temas/hacienda" rel="nofollow noopener" target="_blank">Hacienda Foral de Navarra</a> y las diputaciones forales de &Aacute;lava, Bizkaia y Gipuzkoa.</li>
    </ul>
    <p class="reviewed">Revisado el 12 de diciembre de 2026. Informaci&oacute;n general, no asesoramiento fiscal.</p>
  </div>
  </section>
""".format(base=BASE, calc=HUB_CALC.replace("__DATA__", "[" + data + "]"),
           table=table, q_low=money(lowest[4]), n_low=lowest[0], q_high=money(highest[4]), n_high=highest[0],
           spread=money(highest[4] - lowest[4]), doc=DOC, updated=UPDATED,
           madrid25=money(dict((c[0], c[4]) for c in CCAA)["Comunidad de Madrid"] and [r[4] for r in rows if r[1] == "madrid"][0]),
           cat25=money([r[4] for r in rows if r[1] == "cataluna"][0]))

    title = "IRPF por comunidad autónoma 2026: las 15 escalas"
    desc = ("Las quince escalas autonómicas del IRPF en 2026 con la misma base, el mínimo personal de cada "
            "comunidad y una calculadora de la cuota autonómica.")
    path = os.path.join(ROOT, "es/irpf-por-comunidad/index.html")
    html = head(title, desc, url) + header + '<main id="main">\n<section class="page">\n  <div class="wrap">\n' + body + "  </div>\n</section>\n</main>\n\n" + footer
    if os.path.isfile(path) and io.open(path, encoding="utf-8").read() == html:
        return 0
    io.open(path, "w", encoding="utf-8").write(html)
    return 1


HUB_CALC = """  <div class="calc" id="calc">
  <form id="calcform" autocomplete="off">
    <div class="calc-grid">
      <label>Comunidad
        <select id="cc"></select>
      </label>
      <label>Base liquidable general (&euro;)
        <input type="number" id="base" inputmode="decimal" min="0" step="500" value="25000">
      </label>
    </div>
    <button type="submit" class="calc-go">Calcular la cuota auton&oacute;mica</button>
  </form>
  <div id="out" class="calc-out" hidden></div>
  <p class="calc-hint">Cuota auton&oacute;mica antes de deducciones. No incluye Navarra, Pa&iacute;s Vasco, Ceuta ni Melilla.</p>
</div>
<script>
var RES='Tu cuota auton&oacute;mica';
(function(){
  var CC=__DATA__;
  function eur(x){var p=Math.abs(x).toFixed(2).split('.');p[0]=p[0].replace(/\\B(?=(\\d{3})+(?!\\d))/g,".");return (x<0?'&minus;':'')+p[0]+','+p[1]+' \\u20AC';}
  function row(k,v){return '<tr><th>'+k+'</th><td class="amt">'+v+'</td></tr>';}
  function esc(x,S){var t=0,low=0;for(var i=0;i<S.length;i++){var h=S[i][0],r=S[i][1];if(x<=low)break;var top=(h===null)?x:Math.min(x,h);t+=(top-low)*r/100;low=(h===null)?x:h;}return t;}
  function q(x,c){return Math.max(esc(x,c[1])-esc(c[2],c[1]),0);}
  var sel=document.getElementById('cc');
  for(var i=0;i<CC.length;i++){var o=document.createElement('option');o.value=i;o.textContent=CC[i][0];sel.appendChild(o);}
  var f=document.getElementById('calcform'),out=document.getElementById('out');
  function run(ev){
    if(ev) ev.preventDefault();
    var b=parseFloat(document.getElementById('base').value);
    if(!isFinite(b)||b<=0){out.innerHTML='<p class="calc-error" role="alert">Escribe una base mayor que cero.</p>';out.hidden=false;return;}
    var c=CC[parseInt(sel.value,10)||0];
    var mine=q(b,c), lo=null, hi=null;
    for(var i=0;i<CC.length;i++){var v=q(b,CC[i]);if(lo===null||v<lo[1])lo=[CC[i][0],v];if(hi===null||v>hi[1])hi=[CC[i][0],v];}
    var h='<h2>'+RES+'</h2><div class="tablewrap"><table><tbody>';
    h+=row('Comunidad',c[0]);
    h+=row('Base liquidable general',eur(b));
    h+='<tr class="total"><th>Cuota auton&oacute;mica</th><td class="amt">'+eur(mine)+'</td></tr>';
    h+=row('Tipo medio',(100*mine/b).toFixed(2)+' %');
    h+=row('La m&aacute;s baja con esta base',lo[0]+': '+eur(lo[1]));
    h+=row('La m&aacute;s alta con esta base',hi[0]+': '+eur(hi[1]));
    h+=row('Diferencia con la m&aacute;s baja',eur(mine-lo[1]));
    h+='</tbody></table></div>';
    out.innerHTML=h;out.hidden=false;
  }
  f.addEventListener('submit',run); run();
})();
</script>
"""


if __name__ == "__main__":
    main()
