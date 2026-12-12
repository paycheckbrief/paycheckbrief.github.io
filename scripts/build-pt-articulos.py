#!/usr/bin/env python3
"""Five Portuguese explainers for the Portugal section.

Run from the repository root:  python3 scripts/build-pt-articulos.py

Every figure is the 2026 figure. The nine bands are those of article 68 of the
Código do IRS as amended by Decreto-Lei n.º 212/2026, de 4 de novembro, which
applies to income obtained in 2026 (12,20 / 15,20 / 20,70 / 23,60 / 30,60 /
34,60 / 43,10 / 44,60 / 48,00 %). Segurança Social 11 % for the worker, the
specific deduction of 4 104 euros, and the solidarity surcharge of 2,5 % above
80 000 euros and 5 % above 250 000.
"""
import io
import os
from decimal import Decimal as D, ROUND_HALF_UP

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://paycheckbrief.github.io"

DL = "https://info.portaldasfinancas.gov.pt/pt/informacao_fiscal/legislacao/diplomas_legislativos/Documents/decreto-lei-212-2026.pdf"
CIRS = "https://info.portaldasfinancas.gov.pt/pt/informacao_fiscal/codigos_tributarios/cirs_rep/pages/irs68.aspx"
SFP = "https://info.portaldasfinancas.gov.pt/pt/apoio_contribuinte/Folhetos_informativos/Documents/SFP-Taxas-2026.pdf"
MINIMO = "https://diariodarepublica.pt/dr/detalhe/decreto-lei/139-2025"
CIRS25 = "https://info.portaldasfinancas.gov.pt/pt/informacao_fiscal/codigos_tributarios/cirs_rep/pages/irs25.aspx"

ESC = [(8342, '0.1220'), (12587, '0.1520'), (17838, '0.2070'), (23089, '0.2360'),
       (29397, '0.3060'), (43090, '0.3460'), (46566, '0.4310'), (86634, '0.4460'),
       (None, '0.4800')]


def calc(gross):
    g = D(gross)
    ss = D('0.11') * g
    ded = max(D(4104), ss)
    col = g - ded
    irs = D(0)
    prev = D(0)
    for lim, rate in ESC:
        top = min(col, D(lim)) if lim else col
        if top > prev:
            irs += D(rate) * (top - prev)
        prev = top
        if lim and col <= lim:
            break
    sob = D('0.025') * max(D(0), min(col, D(250000)) - D(80000)) + D('0.05') * max(D(0), col - D(250000))
    return dict(g=g, ss=ss, ded=ded, col=col, irs=irs, sob=sob, tot=irs + sob, net=g - ss - irs - sob)


def fmt(x, dec=2):
    q = D(x).quantize(D('1.' + '0' * dec), rounding=ROUND_HALF_UP)
    s = '%s' % abs(q)
    w, c = s.split('.') if '.' in s else (s, '')
    groups = []
    while len(w) > 3:
        groups.insert(0, w[-3:])
        w = w[:-3]
    groups.insert(0, w)
    out = ' '.join(groups)
    if c:
        out += ',' + c
    return ('-' if q < 0 else '') + out


def dot(x, dec=2):
    return fmt(x, dec).replace(' ', '.')


def head(title, desc, url):
    return """<!doctype html>
<html lang="pt">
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
<link rel="stylesheet" href="https://paycheckbrief.github.io/assets/style.css?v=329ee220">
<script type="application/ld+json">{{"@context": "https://schema.org", "@type": "Article", "headline": "{title}", "url": "{url}", "inLanguage": "pt", "author": {{"@type": "Person", "name": "Mohamed Ahmed"}}, "dateModified": "2026-12-12", "isPartOf": {{"@type": "WebSite", "name": "Paycheck Brief", "url": "https://paycheckbrief.github.io/"}}}}</script>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-9898064025317595" crossorigin="anonymous"></script>
<script data-goatcounter="https://paychecknerd.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
<script>(function(){{try{{var t=localStorage.getItem("pb-theme");if(t!=="dark"&&t!=="light"){{t="dark";}}document.documentElement.setAttribute("data-theme",t);}}catch(e){{document.documentElement.setAttribute("data-theme","light");}}}})();</script>
</head><body>
""".format(title=title, desc=desc, url=url)

CRUMB = ('  <nav class="crumbs" aria-label="Breadcrumb"><a href="{base}/">In&iacute;cio</a> <span>/</span> '
         '<a href="{base}/countries/">Pa&iacute;ses</a> <span>/</span> <a href="{base}/pt/">Portugal</a> '
         '<span>/</span> <span aria-current="page">{label}</span></nav>')

BYLINE = ('  <div class="byline">Autor: <a href="{base}/author/mohamed-ahmed/">Mohamed Ahmed</a> &middot; '
          'Atualizado <time datetime="2026-12-12">12 de dezembro de 2026</time> &middot; '
          'Verificado no Decreto-Lei n.&ordm; 212/2026 e no C&oacute;digo do IRS</div>')

