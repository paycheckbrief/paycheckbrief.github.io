#!/usr/bin/env python3
"""Two more Spanish explainers: the state and regional halves of the IRPF, and the
590.89 euro deduction for work income.

Run from the repository root:  python3 scripts/build-es-articulos-2.py

Sources for every figure: the state scale of article 63.1 of the Ley del IRPF as the
AEAT publishes it in the Renta manual, the fifteen regional scales and minimums of
the Hacienda "Tributacion Autonomica. Medidas 2026" chapter, the retention scale of
the AEAT algorithm for 2026, the AEAT informador for the deduction (11.6.3) and the
Real Decreto 126/2026 for the SMI.
"""
import importlib.util
import io
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("art1", os.path.join(HERE, "build-es-articulos.py"))
art1 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(art1)

ROOT = art1.ROOT
BASE = art1.BASE
AEAT = art1.AEAT
HACIENDA = "https://www.hacienda.gob.es/sgfal/financiacionterritorial/autonomica/capitulo-iv-tributacion-autonomica-2026.pdf"
INFORMADOR = "https://www2.agenciatributaria.gob.es/wlpl/AVAC-CALC/InformadorRenta?id=11.6.3"

DOS_MITADES = """
  <nav class="crumbs" aria-label="Migas de pan"><a href="{base}/">Inicio</a> <span>/</span> <a href="{base}/countries/">Pa&iacute;ses</a> <span>/</span> <a href="{base}/es/">Espa&ntilde;a</a> <span>/</span> <span aria-current="page">IRPF estatal y auton&oacute;mico</span></nav>
  <h1>IRPF estatal y auton&oacute;mico: por qu&eacute; tu comunidad cambia lo que pagas</h1>
  <div class="byline">
      <span>Por <a href="{base}/author/mohamed-ahmed/">Mohamed Ahmed</a></span>
      <span>Actualizado el <time datetime="2026-12-12">12 de diciembre de 2026</time></span>
    </div>
  <p class="lede">El IRPF no tiene una escala, tiene dos. Una la fija el Estado y es igual en toda Espa&ntilde;a; la otra la aprueba cada comunidad. Con la misma base, Madrid y Catalu&ntilde;a no pagan lo mismo.</p>

  <h2>Dos escalas sobre la misma base</h2>
  <p>La base liquidable general se pasa dos veces por una escala. La primera es la del art&iacute;culo 63 de la Ley del IRPF y se aplica igual en todo el territorio com&uacute;n. La segunda la aprueba cada comunidad aut&oacute;noma, y sustituye a la escala supletoria del Estado.</p>
  <p>Salen dos cuotas, la estatal y la auton&oacute;mica, que se suman. Sobre esa suma se aplican las deducciones, y de ah&iacute; sale lo que pagas o te devuelven. Las dos escalas se aplican al mismo tiempo y sobre la misma base, no una despu&eacute;s de la otra sobre un resto.</p>

  <h2>La mitad estatal: del 9,50 % al 24,50 %</h2>
  <p>La escala estatal de 2026 tiene seis tramos: el primero grava al 9,50 % y el &uacute;ltimo al 24,50 % por encima de 300.000 euros. No cambia con la comunidad en la que vivas: es la misma para todos los residentes en el territorio com&uacute;n.</p>
  <div class="tablewrap"><table data-stack>
    <caption>Fuente: art&iacute;culo 63.1 de la Ley del IRPF, escala publicada por la Agencia Tributaria.</caption>
    <thead><tr><th>Base liquidable hasta</th><th>Tipo estatal</th></tr></thead>
    <tbody>
      <tr><td data-label="Base liquidable hasta">12.450 &euro;</td><td data-label="Tipo estatal">9,50 %</td></tr>
      <tr><td data-label="Base liquidable hasta">20.200 &euro;</td><td data-label="Tipo estatal">12,00 %</td></tr>
      <tr><td data-label="Base liquidable hasta">35.200 &euro;</td><td data-label="Tipo estatal">15,00 %</td></tr>
      <tr><td data-label="Base liquidable hasta">60.000 &euro;</td><td data-label="Tipo estatal">18,50 %</td></tr>
      <tr><td data-label="Base liquidable hasta">300.000 &euro;</td><td data-label="Tipo estatal">22,50 %</td></tr>
      <tr><td data-label="Base liquidable hasta">En adelante</td><td data-label="Tipo estatal">24,50 %</td></tr>
    </tbody>
  </table></div>
  <p>Cada tramo se aplica solo a la parte de la base que cae dentro de &eacute;l. Con 25.000 euros de base, el 15 % no se aplica a los 25.000, sino a los 4.800 que quedan entre 20.200 y 25.000.</p>
  <p>La escala se pasa dos veces: una sobre la base completa y otra sobre la parte de base que cubre el m&iacute;nimo personal, que son 5.550 euros. La segunda cuota se resta de la primera. Ese mecanismo es lo que hace que los primeros 5.550 euros no tributen, y funciona igual en la mitad estatal y en la auton&oacute;mica.</p>

  <h2>La mitad auton&oacute;mica: quince escalas distintas</h2>
  <p>Cada comunidad aprueba su escala y su m&iacute;nimo personal. Madrid termina en el 20,50 %, Galicia en el 22,50 %, Catalu&ntilde;a en el 25,50 % y la Comunitat Valenciana en el 29,35 % desde 2026. Tambi&eacute;n cambian los tramos de abajo: Extremadura arranca al 7,75 %, La Rioja al 8,00 %, y Murcia y Catalu&ntilde;a al 9,50 %.</p>
  <div class="tablewrap"><table data-stack>
    <caption>Fuente: cap&iacute;tulo IV de &laquo;Tributaci&oacute;n Auton&oacute;mica. Medidas 2026&raquo;, Ministerio de Hacienda.</caption>
    <thead><tr><th>Comunidad</th><th>&Uacute;ltimo tramo</th><th>M&iacute;nimo personal</th></tr></thead>
    <tbody>
      <tr><td data-label="Comunidad">Comunidad de Madrid</td><td data-label="Último tramo">20,50 %</td><td data-label="Mínimo personal">5.956,65 &euro;</td></tr>
      <tr><td data-label="Comunidad">Galicia</td><td data-label="Último tramo">22,50 %</td><td data-label="Mínimo personal">5.789 &euro;</td></tr>
      <tr><td data-label="Comunidad">Catalu&ntilde;a</td><td data-label="Último tramo">25,50 %</td><td data-label="Mínimo personal">5.550 &euro;</td></tr>
      <tr><td data-label="Comunidad">Comunitat Valenciana</td><td data-label="Último tramo">29,35 %</td><td data-label="Mínimo personal">6.105 &euro;</td></tr>
    </tbody>
  </table></div>
  <p>El m&iacute;nimo auton&oacute;mico no siempre coincide con los 5.550 euros estatales. Madrid aplica 5.956,65 euros; Asturias y la Comunitat Valenciana, 6.105; Andaluc&iacute;a, 5.790; Galicia, 5.789; y Canarias, 5.606. Un m&iacute;nimo m&aacute;s alto deja menos base gravada, y eso compensa en parte una escala m&aacute;s cara.</p>

  <h2>Un ejemplo con 25.000 euros de base</h2>
  <p>Toma una base liquidable general de 25.000 euros. En Madrid el m&iacute;nimo personal es 5.956,65 euros y en Catalu&ntilde;a, 5.550. En Madrid, la escala auton&oacute;mica da una cuota de 2.000,62 euros. En Catalu&ntilde;a, con los mismos 25.000 euros, da 2.327,75. Son 327,13 euros m&aacute;s al a&ntilde;o por el mismo sueldo y la misma situaci&oacute;n familiar.</p>
  <p>La mitad estatal no cambia: 2.305,50 euros en los dos casos. Sumando las dos cuotas, la cuota &iacute;ntegra queda en 4.306,12 euros en Madrid y en 4.633,25 en Catalu&ntilde;a.</p>
  <div class="tablewrap"><table data-stack>
    <caption>C&aacute;lculo propio con las escalas de 2026: base de 25.000 euros, con el m&iacute;nimo de cada comunidad (5.956,65 en Madrid y 5.550 en Catalu&ntilde;a).</caption>
    <thead><tr><th>Concepto</th><th>Madrid</th><th>Catalu&ntilde;a</th></tr></thead>
    <tbody>
      <tr><td data-label="Concepto">Cuota estatal</td><td data-label="Madrid">2.305,50 &euro;</td><td data-label="Cataluña">2.305,50 &euro;</td></tr>
      <tr><td data-label="Concepto">Cuota auton&oacute;mica</td><td data-label="Madrid">2.000,62 &euro;</td><td data-label="Cataluña">2.327,75 &euro;</td></tr>
      <tr><td data-label="Concepto">Cuota &iacute;ntegra</td><td data-label="Madrid">4.306,12 &euro;</td><td data-label="Cataluña">4.633,25 &euro;</td></tr>
    </tbody>
  </table></div>
  <p>Con 30.000 euros de base, la misma comparaci&oacute;n da 2.640,62 euros de cuota auton&oacute;mica en Madrid y 3.127,75 en Catalu&ntilde;a. La diferencia sube a 487,13 euros porque los tramos altos de cada escala se separan m&aacute;s.</p>

  <h2>Por qu&eacute; la n&oacute;mina no refleja esa diferencia</h2>
  <p>Tu empresa no usa ninguna de estas dos escalas para calcular lo que te retiene cada mes. Usa una tercera, la del art&iacute;culo 101 de la Ley del IRPF, que va del 19 % al 47 % y es &uacute;nica para toda Espa&ntilde;a. En la n&oacute;mina no hay casilla para tu comunidad.</p>
  <p>Por eso la retenci&oacute;n es una aproximaci&oacute;n. Si vives donde la escala auton&oacute;mica es baja, lo normal es que te retengan de m&aacute;s y te devuelvan al cerrar el a&ntilde;o. Si vives donde es alta, la n&oacute;mina puede quedarse corta y la declaraci&oacute;n sale a pagar.</p>

  <h2>Las deducciones auton&oacute;micas pesan m&aacute;s que la escala</h2>
  <p>Para un sueldo medio, la diferencia entre escalas rara vez pasa de unos cientos de euros. Las deducciones propias de cada comunidad pueden mover m&aacute;s.</p>
  <p>Catalu&ntilde;a deduce 150 euros por nacimiento o adopci&oacute;n de cada hijo, Madrid tiene deducciones por alquiler y por gastos educativos, y casi todas las comunidades han a&ntilde;adido en 2026 alguna para quien compra o alquila vivienda en un municipio rural.</p>
  <p>Muchas de esas deducciones llevan un l&iacute;mite de renta: la suma de la base imponible general y del ahorro, menos el m&iacute;nimo personal y familiar, no puede pasar de 30.000 euros en tributaci&oacute;n individual o 45.000 en conjunta. Por encima de esa cifra la deducci&oacute;n desaparece aunque cumplas el resto de requisitos.</p>

  <h2>Navarra y Pa&iacute;s Vasco van aparte</h2>
  <p>Navarra y el Pa&iacute;s Vasco no aplican estas dos escalas. Tienen su propio IRPF, con sus tramos y sus deducciones, porque la normativa del impuesto la aprueban sus parlamentos y no la Ley estatal. Las cuentas de esta p&aacute;gina no sirven para esas dos comunidades: ah&iacute; hay que mirar la normativa foral de cada territorio.</p>

  <h2>Qu&eacute; mirar antes de comparar dos sueldos</h2>
  <p>Si est&aacute;s decidiendo entre dos ofertas en comunidades distintas, compara tres cosas: la escala auton&oacute;mica, el m&iacute;nimo personal y las deducciones a las que tendr&iacute;as derecho. La escala sola puede enga&ntilde;ar, porque una comunidad con tipos altos y un m&iacute;nimo alto puede salir m&aacute;s barata que otra con tipos bajos para un sueldo medio.</p>
  <p>La calculadora de cada comunidad en esta web usa la escala y el m&iacute;nimo de 2026. El resultado es la cuota auton&oacute;mica del a&ntilde;o, no la retenci&oacute;n que ver&aacute;s en la n&oacute;mina.</p>

  <section id="sources" class="page">
  <div class="wrap">
    <h2>Fuentes</h2>
    <ul>
      <li>Escala estatal: art&iacute;culo 63.1 de la <a href="https://www.boe.es/buscar/act.php?id=BOE-A-2006-20764" rel="nofollow noopener" target="_blank">Ley 35/2006, del IRPF</a>, en la versi&oacute;n que publica la Agencia Tributaria en el manual de Renta.</li>
      <li>Escalas y m&iacute;nimos auton&oacute;micos de 2026: <a href="{hacienda}" rel="nofollow noopener" target="_blank">cap&iacute;tulo IV de &laquo;Tributaci&oacute;n Auton&oacute;mica. Medidas 2026&raquo;</a>, Secretar&iacute;a General de Financiaci&oacute;n Auton&oacute;mica y Local.</li>
<li>Escala de la Comunitat Valenciana de 2026 (29,35 % en el tramo alto): art&iacute;culo 18 de la <a href="https://www.boe.es/ccaa/dogv/2026/10425/r00001-00125.pdf" rel="nofollow noopener" target="_blank">Ley 5/2026, de 31 de julio (DOGV n&uacute;m. 10425, de 10 de agosto)</a>, que da nueva redacci&oacute;n al art&iacute;culo 2 de la Ley 13/1997.</li>
      <li>Escala de retenci&oacute;n de la n&oacute;mina: art&iacute;culo 101 de la Ley del IRPF y <a href="{aeat}" rel="nofollow noopener" target="_blank">algoritmo de c&aacute;lculo del tipo de retenci&oacute;n de 2026</a> de la Agencia Tributaria.</li>
      <li>M&iacute;nimo personal estatal: art&iacute;culo 57 de la Ley del IRPF, 5.550 euros.</li>
    </ul>
    <p class="reviewed">Revisado el 12 de diciembre de 2026. Informaci&oacute;n general, no asesoramiento.</p>
  </div>
  </section>
"""

