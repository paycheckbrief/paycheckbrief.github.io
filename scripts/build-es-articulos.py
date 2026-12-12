#!/usr/bin/env python3
"""Two Spanish explainers: how the retention is worked out, and the contribution bases.

Run from the repository root:  python3 scripts/build-es-articulos.py

Every figure is the 2026 figure already sourced on the Spain pages: Orden
PJC/297/2026 for the contribution rates and bases, the AEAT retention algorithm
of 10 September 2026 for the steps, articles 19, 20, 56, 57, 63 and 101 of the
Ley del IRPF for the annual scales and the minimums.
"""
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://paycheckbrief.github.io"
AEAT = "https://sede.agenciatributaria.gob.es/Sede/ayuda/descarga-programas-ayuda/retenciones/ejercicio-2026/ejercicio-2026__.html"

RETENCION = """
  <nav class="crumbs" aria-label="Migas de pan"><a href="{base}/">Inicio</a> <span>/</span> <a href="{base}/countries/">Pa&iacute;ses</a> <span>/</span> <a href="{base}/es/">Espa&ntilde;a</a> <span>/</span> <span aria-current="page">C&oacute;mo se calcula la retenci&oacute;n</span></nav>
  <h1>C&oacute;mo se calcula la retenci&oacute;n del IRPF en 2026</h1>
  <div class="byline">
      <span>Por <a href="{base}/author/mohamed-ahmed/">Mohamed Ahmed</a></span>
      <span>Actualizado el <time datetime="2026-12-12">12 de diciembre de 2026</time></span>
    </div>
  <p class="lede">Tu empresa no elige el porcentaje que te quitan cada mes. Lo calcula una f&oacute;rmula de siete pasos que depende de tu sueldo y de tu familia.</p>

  <h2>De d&oacute;nde sale el porcentaje</h2>
  <p>La retenci&oacute;n es un pago a cuenta del impuesto. No es el impuesto que vas a pagar cuando cierres el a&ntilde;o. Tu empresa la calcula cada mes y la ingresa en Hacienda en tu nombre, usando tu n&oacute;mina como punto de partida.</p>
  <p>El procedimiento est&aacute; en el art&iacute;culo 82 del Reglamento del IRPF y en el algoritmo que la Agencia Tributaria publica cada septiembre. Los dos trabajan con tu retribuci&oacute;n anual completa, no con la n&oacute;mina de ese mes en concreto.</p>
  <p>De ah&iacute; salen siete operaciones. Se hacen siempre en el mismo orden, y cambiar el orden cambia el resultado.</p>

  <h2>Paso 1: la retribuci&oacute;n del a&ntilde;o</h2>
  <p>Se suman el salario, los complementos y las pagas extras que vas a cobrar durante todo el a&ntilde;o. Si tienes retribuci&oacute;n en especie, como un coche de empresa o un seguro m&eacute;dico, se a&ntilde;ade la valoraci&oacute;n que le da Hacienda.</p>
  <p>Es la cifra que figura en tu contrato como bruto anual, con las pagas ya dentro de la cuenta. Si tu sueldo cambia a mitad de a&ntilde;o, la empresa estima lo que vas a cobrar en total.</p>

  <h2>Paso 2: las cotizaciones</h2>
  <p>Del bruto se restan las cotizaciones a la Seguridad Social que van a tu cargo. En un contrato indefinido son el 6,50 % del salario, y esa cantidad no tributa porque ya la has pagado aparte.</p>
  <p>La base de cotizaci&oacute;n tiene un techo de 5.101,20 &euro; al mes. Por encima de ese techo entra la cotizaci&oacute;n de solidaridad, que va del 0,19 al 0,24 % y tambi&eacute;n se resta antes de calcular el impuesto.</p>

  <h2>Paso 3: los 2.000 euros de gastos</h2>
  <p>Hacienda resta 2.000 &euro; fijos por gastos deducibles, sin pedirte ninguna factura ni justificante. Es la cantidad que el art&iacute;culo 19 de la Ley del IRPF concede a cualquier rendimiento del trabajo, sea cual sea tu oficio.</p>
  <p>La cifra sube si te has mudado de municipio por trabajo o si tienes una discapacidad reconocida. La mayor&iacute;a de las n&oacute;minas espa&ntilde;olas se queda en los 2.000 &euro; de siempre.</p>

  <h2>Paso 4: la reducci&oacute;n por rendimientos del trabajo</h2>
  <p>Aqu&iacute; empieza la parte que casi nadie ve cuando mira su n&oacute;mina. La ley resta una cantidad adicional a los sueldos bajos y la va retirando poco a poco a medida que el sueldo sube.</p>
  <p>Se calcula sobre el rendimiento antes de los 2.000 &euro; de gastos, no despu&eacute;s de restarlos. Ese detalle cambia el resultado en los sueldos que rondan los 18.000 &euro; y es el error m&aacute;s com&uacute;n al hacer el c&aacute;lculo a mano.</p>
  <p>Por encima de 19.747,50 &euro; de rendimiento neto, la reducci&oacute;n desaparece del todo. Sin reducci&oacute;n, el c&aacute;lculo se queda en la escala y en el m&iacute;nimo personal, sin nada m&aacute;s que restar.</p>
  <div class="tablewrap"><table data-stack>
    <caption>Fuente: art&iacute;culo 20 de la Ley del IRPF y algoritmo de retenciones de 2026.</caption>
    <thead><tr><th>Rendimiento neto</th><th>Reducci&oacute;n</th></tr></thead>
    <tbody>
      <tr><td data-label="Rendimiento neto">Hasta 14.852 &euro;</td><td data-label="Reducci&oacute;n">7.302 &euro;</td></tr>
      <tr><td data-label="Rendimiento neto">De 14.852 a 17.673,52 &euro;</td><td data-label="Reducci&oacute;n">7.302 menos 1,75 por cada euro de m&aacute;s</td></tr>
      <tr><td data-label="Rendimiento neto">De 17.673,52 a 19.747,50 &euro;</td><td data-label="Reducci&oacute;n">2.364,34 menos 1,14 por cada euro de m&aacute;s</td></tr>
      <tr><td data-label="Rendimiento neto">M&aacute;s de 19.747,50 &euro;</td><td data-label="Reducci&oacute;n">Cero</td></tr>
    </tbody>
  </table></div>

  <h2>Paso 5: la escala de retenci&oacute;n</h2>
  <p>La base que queda despu&eacute;s de esos cuatro pasos se pasa por una escala que no es la del impuesto anual. Tiene seis tramos y el tipo m&aacute;s alto llega al 47 % para las rentas muy altas.</p>
  <p>Cada tramo se aplica solo a la parte de la base que cae dentro de &eacute;l, igual que en la declaraci&oacute;n. Un sueldo de 30.000 &euro; no paga el 30 % de todo, sino el 19 % de los primeros 12.450 &euro; y as&iacute; hacia arriba.</p>
  <div class="tablewrap"><table data-stack>
    <caption>Fuente: art&iacute;culo 101 de la Ley del IRPF, escala de retenci&oacute;n de 2026.</caption>
    <thead><tr><th>Base hasta</th><th>Tipo</th></tr></thead>
    <tbody>
      <tr><td data-label="Base hasta">12.450 &euro;</td><td data-label="Tipo">19 %</td></tr>
      <tr><td data-label="Base hasta">20.200 &euro;</td><td data-label="Tipo">24 %</td></tr>
      <tr><td data-label="Base hasta">35.200 &euro;</td><td data-label="Tipo">30 %</td></tr>
      <tr><td data-label="Base hasta">60.000 &euro;</td><td data-label="Tipo">37 %</td></tr>
      <tr><td data-label="Base hasta">300.000 &euro;</td><td data-label="Tipo">45 %</td></tr>
      <tr><td data-label="Base hasta">En adelante</td><td data-label="Tipo">47 %</td></tr>
    </tbody>
  </table></div>

  <h2>Paso 6: el m&iacute;nimo personal</h2>
  <p>La misma escala se aplica ahora al m&iacute;nimo personal, que son 5.550 &euro; para cualquier contribuyente en 2026. Esa segunda cuota se resta de la primera, y lo que queda es la retenci&oacute;n del a&ntilde;o.</p>
  <p>El efecto pr&aacute;ctico es que los primeros 5.550 &euro; de renta no tributan en la n&oacute;mina. Con hijos a cargo el m&iacute;nimo sube, la cuota que se resta es mayor y la retenci&oacute;n baja.</p>

  <h2>Paso 7: el l&iacute;mite del 43 %</h2>
  <p>Para retribuciones de hasta 35.200 &euro;, la cuota no puede pasar del 43 % de la diferencia con el m&iacute;nimo excluido de retenci&oacute;n. El l&iacute;mite existe para que los sueldos bajos no adelanten al Estado m&aacute;s de lo que van a deber en la declaraci&oacute;n.</p>
  <p>Con 20.000 &euro; y sin hijos, la escala dar&iacute;a una cuota de 2.044 &euro;. El l&iacute;mite la deja en 1.205 &euro;, que es el 43 % de los 2.803 &euro; que pasan del umbral de 17.197 &euro;. La mitad, m&aacute;s o menos.</p>
  <p>Este es el paso que m&aacute;s se olvida. En la declaraci&oacute;n se devuelve lo adelantado de m&aacute;s, pero el dinero ha estado fuera de tu cuenta doce meses.</p>

  <h2>Un sueldo de 24.000 euros, n&uacute;mero a n&uacute;mero</h2>
  <p>Casado, con un c&oacute;nyuge sin rentas propias, contrato indefinido y doce pagas. As&iacute; se aplican los siete pasos a un sueldo de 24.000 &euro; al a&ntilde;o con los tipos que acabas de ver.</p>
  <p>La situaci&oacute;n familiar decide el &uacute;ltimo paso: el l&iacute;mite excluyente es de 15.876 &euro; para un soltero sin hijos y de 17.197 &euro; en este caso, con c&oacute;nyuge sin rentas por encima de 1.500 &euro;. El ejemplo usa el segundo.</p>
  <div class="tablewrap"><table data-stack>
    <caption>C&aacute;lculo propio con la escala y el l&iacute;mite del art&iacute;culo 85.3 del Reglamento del IRPF.</caption>
    <thead><tr><th>Concepto</th><th>Importe</th></tr></thead>
    <tbody>
      <tr><td data-label="Concepto">Retribuci&oacute;n anual</td><td data-label="Importe">24.000 &euro;</td></tr>
      <tr><td data-label="Concepto">Cotizaciones (6,50 %)</td><td data-label="Importe">&minus;1.560 &euro;</td></tr>
      <tr><td data-label="Concepto">Rendimiento neto</td><td data-label="Importe">22.440 &euro;</td></tr>
      <tr><td data-label="Concepto">Reducci&oacute;n por rendimientos</td><td data-label="Importe">0 &euro;</td></tr>
      <tr><td data-label="Concepto">Gastos deducibles</td><td data-label="Importe">&minus;2.000 &euro;</td></tr>
      <tr><td data-label="Concepto">Base para el tipo</td><td data-label="Importe">20.440 &euro;</td></tr>
      <tr><td data-label="Concepto">Cuota de la escala</td><td data-label="Importe">4.298 &euro;</td></tr>
      <tr><td data-label="Concepto">Cuota del m&iacute;nimo (5.550 &euro;)</td><td data-label="Importe">&minus;1.055 &euro;</td></tr>
      <tr><td data-label="Concepto">L&iacute;mite del 43 %</td><td data-label="Importe">2.925 &euro;</td></tr>
      <tr><td data-label="Concepto">Retenci&oacute;n del a&ntilde;o</td><td data-label="Importe">2.925 &euro;</td></tr>
      <tr><td data-label="Concepto">Retenci&oacute;n mensual</td><td data-label="Importe">244 &euro;</td></tr>
    </tbody>
  </table></div>
  <p>F&iacute;jate en la fila del l&iacute;mite, porque es donde se decide la n&oacute;mina de cada mes. La escala daba 3.243 &euro; y el l&iacute;mite la deja en 2.925 &euro;, porque el 43 % de los 6.803 &euro; que pasan del umbral es menos.</p>
  <p>La diferencia entre los dos n&uacute;meros, 318 &euro;, es lo que habr&iacute;as adelantado de m&aacute;s sin ese paso. El tipo final es del 12,19 %. Est&aacute; muy lejos del 30 % del tramo m&aacute;s alto al que llega la base, y esa distancia es lo que m&aacute;s sorprende de una n&oacute;mina espa&ntilde;ola.</p>

  <h2>Cu&aacute;ndo no hay retenci&oacute;n</h2>
  <p>Por debajo de ciertos importes, la empresa no retiene nada y tu n&oacute;mina llega &iacute;ntegra a la cuenta. El umbral depende de tu situaci&oacute;n familiar y del n&uacute;mero de hijos que tengas a cargo.</p>
  <p>Un soltero sin hijos no tiene retenci&oacute;n por debajo de 17.197 &euro; de retribuci&oacute;n anual. Con un hijo el umbral sube a 18.130 &euro;, y con dos o m&aacute;s llega a 19.262 &euro;. Son cifras de bruto.</p>
  <div class="tablewrap"><table data-stack>
    <caption>Fuente: tabla 1 del algoritmo de retenciones de 2026, art&iacute;culo 81 del Reglamento del IRPF.</caption>
    <thead><tr><th>Situaci&oacute;n</th><th>Sin hijos</th><th>Un hijo</th><th>Dos o m&aacute;s</th></tr></thead>
    <tbody>
      <tr><td data-label="Situaci&oacute;n">Soltero, viudo, divorciado o separado</td><td data-label="Sin hijos">17.197 &euro;</td><td data-label="Un hijo">18.130 &euro;</td><td data-label="Dos o m&aacute;s">19.262 &euro;</td></tr>
      <tr><td data-label="Situaci&oacute;n">Casado con c&oacute;nyuge sin rentas</td><td data-label="Sin hijos">Sin l&iacute;mite</td><td data-label="Un hijo">17.644 &euro;</td><td data-label="Dos o m&aacute;s">18.694 &euro;</td></tr>
      <tr><td data-label="Situaci&oacute;n">Otras situaciones</td><td data-label="Sin hijos">15.876 &euro;</td><td data-label="Un hijo">16.342 &euro;</td><td data-label="Dos o m&aacute;s">16.867 &euro;</td></tr>
    </tbody>
  </table></div>
  <p>Los umbrales son de retribuci&oacute;n bruta, no de base para el tipo. Si tu sueldo est&aacute; justo en el l&iacute;mite, un peque&ntilde;o complemento puede hacer que la empresa empiece a retenerte.</p>

  <h2>Preguntas frecuentes</h2>
  <p><strong>&iquest;Por qu&eacute; mi compa&ntilde;ero retiene menos con el mismo sueldo?</strong> Porque el c&aacute;lculo no mira solo el sueldo: mira tambi&eacute;n los hijos, la discapacidad, la edad y las rentas que tengas fuera de la n&oacute;mina.</p>
  <p><strong>&iquest;La retenci&oacute;n es lo que pago al a&ntilde;o?</strong> No, es una estimaci&oacute;n que se ajusta despu&eacute;s en la declaraci&oacute;n. All&iacute; entra la escala auton&oacute;mica y se aplican las deducciones que te correspondan por vivienda, donativos o hijos.</p>
  <p><strong>&iquest;Puedo cambiarla?</strong> Puedes pedir a la empresa que revise tu situaci&oacute;n con el modelo 145 si ha cambiado algo en tu vida. Lo que no puedes es elegir un porcentaje a tu gusto.</p>
  <p><strong>&iquest;Qu&eacute; pasa si tengo dos pagadores?</strong> Cada uno calcula la retenci&oacute;n por su cuenta y ninguno sabe del otro, as&iacute; que los dos aplican el m&iacute;nimo personal. Por eso muchas declaraciones con dos pagadores salen a pagar.</p>

  <h2>Qu&eacute; hacer con esto</h2>
  <p>Coge tu n&oacute;mina y comprueba tres cifras: el bruto anual, las cotizaciones y el tipo de retenci&oacute;n. Compara ese tipo con el que sale de la <a href="{base}/es/sueldo-bruto-neto/">calculadora de bruto a neto</a> para tu sueldo exacto.</p>
  <p>Si la diferencia es de m&aacute;s de un punto, revisa si la empresa tiene tu situaci&oacute;n familiar actualizada. Un modelo 145 sin entregar explica casi todas las diferencias que la gente encuentra en enero.</p>

  <section id="sources" class="page">
  <div class="wrap">
    <h2>Fuentes</h2>
    <p>Los siete pasos y los l&iacute;mites: Agencia Tributaria, <a href="{aeat}" rel="nofollow noopener" target="_blank">algoritmo de c&aacute;lculo del tipo de retenci&oacute;n de 2026</a>, versi&oacute;n del 10 de septiembre de 2026.</p>
    <ul>
      <li>Escala de retenci&oacute;n, gastos deducibles, reducci&oacute;n y m&iacute;nimo personal: art&iacute;culos 19, 20, 56, 57 y 101 de la <a href="https://www.boe.es/buscar/act.php?id=BOE-A-2006-20764" rel="nofollow noopener" target="_blank">Ley 35/2006 del IRPF</a>.</li>
      <li>L&iacute;mite del 43 %: art&iacute;culo 85.3 del Reglamento del IRPF, en la redacci&oacute;n del Real Decreto 1039/2022.</li>
      <li>Cotizaciones: Orden PJC/297/2026, de 30 de marzo, publicada en el BOE del 31 de marzo de 2026.</li>
    </ul>
    <p class="reviewed">Revisado el 12 de diciembre de 2026. Informaci&oacute;n general, no asesoramiento fiscal.</p>
  </div>
  </section>
"""