TAXAS = """
{crumb}
  <h1>IRS 2026: as nove taxas depois do Decreto-Lei 212/2026</h1>
{byline}
  <p class="lede">A taxa do primeiro escal&atilde;o do IRS em 2026 &eacute; 12,20 por cento, e n&atilde;o os 12,5 por cento do Or&ccedil;amento do Estado. O Decreto-Lei n.&ordm; 212/2026 baixou as taxas dos primeiros seis escal&otilde;es.</p>

  <h2>Porque &eacute; que a tabela mudou</h2>
  <p>O Or&ccedil;amento do Estado para 2026, aprovado pela Lei n.&ordm; 73-A/2025, fixou nove escal&otilde;es com taxas de 12,5 a 48 por cento. Em novembro, o Decreto-Lei n.&ordm; 212/2026 alterou o artigo 68.&ordm; do C&oacute;digo do IRS e baixou as taxas dos seis primeiros.</p>
  <p>O decreto diz que a redu&ccedil;&atilde;o se aplica aos rendimentos obtidos em 2026 e produz efeitos desde 1 de janeiro. Quem usar um folheto ou uma calculadora feita antes de novembro encontra 12,5 por cento e chega a um IRS mais alto do que o devido.</p>
  <p>Os limites dos escal&otilde;es n&atilde;o mudaram. Mudaram as taxas. Os tr&ecirc;s &uacute;ltimos escal&otilde;es ficaram iguais: 43,10, 44,60 e 48,00 por cento.</p>

  <h2>As nove taxas de 2026</h2>
  <p>Cada taxa aplica-se apenas &agrave; fatia do rendimento colet&aacute;vel que cai dentro do escal&atilde;o. O rendimento colet&aacute;vel &eacute; o bruto anual menos a dedu&ccedil;&atilde;o espec&iacute;fica de 4 104 euros, ou menos as contribui&ccedil;&otilde;es &agrave; Seguran&ccedil;a Social quando s&atilde;o superiores a esse valor.</p>
  <div class="tablewrap"><table data-stack>
    <caption>Fonte: Decreto-Lei n.&ordm; 212/2026, de 4 de novembro, que d&aacute; nova reda&ccedil;&atilde;o ao artigo 68.&ordm; do C&oacute;digo do IRS.</caption>
    <thead><tr><th>Rendimento colet&aacute;vel</th><th>Taxa normal</th><th>Taxa m&eacute;dia</th></tr></thead>
    <tbody>
      <tr><td data-label="Rendimento coletável">at&eacute; 8 342 &euro;</td><td data-label="Taxa normal">12,20 %</td><td data-label="Taxa média">12,200 %</td></tr>
      <tr><td data-label="Rendimento coletável">8 342 a 12 587 &euro;</td><td data-label="Taxa normal">15,20 %</td><td data-label="Taxa média">13,212 %</td></tr>
      <tr><td data-label="Rendimento coletável">12 587 a 17 838 &euro;</td><td data-label="Taxa normal">20,70 %</td><td data-label="Taxa média">15,416 %</td></tr>
      <tr><td data-label="Rendimento coletável">17 838 a 23 089 &euro;</td><td data-label="Taxa normal">23,60 %</td><td data-label="Taxa média">17,277 %</td></tr>
      <tr><td data-label="Rendimento coletável">23 089 a 29 397 &euro;</td><td data-label="Taxa normal">30,60 %</td><td data-label="Taxa média">20,136 %</td></tr>
      <tr><td data-label="Rendimento coletável">29 397 a 43 090 &euro;</td><td data-label="Taxa normal">34,60 %</td><td data-label="Taxa média">24,732 %</td></tr>
      <tr><td data-label="Rendimento coletável">43 090 a 46 566 &euro;</td><td data-label="Taxa normal">43,10 %</td><td data-label="Taxa média">26,103 %</td></tr>
      <tr><td data-label="Rendimento coletável">46 566 a 86 634 &euro;</td><td data-label="Taxa normal">44,60 %</td><td data-label="Taxa média">34,658 %</td></tr>
      <tr><td data-label="Rendimento coletável">acima de 86 634 &euro;</td><td data-label="Taxa normal">48,00 %</td><td data-label="Taxa média">&mdash;</td></tr>
    </tbody>
  </table></div>

  <h2>Exemplo: 1 500 euros por m&ecirc;s</h2>
  <p>Mil e quinhentos euros em catorze pagamentos d&atilde;o 21 000 euros de bruto anual. A Seguran&ccedil;a Social &eacute; 2 310 euros. Como a dedu&ccedil;&atilde;o espec&iacute;fica de 4 104 euros &eacute; maior do que essa contribui&ccedil;&atilde;o, aplica-se a dedu&ccedil;&atilde;o fixa e o rendimento colet&aacute;vel fica em 16 896 euros.</p>
  <p>O IRS &eacute; {a_irs} euros: 1 017,72 no primeiro escal&atilde;o, 645,24 no segundo e 891,96 no terceiro. N&atilde;o h&aacute; sobretaxa. O l&iacute;quido anual &eacute; {a_net} euros, ou seja {a_14} euros por m&ecirc;s em catorze pagamentos e {a_12} euros em doze.</p>
  <p>A taxa efetiva &eacute; {a_eff} por cento, mas a taxa marginal &eacute; 20,70 por cento: &eacute; o que se paga pelo pr&oacute;ximo euro de rendimento colet&aacute;vel. S&atilde;o dois n&uacute;meros diferentes e servem para perguntas diferentes.</p>

  <h2>O que a conta n&atilde;o inclui</h2>
  <p>O m&iacute;nimo de exist&ecirc;ncia n&atilde;o est&aacute; inclu&iacute;do, porque o valor de 2026 n&atilde;o foi confirmado numa fonte oficial. Nos rendimentos baixos ele reduz o IRS para abaixo do que esta tabela d&aacute;.</p>
  <p>As dedu&ccedil;&otilde;es &agrave; coleta tamb&eacute;m n&atilde;o est&atilde;o inclu&iacute;das: sa&uacute;de, educa&ccedil;&atilde;o, rendas de casa, lares e PPR baixam o imposto depois de calculado. As taxas dos A&ccedil;ores e da Madeira s&atilde;o diferentes das do continente.</p>

  <h2>Perguntas e respostas</h2>
  <p><strong>Qual &eacute; a taxa mais baixa do IRS em 2026?</strong> 12,20 por cento, sobre os primeiros 8 342 euros de rendimento colet&aacute;vel.</p>
  <p><strong>A taxa mais alta aplica-se a todo o rendimento?</strong> N&atilde;o. Os 48 por cento aplicam-se apenas &agrave; parte que ultrapassa 86 634 euros.</p>
  <p><strong>Porque &eacute; que o recibo mostra outro valor?</strong> Porque a reten&ccedil;&atilde;o na fonte segue as tabelas do Despacho n.&ordm; 233-A/2026 e aproxima o IRS anual, mas n&atilde;o &eacute; o IRS anual.</p>
  <p><strong>Os limites mudaram em 2026?</strong> N&atilde;o. Mudaram as taxas dos seis primeiros escal&otilde;es, por decreto, em novembro.</p>

  <h2>O que pode fazer</h2>
  <p>Verifique a data da tabela que est&aacute; a usar. Se mostrar 12,5 por cento no primeiro escal&atilde;o, &eacute; anterior ao Decreto-Lei n.&ordm; 212/2026 e d&aacute; um IRS mais alto do que o devido.</p>
  <p>A calculadora de sal&aacute;rio l&iacute;quido desta sec&ccedil;&atilde;o j&aacute; usa as taxas de 2026, com 12 ou 14 pagamentos.</p>

  <section id="sources" class="page">
  <div class="wrap">
    <h2>Fontes</h2>
    <ul>
      <li>Decreto-Lei n.&ordm; 212/2026, de 4 de novembro: nova reda&ccedil;&atilde;o do artigo 68.&ordm; do C&oacute;digo do IRS, com as nove taxas de 2026 &mdash; <a href="{dl}" rel="nofollow noopener" target="_blank">portaldasfinancas.gov.pt</a>.</li>
      <li>C&oacute;digo do IRS, artigo 68.&ordm;: tabela das taxas gerais &mdash; <a href="{cirs}" rel="nofollow noopener" target="_blank">portaldasfinancas.gov.pt</a>.</li>
      <li>Autoridade Tribut&aacute;ria, SFP-Taxas-2026: sobretaxa de solidariedade e restantes taxas &mdash; <a href="{sfp}" rel="nofollow noopener" target="_blank">portaldasfinancas.gov.pt</a>.</li>
    </ul>
    <p class="reviewed">Verificado em 12 de dezembro de 2026. Informa&ccedil;&atilde;o geral, n&atilde;o &eacute; aconselhamento fiscal.</p>
  </div>
  </section>
"""