DEDUCCION = """
  <nav class="crumbs" aria-label="Migas de pan"><a href="{base}/">Inicio</a> <span>/</span> <a href="{base}/countries/">Pa&iacute;ses</a> <span>/</span> <a href="{base}/es/">Espa&ntilde;a</a> <span>/</span> <span aria-current="page">La deducci&oacute;n de 590,89 euros</span></nav>
  <h1>La deducci&oacute;n de 590,89 euros que aparece en la renta de 2026</h1>
  <div class="byline">
      <span>Por <a href="{base}/author/mohamed-ahmed/">Mohamed Ahmed</a></span>
      <span>Actualizado el <time datetime="2026-12-12">12 de diciembre de 2026</time></span>
    </div>
  <p class="lede">Hay una deducci&oacute;n en la declaraci&oacute;n de la renta que casi nadie busca: 590,89 euros para quien cobra alrededor del salario m&iacute;nimo este a&ntilde;o. La cifra no es redonda por casualidad.</p>

  <h2>Qu&eacute; es</h2>
  <p>Se llama deducci&oacute;n por obtenci&oacute;n de rendimientos del trabajo. Est&aacute; en la disposici&oacute;n adicional sexag&eacute;sima primera de la Ley del IRPF, que el art&iacute;culo 28 del Real Decreto-ley 5/2026, de 17 de febrero, modific&oacute; con efectos desde el 1 de enero de 2026. En 2025 la misma deducci&oacute;n daba 340 euros; este a&ntilde;o da 590,89.</p>
  <p>No es una reducci&oacute;n de la base imponible. Se resta de la cuota, despu&eacute;s de aplicar la escala estatal, la auton&oacute;mica y el m&iacute;nimo personal. Hacienda la sit&uacute;a en la cuota diferencial, el apartado que se cierra en la declaraci&oacute;n anual.</p>

  <h2>Qui&eacute;n tiene derecho</h2>
  <p>Hay tres condiciones y se cumplen las tres o no hay deducci&oacute;n.</p>
  <p>La primera: rendimientos &iacute;ntegros del trabajo derivados de una relaci&oacute;n laboral o estatutaria por debajo de 20.048,45 euros al a&ntilde;o. La segunda: ninguna otra renta, excluidas las exentas, por encima de 6.500 euros. La tercera: que la deducci&oacute;n no supere la parte de las cuotas &iacute;ntegras estatal y auton&oacute;mica que corresponde a esos rendimientos del trabajo.</p>
  <p>La primera condici&oacute;n deja fuera a los pensionistas. Una pensi&oacute;n es rendimiento del trabajo, pero no viene de prestar servicios por cuenta ajena, y la norma pide expresamente una relaci&oacute;n laboral o estatutaria.</p>
  <p>La segunda deja fuera a quien tiene otras rentas por encima de 6.500 euros: un alquiler o dividendos.</p>
  <p>Los aut&oacute;nomos tampoco entran: sus ingresos son de actividades econ&oacute;micas, no del trabajo por cuenta ajena.</p>

  <h2>Cu&aacute;nto son</h2>
  <div class="tablewrap"><table data-stack>
    <caption>Fuente: disposici&oacute;n adicional sexag&eacute;sima primera de la Ley del IRPF, en la redacci&oacute;n del Real Decreto-ley 5/2026.</caption>
    <thead><tr><th>Rendimientos &iacute;ntegros del trabajo</th><th>Deducci&oacute;n</th></tr></thead>
    <tbody>
      <tr><td data-label="Rendimientos íntegros del trabajo">Hasta 17.094 &euro;</td><td data-label="Deducción">590,89 &euro;</td></tr>
      <tr><td data-label="Rendimientos íntegros del trabajo">De 17.094 a 20.048,45 &euro;</td><td data-label="Deducción">590,89 menos 0,2 por cada euro de m&aacute;s</td></tr>
      <tr><td data-label="Rendimientos íntegros del trabajo">M&aacute;s de 20.048,45 &euro;</td><td data-label="Deducción">Cero</td></tr>
    </tbody>
  </table></div>
  <p>El ejemplo que pone la propia Agencia Tributaria: con 17.500 euros de rendimientos &iacute;ntegros, la deducci&oacute;n es de 590,89 menos 0,2 por los 406 euros que pasan de 17.094, es decir 509,69 euros.</p>
  <p>El recorrido de la retirada es de 2.954,45 euros de sueldo: cada euro por encima de 17.094 quita 20 c&eacute;ntimos, y la deducci&oacute;n se agota justo en 20.048,45. Con 20.048 euros quedan 0,09 euros; con 20.049, nada.</p>

  <h2>Por qu&eacute; el umbral es 17.094</h2>
  <p>Porque es el salario m&iacute;nimo interprofesional de 2026. El Real Decreto 126/2026, de 18 de febrero, lo fija en 1.221 euros al mes en catorce pagas, que son 17.094 euros al a&ntilde;o. La deducci&oacute;n llega entera hasta el SMI exacto y se retira a partir de ah&iacute;.</p>
  <p>El motivo est&aacute; en el otro lado de la n&oacute;mina. El art&iacute;culo 81 del Reglamento del IRPF fija en 15.876 euros el l&iacute;mite por debajo del cual un soltero sin hijos no tiene retenci&oacute;n. El SMI de 2026 lo supera en 1.218 euros.</p>
  <p>Por encima de ese l&iacute;mite, el art&iacute;culo 85.3 limita la cuota al 43 % de la diferencia: 523,74 euros al a&ntilde;o como m&aacute;ximo. La deducci&oacute;n es m&aacute;s grande que ese tope, y por eso la dise&ntilde;aron con esa cifra.</p>

  <h2>El tercer l&iacute;mite: tu propia cuota</h2>
  <p>La deducci&oacute;n no puede superar la parte de las cuotas &iacute;ntegras estatal y auton&oacute;mica que corresponde a esos rendimientos del trabajo. Para casi todo el mundo son 590,89 euros limpios. No para todos: si tu cuota anual es menor que la deducci&oacute;n, solo puedes restar hasta donde llega la cuota.</p>
  <p>Pasa con sueldos bajos a jornada parcial, y con quien tiene el m&iacute;nimo personal elevado por hijos o por discapacidad. En esos casos la deducci&oacute;n se queda en el importe de la cuota.</p>

  <h2>D&oacute;nde se ve en la declaraci&oacute;n</h2>
  <p>En el programa de Renta aparece como deducci&oacute;n por obtenci&oacute;n de rendimientos del trabajo, y se calcula sola cuando los datos fiscales traen el sueldo correcto. Si has tenido dos pagadores, conviene mirar el importe: la suma de los dos decide si sigues por debajo de 20.048,45 euros o si te has quedado fuera.</p>
  <p>Si la empresa te retuvo durante el a&ntilde;o y luego la deducci&oacute;n no entra, la declaraci&oacute;n sale a pagar menos de lo que esperabas o a devolver menos. Merece la pena comprobar que los rendimientos que aparecen son los del a&ntilde;o completo, incluidas las pagas extras y la retribuci&oacute;n en especie.</p>

  <h2>Qu&eacute; pas&oacute; en 2025</h2>
  <p>La deducci&oacute;n no es nueva, solo m&aacute;s alta. En 2025 daba 340 euros a quien no pasaba de 16.576 euros de rendimientos &iacute;ntegros, y se retiraba entre 16.576 y 18.276. El tope de otras rentas ya era de 6.500 euros. La subida de 2026 acompasa la deducci&oacute;n al salario m&iacute;nimo, que ese a&ntilde;o subi&oacute; un 3,1 %.</p>
  <p>El cambio tiene efectos desde el 1 de enero: vale para la renta de todo 2026, no solo para los meses posteriores a la norma.</p>

  <h2>C&oacute;mo saber si te toca</h2>
  <p>Suma lo que has cobrado de sueldo en el a&ntilde;o, antes de restar cotizaciones y gastos. Si no pasa de 20.048,45 euros y no tienes otras rentas por encima de 6.500, la deducci&oacute;n entra.</p>
  <p>Si est&aacute;s cerca del l&iacute;mite, calcula el importe con la f&oacute;rmula antes de fiarte del resultado. Cada euro de sueldo por encima de 17.094 quita 20 c&eacute;ntimos de deducci&oacute;n.</p>
  <p>Si el importe no aparece en el borrador, revisa primero los rendimientos que han trasladado los pagadores. Un dato mal comunicado desplaza el c&aacute;lculo sin que se vea, y el error se arregla antes de presentar.</p>
  <p>No es una ayuda que se solicite aparte: se aplica en el c&aacute;lculo de la cuota, con los datos que la declaraci&oacute;n ya tiene.</p>

  <section id="sources" class="page">
  <div class="wrap">
    <h2>Fuentes</h2>
    <ul>
      <li>Deducci&oacute;n y cuant&iacute;as: disposici&oacute;n adicional sexag&eacute;sima primera de la <a href="https://www.boe.es/buscar/act.php?id=BOE-A-2006-20764" rel="nofollow noopener" target="_blank">Ley 35/2006, del IRPF</a>, modificada por el art&iacute;culo 28 del Real Decreto-ley 5/2026, de 17 de febrero.</li>
      <li>Ejemplo y l&iacute;mites: <a href="{informador}" rel="nofollow noopener" target="_blank">informador de Renta 2026 de la Agencia Tributaria, apartado 11.6.3</a>.</li>
      <li>Salario m&iacute;nimo de 2026: <a href="https://www.boe.es/buscar/pdf/2026/BOE-A-2026-3815-consolidado.pdf" rel="nofollow noopener" target="_blank">Real Decreto 126/2026, de 18 de febrero</a>.</li>
      <li>L&iacute;mites de retenci&oacute;n y tope del 43 %: art&iacute;culos 81 y 85.3 del Reglamento del IRPF, en el <a href="{aeat}" rel="nofollow noopener" target="_blank">algoritmo de retenciones de 2026</a>.</li>
    </ul>
    <p class="reviewed">Revisado el 12 de diciembre de 2026. Informaci&oacute;n general, no asesoramiento.</p>
  </div>
  </section>
"""