BASES = """
  <nav class="crumbs" aria-label="Migas de pan"><a href="{base}/">Inicio</a> <span>/</span> <a href="{base}/countries/">Pa&iacute;ses</a> <span>/</span> <a href="{base}/es/">Espa&ntilde;a</a> <span>/</span> <span aria-current="page">Bases de cotizaci&oacute;n</span></nav>
  <h1>Bases de cotizaci&oacute;n 2026: m&aacute;xima, m&iacute;nima y solidaridad</h1>
  <div class="byline">
      <span>Por <a href="{base}/author/mohamed-ahmed/">Mohamed Ahmed</a></span>
      <span>Actualizado el <time datetime="2026-12-12">12 de diciembre de 2026</time></span>
    </div>
  <p class="lede">La base de cotizaci&oacute;n no es tu salario bruto. Casi siempre es m&aacute;s alta que el sueldo, y en 2026 tiene un techo de 5.101,20 &euro; al mes.</p>

  <h2>Qu&eacute; entra en la base</h2>
  <p>La base de cotizaci&oacute;n es la cantidad sobre la que se calculan tus cotizaciones. No coincide con lo que cobras, aunque las dos cifras se parezcan mucho en una n&oacute;mina normal de un mes completo y sin complementos.</p>
  <p>Entran el salario, los complementos salariales y la parte proporcional de las pagas extras. Quedan fuera las dietas, los kilometrajes y las indemnizaciones, que tienen su propio r&eacute;gimen y sus propios l&iacute;mites.</p>
  <p>La regla general est&aacute; en el art&iacute;culo 147 de la Ley General de la Seguridad Social. La Orden PJC/297/2026 la aplica cada enero con las cuant&iacute;as del a&ntilde;o.</p>

  <h2>La prorrata de las pagas extras</h2>
  <p>Si cobras dos pagas extras al a&ntilde;o, su importe se reparte entre los doce meses para calcular la base de cada uno. Por eso la base de enero es m&aacute;s alta que el sueldo que aparece en la primera n&oacute;mina del a&ntilde;o.</p>
  <p>Un sueldo de 30.000 &euro; en catorce pagas son 2.142,86 &euro; por paga. Cada mes cotizas por 2.142,86 m&aacute;s 357,14 de prorrata, es decir, por 2.500 &euro; exactos.</p>
  <p>Ese reparto no cambia el total del a&ntilde;o, pero s&iacute; cambia la base de cada mes. Y con ella cambia la cotizaci&oacute;n que te descuentan en la n&oacute;mina cada mes.</p>
  <p>Si la empresa prorratea las pagas extras y las paga cada mes, la base es la misma todos los meses. Si las paga aparte, en junio y en diciembre la n&oacute;mina lleva la paga entera y la base no cambia por eso, porque la prorrata ya estaba dentro desde enero.</p>

  <h2>El techo de 5.101,20 euros</h2>
  <p>Ninguna base pasa de 5.101,20 &euro; al mes, que son 61.214,40 &euro; al a&ntilde;o. Por encima de esa cifra la cotizaci&oacute;n ordinaria deja de crecer. El sueldo sigue subiendo y la cotizaci&oacute;n no.</p>
  <p>Desde 2026 hay una excepci&oacute;n a ese techo. La cotizaci&oacute;n de solidaridad se aplica solo a la parte de retribuci&oacute;n que supera la base m&aacute;xima, con los tipos que ves en la tabla.</p>
  <div class="tablewrap"><table data-stack>
    <caption>Fuente: art&iacute;culo 17 de la Orden PJC/297/2026, de 30 de marzo.</caption>
    <thead><tr><th>Parte de la retribuci&oacute;n mensual</th><th>Trabajador</th><th>Empresa</th></tr></thead>
    <tbody>
      <tr><td data-label="Parte">De 5.101,21 a 5.611,32 &euro;</td><td data-label="Trabajador">0,19 %</td><td data-label="Empresa">0,96 %</td></tr>
      <tr><td data-label="Parte">De 5.611,33 a 7.651,80 &euro;</td><td data-label="Trabajador">0,21 %</td><td data-label="Empresa">1,04 %</td></tr>
      <tr><td data-label="Parte">M&aacute;s de 7.651,80 &euro;</td><td data-label="Trabajador">0,24 %</td><td data-label="Empresa">1,22 %</td></tr>
    </tbody>
  </table></div>
  <p>Con un sueldo de 100.000 &euro; al a&ntilde;o, la solidaridad te cuesta 82,68 &euro; repartidos entre los doce meses. Es poco al lado del IRPF, pero es la raz&oacute;n por la que la cotizaci&oacute;n de 100.000 ya no es id&eacute;ntica a la de 80.000.</p>

  <h2>Los suelos por grupo de cotizaci&oacute;n</h2>
  <p>Cada grupo profesional tiene una base m&iacute;nima, y si tu salario real queda por debajo, cotizas por el m&iacute;nimo del grupo. El suelo no depende de las horas que trabajes cada d&iacute;a.</p>
  <div class="tablewrap"><table data-stack>
    <caption>Fuente: art&iacute;culo 3 de la Orden PJC/297/2026.</caption>
    <thead><tr><th>Grupo</th><th>Base m&iacute;nima al mes</th></tr></thead>
    <tbody>
      <tr><td data-label="Grupo">1. Ingenieros y licenciados</td><td data-label="Base m&iacute;nima al mes">1.989,30 &euro;</td></tr>
      <tr><td data-label="Grupo">2. Ingenieros t&eacute;cnicos y ayudantes titulados</td><td data-label="Base m&iacute;nima al mes">1.649,70 &euro;</td></tr>
      <tr><td data-label="Grupo">3. Jefes administrativos y de taller</td><td data-label="Base m&iacute;nima al mes">1.435,20 &euro;</td></tr>
      <tr><td data-label="Grupo">4 a 7. Ayudantes, oficiales, subalternos y auxiliares</td><td data-label="Base m&iacute;nima al mes">1.424,40 &euro;</td></tr>
    </tbody>
  </table></div>
  <p>El suelo de los grupos 4 a 7 coincide con el salario m&iacute;nimo m&aacute;s un sexto. Con el SMI de 2026 en 1.221 &euro; al mes, la base m&iacute;nima de esos cuatro grupos queda en 1.424,40 &euro;. No depende del convenio.</p>

  <h2>Qu&eacute; queda fuera de la base</h2>
  <p>Las dietas y los gastos de viaje no cotizan si est&aacute;n dentro de los l&iacute;mites legales. Tampoco las indemnizaciones por despido, hasta la cuant&iacute;a que marca la ley para cada tipo de contrato.</p>
  <p>La retribuci&oacute;n en especie s&iacute; entra, con la valoraci&oacute;n que le da Hacienda cada a&ntilde;o. Un coche de empresa o un seguro m&eacute;dico pagado por la empresa suman base aunque no lleguen nunca a tu cuenta.</p>
  <p>Por eso dos personas con el mismo bruto pueden cotizar por cantidades distintas. Una cobra todo en dinero. La otra cobra una parte en especie cada mes, y esa parte tambi&eacute;n cotiza.</p>

  <h2>Un sueldo de 30.000 euros, paso a paso</h2>
  <p>Doce pagas, contrato indefinido y sin complementos de ning&uacute;n tipo. La base de cada mes es de 2.500 &euro;, y la cotizaci&oacute;n que te corresponde queda as&iacute;.</p>
  <div class="tablewrap"><table data-stack>
    <caption>C&aacute;lculo propio con los tipos de los art&iacute;culos 4 y 33 de la Orden PJC/297/2026.</caption>
    <thead><tr><th>Concepto</th><th>Tipo</th><th>Importe al mes</th></tr></thead>
    <tbody>
      <tr><td data-label="Concepto">Contingencias comunes</td><td data-label="Tipo">4,70 %</td><td data-label="Importe al mes">117,50 &euro;</td></tr>
      <tr><td data-label="Concepto">Desempleo</td><td data-label="Tipo">1,55 %</td><td data-label="Importe al mes">38,75 &euro;</td></tr>
      <tr><td data-label="Concepto">Formaci&oacute;n profesional</td><td data-label="Tipo">0,10 %</td><td data-label="Importe al mes">2,50 &euro;</td></tr>
      <tr><td data-label="Concepto">Mecanismo de equidad intergeneracional</td><td data-label="Tipo">0,15 %</td><td data-label="Importe al mes">3,75 &euro;</td></tr>
      <tr><td data-label="Concepto">Total</td><td data-label="Tipo">6,50 %</td><td data-label="Importe al mes">162,50 &euro;</td></tr>
    </tbody>
  </table></div>

  <h2>Preguntas frecuentes</h2>
  <p><strong>&iquest;Por qu&eacute; mi base es mayor que mi sueldo?</strong> Porque incluye la prorrata de las pagas extras. Si cobras dos pagas al a&ntilde;o, un sexto de tu retribuci&oacute;n se reparte entre los doce meses del a&ntilde;o.</p>
  <p><strong>&iquest;Puedo cotizar por m&aacute;s de la base m&aacute;xima?</strong> Como asalariado no puedes elegir la base de cotizaci&oacute;n. Solo entra la cotizaci&oacute;n de solidaridad sobre el exceso, con los tipos de la tabla de arriba.</p>
  <p><strong>&iquest;La base es lo mismo que el bruto de la n&oacute;mina?</strong> No, y la diferencia importa para tu pensi&oacute;n. El bruto es lo que devengas; la base es lo que se usa para cotizar, con la prorrata dentro y las dietas fuera.</p>
  <p><strong>&iquest;Qu&eacute; pasa si trabajo a tiempo parcial?</strong> La base se calcula igual, sobre la retribuci&oacute;n real, con los mismos suelos por grupo y las reglas propias del trabajo a tiempo parcial.</p>

  <h2>Qu&eacute; hacer con esto</h2>
  <p>Busca en tu n&oacute;mina la l&iacute;nea de base de cotizaci&oacute;n y comp&aacute;rala con tu bruto del mes. La diferencia debe ser exactamente la prorrata de las pagas extras, ni un euro m&aacute;s ni uno menos.</p>
  <p>Si la base es m&aacute;s baja que el bruto sin pagas, revisa qu&eacute; conceptos est&aacute; dejando fuera la empresa. Una dieta mal aplicada reduce tu base hoy y tu pensi&oacute;n ma&ntilde;ana.</p>

  <section id="sources" class="page">
  <div class="wrap">
    <h2>Fuentes</h2>
    <p>Las bases y los tipos de 2026: Orden PJC/297/2026, de 30 de marzo, <a href="https://www.boe.es/buscar/doc.php?id=BOE-A-2026-7296" rel="nofollow noopener" target="_blank">publicada en el BOE del 31 de marzo de 2026</a>.</p>
    <ul>
      <li>Base de cotizaci&oacute;n y conceptos que entran: art&iacute;culo 147 del <a href="https://www.boe.es/buscar/act.php?id=BOE-A-2015-11724" rel="nofollow noopener" target="_blank">texto refundido de la Ley General de la Seguridad Social</a>.</li>
      <li>Topes, bases m&iacute;nimas y tipos: art&iacute;culos 2, 3, 4 y 33 de la Orden PJC/297/2026.</li>
      <li>Cotizaci&oacute;n de solidaridad: art&iacute;culo 17 de la misma orden, y art&iacute;culo 19 bis de la Ley General de la Seguridad Social.</li>
      <li>SMI 2026: <a href="https://www.boe.es/buscar/pdf/2026/BOE-A-2026-3815-consolidado.pdf" rel="nofollow noopener" target="_blank">Real Decreto 126/2026, de 18 de febrero</a>.</li>
    </ul>
    <p class="reviewed">Revisado el 12 de diciembre de 2026. Informaci&oacute;n general, no asesoramiento.</p>
  </div>
  </section>
"""