DEDUCAO = """
{crumb}
  <h1>Dedu&ccedil;&atilde;o espec&iacute;fica 2026: 4 104 euros ou as contribui&ccedil;&otilde;es</h1>
{byline}
  <p class="lede">A dedu&ccedil;&atilde;o espec&iacute;fica da categoria A &eacute; de 4 104 euros em 2026. Acima de {cross} euros de bruto anual, passa a valer mais a contribui&ccedil;&atilde;o de 11 por cento para a Seguran&ccedil;a Social.</p>

  <h2>Duas regras, um s&oacute; n&uacute;mero</h2>
  <p>O artigo 25.&ordm; do C&oacute;digo do IRS d&aacute; ao trabalhador por conta de outrem uma dedu&ccedil;&atilde;o espec&iacute;fica de 4 104 euros. A mesma norma diz que, se as contribui&ccedil;&otilde;es obrigat&oacute;rias forem superiores, se deduz o total dessas contribui&ccedil;&otilde;es.</p>
  <p>Como a contribui&ccedil;&atilde;o do trabalhador &eacute; 11 por cento do bruto, as duas regras d&atilde;o o mesmo resultado quando o bruto anual &eacute; {cross} euros: 11 por cento desse valor s&atilde;o exatamente 4 104 euros.</p>
  <p>Abaixo desse valor manda a dedu&ccedil;&atilde;o fixa. Acima, manda a contribui&ccedil;&atilde;o. O valor deduzido nunca &eacute; menor do que 4 104 euros para quem tem rendimento de trabalho.</p>

  <h2>O que muda na pr&aacute;tica</h2>
  <div class="tablewrap"><table data-stack>
    <caption>Fonte: C&oacute;digo do IRS, artigo 25.&ordm;; c&aacute;lculo pr&oacute;prio com a contribui&ccedil;&atilde;o de 11 por cento.</caption>
    <thead><tr><th>Bruto anual</th><th>11 % de contribui&ccedil;&atilde;o</th><th>Dedu&ccedil;&atilde;o aplicada</th><th>Rendimento colet&aacute;vel</th></tr></thead>
    <tbody>
      <tr><td data-label="Bruto anual">21 000 &euro;</td><td data-label="11 % de contribuição">2 310 &euro;</td><td data-label="Dedução aplicada">4 104 &euro;</td><td data-label="Rendimento coletável">16 896 &euro;</td></tr>
      <tr><td data-label="Bruto anual">{cross} &euro;</td><td data-label="11 % de contribuição">4 104 &euro;</td><td data-label="Dedução aplicada">4 104 &euro;</td><td data-label="Rendimento coletável">{cross_col} &euro;</td></tr>
      <tr><td data-label="Bruto anual">42 000 &euro;</td><td data-label="11 % de contribuição">4 620 &euro;</td><td data-label="Dedução aplicada">4 620 &euro;</td><td data-label="Rendimento coletável">37 380 &euro;</td></tr>
      <tr><td data-label="Bruto anual">60 000 &euro;</td><td data-label="11 % de contribuição">6 600 &euro;</td><td data-label="Dedução aplicada">6 600 &euro;</td><td data-label="Rendimento coletável">53 400 &euro;</td></tr>
    </tbody>
  </table></div>
  <p>Num sal&aacute;rio de 42 000 euros, a contribui&ccedil;&atilde;o de 4 620 euros &eacute; 516 euros maior do que a dedu&ccedil;&atilde;o fixa. S&atilde;o 516 euros que saem do rendimento colet&aacute;vel e, na taxa marginal de 34,60 por cento, valem cerca de 179 euros de IRS a menos.</p>

  <h2>A contribui&ccedil;&atilde;o n&atilde;o &eacute; dedut&iacute;vel</h2>
  <p>H&aacute; uma confus&atilde;o frequente neste ponto. A contribui&ccedil;&atilde;o de 11 por cento n&atilde;o &eacute; deduzida ao rendimento como despesa. O que o C&oacute;digo permite &eacute; a dedu&ccedil;&atilde;o espec&iacute;fica, e o seu valor acompanha a contribui&ccedil;&atilde;o s&oacute; porque a lei o manda.</p>
  <p>Na pr&aacute;tica, para quem ganha mais de {cross} euros por ano, o efeito &eacute; parecido com o de uma dedu&ccedil;&atilde;o &agrave; contribui&ccedil;&atilde;o. Para quem ganha menos, o Estado d&aacute; mais do que a contribui&ccedil;&atilde;o: a dedu&ccedil;&atilde;o fixa &eacute; superior.</p>

  <h2>O que fica de fora</h2>
  <p>As contribui&ccedil;&otilde;es de trabalhadores independentes t&ecirc;m regras pr&oacute;prias e uma base de incid&ecirc;ncia trimestral. Tamb&eacute;m n&atilde;o est&atilde;o inclu&iacute;dos os fundos de compensa&ccedil;&atilde;o, os seguros de acidentes de trabalho pagos pela entidade empregadora nem as quotiza&ccedil;&otilde;es sindicais.</p>
  <p>As dedu&ccedil;&otilde;es &agrave; coleta, como sa&uacute;de e educa&ccedil;&atilde;o, entram depois, no c&aacute;lculo final do IRS, e n&atilde;o no rendimento colet&aacute;vel.</p>

  <h2>Perguntas e respostas</h2>
  <p><strong>Quanto &eacute; a dedu&ccedil;&atilde;o espec&iacute;fica em 2026?</strong> 4 104 euros, ou o total das contribui&ccedil;&otilde;es obrigat&oacute;rias quando &eacute; superior.</p>
  <p><strong>Quando &eacute; que a contribui&ccedil;&atilde;o passa a contar mais?</strong> Acima de {cross} euros de bruto anual.</p>
  <p><strong>Preciso de pedir esta dedu&ccedil;&atilde;o?</strong> N&atilde;o. &Eacute; aplicada automaticamente na declara&ccedil;&atilde;o.</p>
  <p><strong>Posso somar a dedu&ccedil;&atilde;o fixa &agrave; contribui&ccedil;&atilde;o?</strong> N&atilde;o. Aplica-se uma ou outra, nunca as duas.</p>
  <p><strong>Isto reduz a sobretaxa de solidariedade?</strong> Sim, porque a sobretaxa incide sobre o rendimento colet&aacute;vel, que j&aacute; vem depois desta dedu&ccedil;&atilde;o.</p>

  <h2>O que pode fazer</h2>
  <p>Veja no recibo de vencimento quanto desconta por m&ecirc;s para a Seguran&ccedil;a Social. Multiplicado por catorze, d&aacute; a contribui&ccedil;&atilde;o anual, e &eacute; esse valor que compara com os 4 104 euros.</p>
  <p>A calculadora de sal&aacute;rio l&iacute;quido aplica a dedu&ccedil;&atilde;o correta para cada sal&aacute;rio, sem ter de escolher &agrave; m&atilde;o.</p>

  <section id="sources" class="page">
  <div class="wrap">
    <h2>Fontes</h2>
    <ul>
      <li>C&oacute;digo do IRS, artigo 25.&ordm;: dedu&ccedil;&atilde;o espec&iacute;fica da categoria A de 4 104 euros, ou o total das contribui&ccedil;&otilde;es obrigat&oacute;rias se forem superiores &mdash; <a href="{cirs25}" rel="nofollow noopener" target="_blank">portaldasfinancas.gov.pt</a>.</li>
      <li>Decreto-Lei n.&ordm; 212/2026, de 4 de novembro: taxas do artigo 68.&ordm; usadas nos exemplos &mdash; <a href="{dl}" rel="nofollow noopener" target="_blank">portaldasfinancas.gov.pt</a>.</li>
      <li>Autoridade Tribut&aacute;ria, SFP-Taxas-2026: taxas contributivas e sobretaxa &mdash; <a href="{sfp}" rel="nofollow noopener" target="_blank">portaldasfinancas.gov.pt</a>.</li>
    </ul>
    <p class="reviewed">Verificado em 12 de dezembro de 2026. Informa&ccedil;&atilde;o geral, n&atilde;o &eacute; aconselhamento fiscal.</p>
  </div>
  </section>
"""