PAGES = [
    ("es/irpf-estatal-y-autonomico", "IRPF estatal y autonómico: por qué tu comunidad cambia lo que pagas",
     "Las dos escalas del IRPF en 2026, la estatal del 9,50 % al 24,50 % y la de cada comunidad, con 25.000 euros de base resueltos en Madrid y en Cataluña.", DOS_MITADES),
    ("es/deduccion-590-89-euros", "La deducción de 590,89 euros que aparece en la renta de 2026",
     "Quién tiene derecho a la deducción por obtención de rendimientos del trabajo en 2026, cómo se calculan los 590,89 euros y por qué el umbral es 17.094.", DEDUCCION),
]


def main():
    tpl = io.open(os.path.join(ROOT, "es/index.html"), encoding="utf-8").read()
    header = tpl[tpl.index('<a class="skip"'):tpl.index('<main id="main">')]
    footer = tpl[tpl.index('<footer class="footer">'):]

    for path, title, desc, body in PAGES:
        url = BASE + "/" + path + "/"
        full = art1.head(title, desc, url) + header + '<main id="main">\n<section class="page">\n  <div class="wrap">\n' + body.format(base=BASE, aeat=AEAT, hacienda=HACIENDA, informador=INFORMADOR) + "  </div>\n</section>\n</main>\n\n" + footer
        out = os.path.join(ROOT, path, "index.html")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        if os.path.isfile(out) and io.open(out, encoding="utf-8").read() == full:
            print("unchanged", path)
            continue
        io.open(out, "w", encoding="utf-8").write(full)
        print("wrote", path)


if __name__ == "__main__":
    main()