PAGES = [
    ("es/como-se-calcula-la-retencion-irpf", "Cómo se calcula la retención del IRPF en 2026",
     "Los siete pasos del cálculo de la retención del IRPF en 2026, con la reducción, la escala, el mínimo personal y el límite del 43 %, y un sueldo de 24.000 euros resuelto.", RETENCION),
    ("es/bases-de-cotizacion-2026", "Bases de cotización 2026: máxima, mínima y solidaridad",
     "La base de cotización de 2026: qué entra, la prorrata de las pagas extras, el techo de 5.101,20 euros, los suelos por grupo y la cotización de solidaridad.", BASES),
]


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
<script type="application/ld+json">{{"@context": "https://schema.org", "@type": "Article", "headline": "{title}", "url": "{url}", "inLanguage": "es", "author": {{"@type": "Person", "name": "Mohamed Ahmed"}}, "dateModified": "2026-12-12", "isPartOf": {{"@type": "WebSite", "name": "Paycheck Brief", "url": "https://paycheckbrief.github.io/"}}}}</script>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-9898064025317595" crossorigin="anonymous"></script>
<script data-goatcounter="https://paychecknerd.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
<script>(function(){{try{{var t=localStorage.getItem("pb-theme");if(t!=="dark"&&t!=="light"){{t="dark";}}document.documentElement.setAttribute("data-theme",t);}}catch(e){{document.documentElement.setAttribute("data-theme","light");}}}})();</script>
</head><body>
""".format(title=title, desc=desc, url=url)


def main():
    tpl = io.open(os.path.join(ROOT, "es/index.html"), encoding="utf-8").read()
    header = tpl[tpl.index('<a class="skip"'):tpl.index('<main id="main">')]
    footer = tpl[tpl.index('<footer class="footer">'):]

    for path, title, desc, body in PAGES:
        url = BASE + "/" + path + "/"
        full = head(title, desc, url) + header + '<main id="main">\n<section class="page">\n  <div class="wrap">\n' + body.format(base=BASE, aeat=AEAT) + "  </div>\n</section>\n</main>\n\n" + footer
        out = os.path.join(ROOT, path, "index.html")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        if os.path.isfile(out) and io.open(out, encoding="utf-8").read() == full:
            print("unchanged", path)
            continue
        io.open(out, "w", encoding="utf-8").write(full)
        print("wrote", path)


if __name__ == "__main__":
    main()