SOBRETAXA = """
{crumb}
  <h1>Sobretaxa de solidariedade 2026: 2,5 por cento acima de 80 000 euros</h1>
{byline}
  <p class="lede">A sobretaxa de solidariedade come&ccedil;a nos 80 000 euros de rendimento colet&aacute;vel. At&eacute; 250 000 s&atilde;o 2,5 por cento, e acima disso 5 por cento.</p>

  <h2>Quando &eacute; que se paga</h2>
  <p>A sobretaxa &eacute; um adicional ao IRS que s&oacute; atinge rendimentos colet&aacute;veis acima de 80 000 euros. N&atilde;o &eacute; um escal&atilde;o: aplica-se ao lado da tabela do artigo 68.&ordm;, sobre a mesma base.</p>
  <p>A base &eacute; o rendimento colet&aacute;vel, ou seja o bruto anual depois da dedu&ccedil;&atilde;o espec&iacute;fica e das dedu&ccedil;&otilde;es que a lei manda fazer. N&atilde;o &eacute; o sal&aacute;rio bruto nem o rendimento l&iacute;quido.</p>
  <p>Entre 80 000 e 250 000 euros paga-se 2,5 por cento sobre a parte que excede 80 000. Acima de 250 000, paga-se 5 por cento sobre a parte que excede 250 000, al&eacute;m dos 2,5 por cento sobre a fatia interm&eacute;dia.</p>

  <h2>Quanto custa em cada n&iacute;vel</h2>
  <div class="tablewrap"><table data-stack>
    <caption>Fonte: C&oacute;digo do IRS, artigo 68.&ordm;-A; c&aacute;lculo pr&oacute;prio.</caption>
    <thead><tr><th>Rendimento colet&aacute;vel</th><th>Sobretaxa anual</th><th>Sobretaxa por m&ecirc;s</th></tr></thead>
    <tbody>
      <tr><td data-label="Rendimento coletável">60 000 &euro;</td><td data-label="Sobretaxa anual">0 &euro;</td><td data-label="Sobretaxa por mês">0 &euro;</td></tr>
      <tr><td data-label="Rendimento coletável">89 000 &euro;</td><td data-label="Sobretaxa anual">225,00 &euro;</td><td data-label="Sobretaxa por mês">16,07 &euro;</td></tr>
      <tr><td data-label="Rendimento coletável">150 000 &euro;</td><td data-label="Sobretaxa anual">1 750,00 &euro;</td><td data-label="Sobretaxa por mês">125,00 &euro;</td></tr>
      <tr><td data-label="Rendimento coletável">300 000 &euro;</td><td data-label="Sobretaxa anual">6 750,00 &euro;</td><td data-label="Sobretaxa por mês">482,14 &euro;</td></tr>
    </tbody>
  </table></div>
  <p>Num rendimento colet&aacute;vel de 89 000 euros, a sobretaxa &eacute; 2,5 por cento de 9 000 euros, ou seja 225 euros no ano. Nos 300 000 euros, s&atilde;o 2,5 por cento de 170 000 mais 5 por cento de 50 000, o que d&aacute; 6 750 euros.</p>

  <h2>N&atilde;o &eacute; o mesmo que a taxa marginal</h2>
  <p>Quem tem 89 000 euros de rendimento colet&aacute;vel j&aacute; paga 44,60 por cento sobre a fatia acima de 46 566. A sobretaxa acrescenta 2,5 pontos percentuais sobre a parte acima de 80 000, o que leva a taxa marginal a cerca de 47,1 por cento nesse intervalo.</p>
  <p>No &uacute;ltimo intervalo, acima de 250 000 euros, a taxa marginal do IRS &eacute; 48 por cento e a sobretaxa acrescenta 5 pontos, o que d&aacute; 53 por cento. &Eacute; o valor mais alto do sistema para rendimentos do trabalho.</p>

  <h2>O que fica de fora</h2>
  <p>As taxas e os limites usados aqui s&atilde;o os do artigo 68.&ordm;-A do C&oacute;digo do IRS. O m&iacute;nimo de exist&ecirc;ncia e as dedu&ccedil;&otilde;es &agrave; coleta baixam o IRS, mas n&atilde;o a sobretaxa, e por isso n&atilde;o entram nesta conta.</p>
  

  <h2>Perguntas e respostas</h2>
  <p><strong>A partir de que valor se paga?</strong> De 80 000 euros de rendimento colet&aacute;vel, n&atilde;o de sal&aacute;rio bruto.</p>
  <p><strong>&Eacute; 2,5 por cento de tudo?</strong> N&atilde;o. &Eacute; 2,5 por cento apenas da parte entre 80 000 e 250 000 euros.</p>
  <p><strong>Um sal&aacute;rio de 100 000 euros brutos paga sobretaxa?</strong> Depende do rendimento colet&aacute;vel. Com 100 000 de bruto e 11 por cento de contribui&ccedil;&atilde;o, o colet&aacute;vel fica em 89 000 e paga 225 euros.</p>
  <p><strong>A sobretaxa &eacute; retida na fonte?</strong> Sim, atrav&eacute;s das tabelas de reten&ccedil;&atilde;o, e acertada na declara&ccedil;&atilde;o anual.</p>

  <h2>O que pode fazer</h2>
  <p>Se est&aacute; perto dos 80 000 euros de rendimento colet&aacute;vel, um aumento pode ativar a sobretaxa. Vale a pena calcular o efeito l&iacute;quido antes de decidir.</p>
  <p>A calculadora de escal&otilde;es do IRS mostra o IRS e a sobretaxa em separado para o seu sal&aacute;rio.</p>

  <section id="sources" class="page">
  <div class="wrap">
    <h2>Fontes</h2>
    <ul>
      <li>C&oacute;digo do IRS, artigo 68.&ordm;-A: sobretaxa de solidariedade de 2,5 por cento entre 80 000 e 250 000 euros e de 5 por cento acima de 250 000 &mdash; <a href="{cirs}" rel="nofollow noopener" target="_blank">portaldasfinancas.gov.pt</a>.</li>
      <li>Autoridade Tribut&aacute;ria, SFP-Taxas-2026: sobretaxa e taxas gerais &mdash; <a href="{sfp}" rel="nofollow noopener" target="_blank">portaldasfinancas.gov.pt</a>.</li>
      <li>Decreto-Lei n.&ordm; 212/2026, de 4 de novembro: taxas do artigo 68.&ordm; aplic&aacute;veis aos rendimentos de 2026 &mdash; <a href="{dl}" rel="nofollow noopener" target="_blank">portaldasfinancas.gov.pt</a>.</li>
    </ul>
    <p class="reviewed">Verificado em 12 de dezembro de 2026. Informa&ccedil;&atilde;o geral, n&atilde;o &eacute; aconselhamento fiscal.</p>
  </div>
  </section>
"""

SUBSIDIOS = """
{crumb}
  <h1>Subs&iacute;dios de f&eacute;rias e de Natal: porque &eacute; que o bruto anual &eacute; catorze vezes o mensal</h1>
{byline}
  <p class="lede">Em Portugal o sal&aacute;rio &eacute; normalmente pago em catorze presta&ccedil;&otilde;es: doze vencimentos e dois subs&iacute;dios. Um sal&aacute;rio de 1 500 euros por m&ecirc;s d&aacute; 21 000 euros de bruto anual, n&atilde;o 18 000.</p>

  <h2>Doze ou catorze</h2>
  <p>A diferen&ccedil;a entre um sal&aacute;rio de 1 500 euros em doze e em catorze pagamentos n&atilde;o est&aacute; no valor mensal, est&aacute; no total anual. Em doze presta&ccedil;&otilde;es s&atilde;o 18 000 euros por ano. Em catorze s&atilde;o 21 000.</p>
  <p>O IRS &eacute; anual e calculado sobre o total. Por isso a mesma mensalidade bruta d&aacute; um IRS diferente conforme o n&uacute;mero de presta&ccedil;&otilde;es, e um l&iacute;quido mensal diferente conforme se divida o total por doze ou por catorze.</p>
  <p>Os subs&iacute;dios entram no rendimento do ano em que s&atilde;o pagos. Um subs&iacute;dio pago em janeiro conta para esse ano, mesmo que diga respeito ao ano anterior.</p>

  <h2>A conta completa para 1 500 euros</h2>
  <div class="tablewrap"><table data-stack>
    <caption>Fonte: C&oacute;digo do IRS, artigo 25.&ordm; e artigo 68.&ordm; na reda&ccedil;&atilde;o do Decreto-Lei n.&ordm; 212/2026; c&aacute;lculo pr&oacute;prio.</caption>
    <thead><tr><th>Rubrica</th><th>14 pagamentos</th><th>12 pagamentos</th></tr></thead>
    <tbody>
      <tr><td data-label="Rubrica">Bruto anual</td><td data-label="14 pagamentos">21 000 &euro;</td><td data-label="12 pagamentos">18 000 &euro;</td></tr>
      <tr><td data-label="Rubrica">Seguran&ccedil;a Social 11 %</td><td data-label="14 pagamentos">2 310 &euro;</td><td data-label="12 pagamentos">1 980 &euro;</td></tr>
      <tr><td data-label="Rubrica">Dedu&ccedil;&atilde;o espec&iacute;fica</td><td data-label="14 pagamentos">4 104 &euro;</td><td data-label="12 pagamentos">4 104 &euro;</td></tr>
      <tr><td data-label="Rubrica">Rendimento colet&aacute;vel</td><td data-label="14 pagamentos">16 896 &euro;</td><td data-label="12 pagamentos">13 896 &euro;</td></tr>
      <tr><td data-label="Rubrica">IRS</td><td data-label="14 pagamentos">{a_irs} &euro;</td><td data-label="12 pagamentos">{b_irs} &euro;</td></tr>
      <tr><td data-label="Rubrica">L&iacute;quido anual</td><td data-label="14 pagamentos">{a_net} &euro;</td><td data-label="12 pagamentos">{b_net} &euro;</td></tr>
      <tr><td data-label="Rubrica">L&iacute;quido por presta&ccedil;&atilde;o</td><td data-label="14 pagamentos">{a_14} &euro;</td><td data-label="12 pagamentos">{b_12} &euro;</td></tr>
    </tbody>
  </table></div>
  <p>O total l&iacute;quido &eacute; maior em catorze pagamentos, porque o bruto &eacute; maior. Mas o valor que cai na conta em cada m&ecirc;s &eacute; menor, porque o mesmo total &eacute; dividido por mais presta&ccedil;&otilde;es.</p>
  <p>A diferen&ccedil;a de l&iacute;quido mensal entre os dois cen&aacute;rios &eacute; de {dif} euros. Quem compara propostas de emprego s&oacute; pelo valor mensal est&aacute; a comparar coisas diferentes.</p>

  <h2>O que muda com os subs&iacute;dios</h2>
  <p>A contribui&ccedil;&atilde;o de 11 por cento para a Seguran&ccedil;a Social incide tamb&eacute;m sobre os subs&iacute;dios, e a reten&ccedil;&atilde;o de IRS aplica-se a cada pagamento. N&atilde;o h&aacute; regime especial s&oacute; por ser subs&iacute;dio.</p>
  <p>Em termos anuais, o efeito &eacute; o mesmo que ganhar o total repartido de outra maneira. Em termos mensais, o subs&iacute;dio funciona como um refor&ccedil;o em meses espec&iacute;ficos, o que muda o or&ccedil;amento de quem vive de m&ecirc;s a m&ecirc;s.</p>

  <h2>O que fica de fora</h2>
  <p>O m&iacute;nimo de exist&ecirc;ncia n&atilde;o est&aacute; inclu&iacute;do, porque o valor de 2026 n&atilde;o foi confirmado numa fonte oficial. Nas pens&otilde;es e nos sal&aacute;rios baixos ele reduz o IRS.</p>
  <p>Pr&eacute;mios, comiss&otilde;es, trabalho suplementar e ajudas de custo n&atilde;o est&atilde;o inclu&iacute;dos. Todos alteram o bruto anual e podem empurrar o rendimento para outro escal&atilde;o.</p>

  <h2>Perguntas e respostas</h2>
  <p><strong>O bruto anual &eacute; sempre catorze vezes o mensal?</strong> S&oacute; quando o contrato prev&ecirc; os dois subs&iacute;dios. Se previr doze pagamentos, o total &eacute; doze vezes.</p>
  <p><strong>Os subs&iacute;dios pagam Seguran&ccedil;a Social?</strong> Sim, a contribui&ccedil;&atilde;o de 11 por cento incide sobre eles.</p>
  <p><strong>Os subs&iacute;dios pagam IRS?</strong> Sim, entram no rendimento anual e a reten&ccedil;&atilde;o aplica-se no momento do pagamento.</p>
  <p><strong>Porque &eacute; que o meu l&iacute;quido mensal parece baixo?</strong> Porque o total anual est&aacute; dividido por catorze presta&ccedil;&otilde;es, e n&atilde;o por doze.</p>

  <h2>O que pode fazer</h2>
  <p>Converta sempre a proposta para bruto anual antes de comparar. &Eacute; o &uacute;nico n&uacute;mero que permite comparar 12, 13 e 14 pagamentos.</p>
  <p>A calculadora de sal&aacute;rio l&iacute;quido desta sec&ccedil;&atilde;o permite escolher 12 ou 14 pagamentos e mostra o l&iacute;quido nas duas &oacute;ticas.</p>

  <section id="sources" class="page">
  <div class="wrap">
    <h2>Fontes</h2>
    <ul>
      <li>C&oacute;digo do IRS, artigo 25.&ordm;: dedu&ccedil;&atilde;o espec&iacute;fica da categoria A &mdash; <a href="{cirs25}" rel="nofollow noopener" target="_blank">portaldasfinancas.gov.pt</a>.</li>
      <li>Decreto-Lei n.&ordm; 212/2026, de 4 de novembro: taxas do artigo 68.&ordm; aplic&aacute;veis aos rendimentos de 2026 &mdash; <a href="{dl}" rel="nofollow noopener" target="_blank">portaldasfinancas.gov.pt</a>.</li>
      <li>Autoridade Tribut&aacute;ria, SFP-Taxas-2026: taxas contributivas e sobretaxa de solidariedade &mdash; <a href="{sfp}" rel="nofollow noopener" target="_blank">portaldasfinancas.gov.pt</a>.</li>
    </ul>
    <p class="reviewed">Verificado em 12 de dezembro de 2026. Informa&ccedil;&atilde;o geral, n&atilde;o &eacute; aconselhamento fiscal.</p>
  </div>
  </section>
"""

BRUTO1500 = """
{crumb}
  <h1>1 500 euros brutos: {a_14} euros l&iacute;quidos</h1>
{byline}
  <p class="lede">Mil e quinhentos euros brutos por m&ecirc;s em catorze pagamentos d&atilde;o {a_14} euros l&iacute;quidos em 2026. O desconto total &eacute; de {a_eff} por cento.</p>

  <h2>Passo a passo</h2>
  <p>O bruto anual &eacute; 21 000 euros, porque s&atilde;o catorze presta&ccedil;&otilde;es de 1 500. A contribui&ccedil;&atilde;o para a Seguran&ccedil;a Social &eacute; 11 por cento, ou seja 2 310 euros, e n&atilde;o &eacute; dedut&iacute;vel ao rendimento.</p>
  <p>A dedu&ccedil;&atilde;o espec&iacute;fica de 4 104 euros &eacute; maior do que a contribui&ccedil;&atilde;o, por isso aplica-se a dedu&ccedil;&atilde;o fixa. O rendimento colet&aacute;vel fica em 16 896 euros.</p>
  <div class="tablewrap"><table data-stack>
    <caption>Fonte: C&oacute;digo do IRS, artigos 25.&ordm; e 68.&ordm; na reda&ccedil;&atilde;o do Decreto-Lei n.&ordm; 212/2026; c&aacute;lculo pr&oacute;prio.</caption>
    <thead><tr><th>Rubrica</th><th>Euro por ano</th></tr></thead>
    <tbody>
      <tr><td data-label="Rubrica">Bruto anual (14 &times; 1 500)</td><td data-label="Euro por ano">21 000,00</td></tr>
      <tr><td data-label="Rubrica">Seguran&ccedil;a Social 11 %</td><td data-label="Euro por ano">2 310,00</td></tr>
      <tr><td data-label="Rubrica">Dedu&ccedil;&atilde;o espec&iacute;fica</td><td data-label="Euro por ano">4 104,00</td></tr>
      <tr><td data-label="Rubrica">Rendimento colet&aacute;vel</td><td data-label="Euro por ano">16 896,00</td></tr>
      <tr><td data-label="Rubrica">IRS (1.&ordm;, 2.&ordm; e 3.&ordm; escal&otilde;es)</td><td data-label="Euro por ano">{a_irs}</td></tr>
      <tr><td data-label="Rubrica">L&iacute;quido anual</td><td data-label="Euro por ano">{a_net}</td></tr>
      <tr><td data-label="Rubrica">L&iacute;quido por m&ecirc;s (14)</td><td data-label="Euro por ano">{a_14}</td></tr>
      <tr><td data-label="Rubrica">L&iacute;quido por m&ecirc;s (12)</td><td data-label="Euro por ano">{a_12}</td></tr>
    </tbody>
  </table></div>
  <p>O IRS de {a_irs} euros resulta de tr&ecirc;s fatias: 1 017,72 euros sobre os primeiros 8 342, 645,24 sobre os 4 245 seguintes e 891,96 sobre os &uacute;ltimos 4 309. N&atilde;o h&aacute; sobretaxa de solidariedade neste n&iacute;vel.</p>

  <h2>Outros sal&aacute;rios</h2>
  <p>A tabela seguinte usa as mesmas regras: 11 por cento de Seguran&ccedil;a Social, dedu&ccedil;&atilde;o espec&iacute;fica de 4 104 euros ou as contribui&ccedil;&otilde;es, nove escal&otilde;es de 2026 e catorze pagamentos.</p>
  <div class="tablewrap"><table data-stack>
    <caption>Fonte: c&aacute;lculo pr&oacute;prio com as taxas de 2026.</caption>
    <thead><tr><th>Bruto por m&ecirc;s</th><th>L&iacute;quido por m&ecirc;s (14)</th><th>Taxa efetiva</th></tr></thead>
    <tbody>
{rows5}
    </tbody>
  </table></div>

  <h2>O que n&atilde;o est&aacute; nesta conta</h2>
  <p>O m&iacute;nimo de exist&ecirc;ncia n&atilde;o est&aacute; inclu&iacute;do, porque o valor de 2026 n&atilde;o foi confirmado numa fonte oficial. Nas pens&otilde;es e nos rendimentos baixos ele reduz o IRS abaixo do valor calculado aqui.</p>
  <p>As dedu&ccedil;&otilde;es &agrave; coleta n&atilde;o est&atilde;o inclu&iacute;das: despesas de sa&uacute;de, educa&ccedil;&atilde;o, rendas de casa, lares e PPR baixam o IRS depois de calculado. O subs&iacute;dio de refei&ccedil;&atilde;o, se existir, tem tratamento pr&oacute;prio e n&atilde;o entra neste bruto.</p>

  <h2>Perguntas e respostas</h2>
  <p><strong>Quanto s&atilde;o 1 500 euros brutos em l&iacute;quido?</strong> {a_14} euros por m&ecirc;s em catorze pagamentos, ou {a_12} euros em doze.</p>
  <p><strong>Quanto vai para o IRS?</strong> {a_irs} euros por ano, antes de dedu&ccedil;&otilde;es &agrave; coleta.</p>
  <p><strong>Porque &eacute; que o recibo mostra outro valor?</strong> Porque a reten&ccedil;&atilde;o na fonte segue as tabelas mensais e aproxima o IRS anual; o acerto faz-se na declara&ccedil;&atilde;o.</p>
  <p><strong>E se receber em doze pagamentos?</strong> O bruto anual cai para 18 000 euros e o l&iacute;quido por presta&ccedil;&atilde;o sobe, porque o IRS &eacute; menor em termos absolutos.</p>

  <h2>O que pode fazer</h2>
  <p>Confirme quantas presta&ccedil;&otilde;es o contrato prev&ecirc; antes de comparar com outra proposta. &Eacute; a diferen&ccedil;a mais frequente entre dois valores mensais parecidos.</p>
  <p>Use a calculadora de sal&aacute;rio l&iacute;quido com o seu valor e o seu n&uacute;mero de pagamentos para ver a conta completa.</p>

  <section id="sources" class="page">
  <div class="wrap">
    <h2>Fontes</h2>
    <ul>
      <li>Decreto-Lei n.&ordm; 212/2026, de 4 de novembro: taxas do artigo 68.&ordm; do C&oacute;digo do IRS aplic&aacute;veis aos rendimentos de 2026 &mdash; <a href="{dl}" rel="nofollow noopener" target="_blank">portaldasfinancas.gov.pt</a>.</li>
      <li>C&oacute;digo do IRS, artigo 25.&ordm;: dedu&ccedil;&atilde;o espec&iacute;fica de 4 104 euros ou as contribui&ccedil;&otilde;es obrigat&oacute;rias &mdash; <a href="{cirs25}" rel="nofollow noopener" target="_blank">portaldasfinancas.gov.pt</a>.</li>
      <li>Autoridade Tribut&aacute;ria, SFP-Taxas-2026: taxas contributivas e sobretaxa &mdash; <a href="{sfp}" rel="nofollow noopener" target="_blank">portaldasfinancas.gov.pt</a>.</li>
    </ul>
    <p class="reviewed">Verificado em 12 de dezembro de 2026. Informa&ccedil;&atilde;o geral, n&atilde;o &eacute; aconselhamento fiscal.</p>
  </div>
  </section>
"""


def main():
    a = calc(21000)
    b = calc(18000)
    cross = D(4104) / D('0.11')
    rows5 = []
    for m in (1000, 1500, 2000, 2500, 3000):
        r = calc(m * 14)
        rows5.append('      <tr><td data-label="Bruto por mês">%s &euro;</td>'
                     '<td data-label="Líquido por mês (14)">%s &euro;</td>'
                     '<td data-label="Taxa efetiva">%s %%</td></tr>'
                     % (dot(m), dot(r['net'] / 14), dot((r['ss'] + r['irs']) / D(m * 14) * 100)))
    nums = dict(
        a_irs=fmt(a['irs']), a_net=fmt(a['net']), a_14=fmt(a['net'] / 14), a_12=fmt(a['net'] / 12),
        a_eff=fmt((a['ss'] + a['irs']) / D(21000) * 100),
        b_irs=fmt(b['irs']), b_net=fmt(b['net']), b_12=fmt(b['net'] / 12),
        cross=fmt(cross), cross_col=fmt(cross - D(4104)),
        dif=fmt(b['net'] / 12 - a['net'] / 14), rows5='\n'.join(rows5),
    )
    links = dict(base=BASE, dl=DL, cirs=CIRS, cirs25=CIRS25, sfp=SFP, minimo=MINIMO)
    links.update(nums)
    pages = [
        ("pt/irs-2026-taxas", "IRS 2026: as nove taxas depois do Decreto-Lei 212/2026",
         "As taxas do IRS em 2026 são 12,20 / 15,20 / 20,70 / 23,60 / 30,60 / 34,60 / 43,10 / 44,60 / 48,00 por cento. O Decreto-Lei n.º 212/2026 baixou os seis primeiros escalões e o exemplo de 1 500 euros mostra a conta.",
         TAXAS, "IRS 2026: as nove taxas"),
        ("pt/deducao-especifica-2026", "Dedução específica 2026: 4 104 euros ou as contribuições",
         "A dedução específica da categoria A é de 4 104 euros em 2026. Acima de 37 309,09 euros de bruto anual passa a valer a contribuição de 11 por cento para a Segurança Social.",
         DEDUCAO, "Dedução específica 2026"),
        ("pt/sobretaxa-solidariedade-2026", "Sobretaxa de solidariedade 2026: 2,5 % acima de 80 000 euros",
         "A sobretaxa de solidariedade começa nos 80 000 euros de rendimento coletável: 2,5 por cento até 250 000 e 5 por cento acima disso, com exemplos em euros.",
         SOBRETAXA, "Sobretaxa de solidariedade 2026"),
        ("pt/subsidios-ferias-e-natal-2026", "Subsídios de férias e de Natal: o bruto anual é catorze vezes o mensal",
         "Em Portugal o salário é pago em catorze prestações, e o IRS é anual. Um salário de 1 500 euros dá 21 000 euros de bruto anual e 1 152,51 euros líquidos por mês.",
         SUBSIDIOS, "Subsídios de férias e de Natal"),
        ("pt/1500-euros-brutos-liquido", "1 500 euros brutos: 1 152,51 euros líquidos",
         "Mil e quinhentos euros brutos por mês dão 1 152,51 euros líquidos em 2026, com Segurança Social de 11 por cento, dedução específica de 4 104 euros e IRS de 2 554,93 euros.",
         BRUTO1500, "1 500 euros brutos"),
    ]
    tpl = io.open(os.path.join(ROOT, "pt/index.html"), encoding="utf-8").read()
    header = tpl[tpl.index('<a class="skip"'):tpl.index('<main id="main">')]
    footer = tpl[tpl.index('<footer class="footer">'):]
    for path, title, desc, body, label in pages:
        url = BASE + "/" + path + "/"
        full = (head(title, desc, url) + header + '<main id="main">\n<section class="page">\n  <div class="wrap">\n'
                + body.format(crumb=CRUMB.format(base=BASE, label=label), byline=BYLINE.format(base=BASE), **links)
                + "  </div>\n</section>\n</main>\n\n" + footer)
        out = os.path.join(ROOT, path, "index.html")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        if os.path.isfile(out) and io.open(out, encoding="utf-8").read() == full:
            print("unchanged", path)
            continue
        io.open(out, "w", encoding="utf-8").write(full)
        print("wrote", path)
    print("numbers:", nums['a_irs'], nums['a_net'], nums['a_14'], nums['a_12'], nums['a_eff'],
          '| b:', nums['b_irs'], nums['b_net'], nums['b_12'], '| cross', nums['cross'], nums['cross_col'], '| dif', nums['dif'])


if __name__ == "__main__":
    main()
