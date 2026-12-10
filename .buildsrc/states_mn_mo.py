# -*- coding: utf-8 -*-
IRS_STD = ("IRS, tax year 2026 standard deduction: $16,100 single, $32,200 joint &mdash; "
           "https://www.irs.gov/newsroom/working-families-tax-cuts-individuals-and-workers", "irs.gov")
COMMON_SRC = [
    ("IRS, tax year 2026 standard deduction: $16,100 single, $32,200 joint", "https://www.irs.gov/newsroom/working-families-tax-cuts-individuals-and-workers", "irs.gov"),
    ("IRS Revenue Procedure 2025-32, the 2026 federal rate schedules", "https://www.irs.gov/pub/irs-drop/rp-25-32.pdf", "irs.gov"),
    ("Social Security Administration, contribution and benefit base: $184,500 for 2026", "https://www.ssa.gov/oact/cola/cbb.html", "ssa.gov"),
    ("Illinois Department of Revenue, income tax rates: 4.95% flat since July 1, 2017", "https://tax.illinois.gov/research/taxrates/income.html", "tax.illinois.gov"),
    ("Michigan Department of Treasury, withholding tax information by calendar year: 4.25% and $5,900 for 2026", "https://www.michigan.gov/taxes/business-taxes/withholding/calendar-year-tax-information", "michigan.gov"),
    ("Ohio Department of Taxation, 2026 brackets", "https://tax.ohio.gov/individual/who-must-file/whats-new", "tax.ohio.gov"),
    ("Texas Constitution, Article 8, Section 24-a", "https://statutes.capitol.texas.gov/Docs/CN/htm/CN.8.htm", "statutes.capitol.texas.gov"),
]

MN = {
 'abbr': 'MN', 'name': 'Minnesota', 'slug': 'minnesota', 'slugword': 'minnesota', 'readtime': 6,
 'title': 'Minnesota Paycheck Calculator 2026: 5.35% to 9.85%',
 'meta': 'Minnesota takes $2,557 on a $60,000 salary in 2026, leaving $47,833. The four brackets, the $15,300 standard deduction, and four salaries worked out.',
 'h1': 'Minnesota Paycheck Calculator',
 'lede': 'Minnesota taxes wages on four brackets from 5.35% to 9.85% and subtracts a $15,300 standard deduction for a single filer. A $60,000 salary leaves $47,833 a year, or $1,839.75 every two weeks, after federal income tax, Social Security, Medicare and $2,556.61 of Minnesota income tax.',
 'intro': [
   '<p>Minnesota starts its rate schedule at 5.35%, which is higher than the top rate in most states, and the rate keeps climbing to 9.85% for a single filer above $203,150 of taxable income. At a $60,000 salary only the first two brackets are in play, so the state line lands near 5.7% of taxable income rather than at either headline number.</p>',
   '<p>The deduction is what decides the size of the bill. Minnesota sets its own standard deduction, $15,300 for a single filer in 2026, and moves it every year along with the brackets; the Department of Revenue published both on 16 December 2025, with the brackets 2.369% higher than 2025.</p>',
 ],
 'calcintro': 'The calculator below is the same engine the rest of the site uses, with Minnesota already selected and the 2026 Minnesota figures applied. Change the pay, how often you are paid or your filing status to get your own number; the state figures it uses are the ones sourced further down this page.',
 'pretable': '<p>Minnesota has four rates and the two middle ones do most of the work on an ordinary salary: 5.35% on the first $33,310 of taxable income, then 6.80% up to $109,430. The standard deduction comes off before either rate applies, and Minnesota\u2019s own deduction is smaller than the federal one, so the state line starts on a bigger number than the federal line does.</p>',
 'note': 'Single filer, no children, no pre-tax deductions, the standard deduction, 26 checks. The figures are the output of the same engine as the <a href="/paycheck-calculator/">paycheck calculator</a>. State figures are 2026 only.',
 'caveat': '<p><strong>One caveat on the state column.</strong> Minnesota\u2019s dependent exemption, $5,300 for 2026, is not applied because the table is a single filer with no children. The standard deduction is also limited for high incomes, which this estimate does not model; that limitation starts far above the salaries on this page.</p>',
 'sections': [
  ('how-the-minnesota-tax-is-worked-out', 'How the Minnesota tax is worked out', [
    '<p>Minnesota starts from federal adjusted gross income and subtracts its own standard deduction: $15,300 for a single filer or a married person filing separately, $30,600 for a married couple filing jointly and $23,000 for a head of household in 2026. There is no separate exemption for the filer, only the dependent exemption for children.</p>',
    '<div class="tablewrap"><table class="statetable"><thead><tr><th>Taxable income, single</th><th>Taxable income, married filing jointly</th><th>Rate</th></tr></thead><tbody>'
    '<tr><td data-label="Single">Up to $33,310</td><td data-label="Joint">Up to $48,700</td><td data-label="Rate">5.35%</td></tr>'
    '<tr><td data-label="Single">$33,311 &ndash; $109,430</td><td data-label="Joint">$48,701 &ndash; $193,480</td><td data-label="Rate">6.80%</td></tr>'
    '<tr><td data-label="Single">$109,431 &ndash; $203,150</td><td data-label="Joint">$193,481 &ndash; $337,930</td><td data-label="Rate">7.85%</td></tr>'
    '<tr><td data-label="Single">$203,151 and over</td><td data-label="Joint">$337,931 and over</td><td data-label="Rate">9.85%</td></tr>'
    '</tbody></table></div>',
    '<p>The brackets are steps, not a flat rate: each rate applies only to the slice of income between its own thresholds, so the 9.85% rate never touches the first $203,150 of a single filer\u2019s taxable income. At $60,000 the highest rate in play is 6.80%.</p>',
  ]),
  ('the-arithmetic-on-60-000', 'The arithmetic on $60,000', [
    '<p>Federal income tax first. The 2026 standard deduction for a single filer is $16,100, so $43,900 is federally taxable: 10% on the first $12,400 = $1,240, then 12% on the next $31,500 = $3,780, for $5,020.</p>',
    '<p>Payroll tax: Social Security at 6.2% of $60,000 = $3,720, up to the 2026 wage base of $184,500, plus Medicare at 1.45% = $870. Together, $4,590.</p>',
    '<p>Minnesota: $60,000 &minus; $15,300 = $44,700 taxable. The first $33,310 is taxed at 5.35% = $1,782.09, and the remaining $11,390 at 6.80% = $774.52, for $2,556.61.</p>',
    '<p>Total withheld: $5,020 + $4,590 + $2,556.61 = $12,166.61, so take-home is $60,000 &minus; $12,166.61 = $47,833.39. That is $1,839.75 per biweekly check, $919.87 weekly across 52 checks, $1,993.06 twice a month across 24, and $3,986.12 monthly across 12.</p>',
  ]),
  ('the-same-salary-in-five-states', 'The same salary in five states', [
    '{{COMPARE}}',
    '<p>The federal $9,610 is identical in every row, so the whole difference is the state line. Minnesota\u2019s 5.35% starting rate costs less than Illinois\u2019s flat 4.95% at this salary, because Illinois subtracts only $2,850 while Minnesota subtracts $15,300. The rate you see advertised is only half of what decides the number that comes out of your check.</p>',
  ]),
  ('what-this-estimate-leaves-out', 'What this estimate leaves out', [
    '<h3>Dependent exemptions.</h3>',
    '<p>Minnesota allows $5,300 for each dependent for 2026, and the table applies none of it.</p>',
    '<h3>The high-income limitation.</h3>',
    '<p>Minnesota reduces the standard deduction for high earners. It does not reach the salaries on this page, and the engine does not model it.</p>',
    '<h3>Pre-tax deductions.</h3>',
    '<p>A traditional 401(k), a health premium and an HSA contribution come out before federal income tax and lower the federal line. See <a href="/paycheck/401k-before-tax-what-it-changes-on-your-paycheck/">what a 401(k) does to a paycheck</a>.</p>',
    '<h3>Credits.</h3>',
    '<p>The child tax credit is modelled at $2,200 per child for 2026. Minnesota\u2019s own credits and its child care credit are not applied.</p>',
    '<h3>Self-employment.</h3>',
    '<p>A 1099 earner pays 15.3% for Social Security and Medicare rather than 7.65%, which this estimate does not cover.</p>',
  ]),
  ('what-to-do-with-the-number', 'What to do with the number', [
    '<p><strong>Budget from the check.</strong> $1,839.75 arrives 26 times, and two months a year hold three paydays.</p>',
    '<p><strong>Do not read the top rate as your rate.</strong> The 9.85% bracket starts at $203,150 of taxable income, which is a $218,450 salary before the standard deduction. At $60,000 you are two brackets below it.</p>',
    '<p><strong>Check the deduction, not the rate.</strong> Minnesota\u2019s 5.35% starting rate is lower than Illinois\u2019s 4.95% top rate only in appearance: the deduction decides which of the two takes more at this salary.</p>',
  ]),
 ],
 'compare': [('MN', 'Minnesota'), ('TX', 'Texas'), ('OH', 'Ohio'), ('MO', 'Missouri'), ('IL', 'Illinois')],
 'faqs': [
  ('How much Minnesota tax is owed on a $60,000 salary?',
   '$2,556.61. Minnesota subtracts the $15,300 standard deduction, leaving $44,700 taxable: 5.35% on the first $33,310 is $1,782.09, and 6.80% on the remaining $11,390 is $774.52.'),
  ('What are the Minnesota income tax rates for 2026?',
   '5.35%, 6.80%, 7.85% and 9.85%. For a single filer the brackets start at $33,310, $109,430 and $203,150 of taxable income; for a married couple filing jointly they start at $48,700, $193,480 and $337,930.'),
  ('What is the Minnesota standard deduction for 2026?',
   '$15,300 for a single filer or a married person filing separately, $30,600 for a married couple filing jointly and $23,000 for a head of household.'),
  ('Why does Minnesota take less than Illinois at the same salary?',
   'Because of the deduction. Minnesota subtracts $15,300 before its rates apply and Illinois subtracts $2,850, so Illinois\u2019s 4.95% lands on a much larger number: $2,828.93 against Minnesota\u2019s $2,556.61.'),
  ('Does Minnesota have a local income tax on wages?',
   'No. Minnesota has no city or county income tax on wages, so the state line is the whole of it. This estimate covers wages only and does not include investment income.'),
 ],
 'sources': [
   ('Minnesota Department of Revenue, 2026 income tax brackets, standard deduction and dependent exemption, released 16 December 2025: 5.35%, 6.80%, 7.85% and 9.85%; standard deduction $15,300 single, $30,600 joint, $23,000 head of household; dependent exemption $5,300',
    'https://www.revenue.state.mn.us/press-release/2025-12-16/minnesota-income-tax-brackets-standard-deduction-and-dependent-exemption', 'revenue.state.mn.us'),
   ('Minnesota Department of Revenue, Income Tax Rates and Brackets',
    'https://www.revenue.state.mn.us/minnesota-income-tax-rates-and-brackets', 'revenue.state.mn.us'),
   ('Minnesota Department of Revenue, 2026 Form M1 instructions',
    'https://www.revenue.state.mn.us/sites/default/files/2026-11/m1-inst-26_1.pdf', 'revenue.state.mn.us'),
 ] + COMMON_SRC,
 'reviewed': 'Reviewed 9 December 2026. Every figure is for tax year 2026 and is the site\u2019s own calculator output for one salary, one filing status (single), no children, no pre-tax deductions and the standard deduction. The federal figures, the federal standard deduction and the Social Security wage base are 2026; the Minnesota brackets and standard deduction are the amounts the Department of Revenue published on 16 December 2025 for tax year 2026. Local taxes and state credits are excluded. This is general information, not legal advice.',
 'related': [
   ('illinois-paycheck-calculator', 'Illinois Paycheck Calculator 2026: 4.95% Flat Tax', 'Illinois taxes wages at a flat 4.95% after a $2,850 exemption allowance. On a $60,000 salary that is $2,829 of state tax, leaving $47,561 a year.'),
   ('michigan-paycheck-calculator', 'Michigan Paycheck Calculator 2026: 4.25% Flat Tax', 'Michigan taxes wages at a flat 4.25% after a $5,900 personal exemption, so the state takes $2,299 on a $60,000 salary.'),
   ('new-york-paycheck-calculator', 'New York Paycheck Calculator 2026: State Tax by Salary', 'New York taxes wages on nine brackets from 3.9% to 10.9%. A $60,000 salary leaves $47,747 a year after $2,643 of New York State tax.'),
 ],
 'toc': [('work-out-your-own-take-home-in-minnesota', 'Work out your own take-home in Minnesota'),
         ('how-the-minnesota-tax-is-worked-out', 'How the Minnesota tax is worked out'),
         ('the-arithmetic-on-60-000', 'The arithmetic on $60,000'),
         ('the-same-salary-in-five-states', 'The same salary in five states'),
         ('what-this-estimate-leaves-out', 'What this estimate leaves out'),
         ('what-to-do-with-the-number', 'What to do with the number')],
}

MO = {
 'abbr': 'MO', 'name': 'Missouri', 'slug': 'missouri', 'slugword': 'missouri', 'readtime': 5,
 'title': 'Missouri Paycheck Calculator 2026: 0% to 4.7%',
 'meta': 'Missouri takes $1,883 on a $60,000 salary in 2026, leaving $48,507. The eight-step rate, the $16,100 standard deduction, and four salaries worked out.',
 'h1': 'Missouri Paycheck Calculator',
 'lede': 'Missouri taxes wages on eight steps from 0% to 4.7% and subtracts the federal standard deduction, $16,100 for a single filer in 2026. A $60,000 salary leaves $48,507 a year, or $1,865.66 every two weeks, after federal income tax, Social Security, Medicare and $1,882.81 of Missouri income tax.',
 'intro': [
   '<p>Missouri\u2019s top rate is 4.7% in 2026, and it applies only to taxable income above $9,436. Everything below that is taxed in seven smaller steps that start at 0%, so the state line on a $60,000 salary is 4.7% of everything above $9,436 rather than 4.7% of the salary.</p>',
   '<p>The deduction is the federal one. Missouri lets a single filer subtract $16,100, the same amount the IRS allows, so the state tax and the federal tax start from the same $43,900. That is why Missouri\u2019s bill at a given salary sits close to a straight 4.7% of the federal taxable amount.</p>',
 ],
 'calcintro': 'The calculator below is the same engine the rest of the site uses, with Missouri already selected and the 2026 Missouri figures applied. Change the pay, how often you are paid or your filing status to get your own number; the state figures it uses are the ones sourced further down this page.',
 'pretable': '<p>Missouri\u2019s eight steps are narrow: the highest one starts at $9,436 of taxable income, so every full-time salary crosses all of them and the marginal rate on the last dollar is 4.7%. What moves the bill between two similar salaries is therefore the 4.7%, not the steps.</p>',
 'note': 'Single filer, no children, no pre-tax deductions, the standard deduction, 26 checks. The figures are the output of the same engine as the <a href="/paycheck-calculator/">paycheck calculator</a>. State figures are 2026 only.',
 'caveat': '<p><strong>Two caveats on the state column.</strong> A head of household can claim an extra $1,400 exemption on top of the standard deduction, which is not applied here. Kansas City also levies a 1% earnings tax on wages, which is a city tax and not in the table.</p>',
 'sections': [
  ('how-the-missouri-tax-is-worked-out', 'How the Missouri tax is worked out', [
    '<p>Missouri starts from federal adjusted gross income and subtracts the federal standard deduction: $16,100 for a single filer or a married person filing separately, $32,200 for a married couple filing jointly and $24,150 for a head of household in 2026. Those are the same amounts the IRS uses, which makes Missouri\u2019s state line unusually easy to follow from a federal return.</p>',
    '<div class="tablewrap"><table class="statetable"><thead><tr><th>Missouri taxable income</th><th>Rate on that step</th></tr></thead><tbody>'
    '<tr><td data-label="Taxable income">$0 &ndash; $1,348</td><td data-label="Rate">0%</td></tr>'
    '<tr><td data-label="Taxable income">$1,348 &ndash; $2,696</td><td data-label="Rate">2.0%</td></tr>'
    '<tr><td data-label="Taxable income">$2,696 &ndash; $4,044</td><td data-label="Rate">2.5%</td></tr>'
    '<tr><td data-label="Taxable income">$4,044 &ndash; $5,392</td><td data-label="Rate">3.0%</td></tr>'
    '<tr><td data-label="Taxable income">$5,392 &ndash; $6,740</td><td data-label="Rate">3.5%</td></tr>'
    '<tr><td data-label="Taxable income">$6,740 &ndash; $8,088</td><td data-label="Rate">4.0%</td></tr>'
    '<tr><td data-label="Taxable income">$8,088 &ndash; $9,436</td><td data-label="Rate">4.5%</td></tr>'
    '<tr><td data-label="Taxable income">Over $9,436</td><td data-label="Rate">4.7%</td></tr>'
    '</tbody></table></div>',
    '<p>The seven steps below the top one add up to $263 on the first $9,436 of taxable income, which is the figure the Department of Revenue\u2019s own instructions start from. Missouri\u2019s rate has been coming down in 0.1-point steps as revenue triggers are met, and 4.7% is the rate in the department\u2019s 2026 estimated-payment instructions.</p>',
  ]),
  ('the-arithmetic-on-60-000', 'The arithmetic on $60,000', [
    '<p>Federal income tax first. The 2026 standard deduction for a single filer is $16,100, so $43,900 is federally taxable: 10% on the first $12,400 = $1,240, then 12% on the next $31,500 = $3,780, for $5,020.</p>',
    '<p>Payroll tax: Social Security at 6.2% of $60,000 = $3,720, up to the 2026 wage base of $184,500, plus Medicare at 1.45% = $870. Together, $4,590.</p>',
    '<p>Missouri: $60,000 &minus; $16,100 = $43,900 taxable. The first $9,436 costs $263 in the seven lower steps, and the remaining $34,464 is taxed at 4.7% = $1,619.81, for $1,882.81.</p>',
    '<p>Total withheld: $5,020 + $4,590 + $1,882.81 = $11,492.81, so take-home is $60,000 &minus; $11,492.81 = $48,507.19. That is $1,865.66 per biweekly check, $932.83 weekly across 52 checks, $2,021.13 twice a month across 24, and $4,042.27 monthly across 12.</p>',
  ]),
  ('the-same-salary-in-five-states', 'The same salary in five states', [
    '{{COMPARE}}',
    '<p>The federal $9,610 is identical in every row, so the whole difference is the state line. Missouri takes $946 less than Illinois at this salary and $674 less than Minnesota, and in both cases the reason is the size of the deduction rather than the headline rate.</p>',
  ]),
  ('what-this-estimate-leaves-out', 'What this estimate leaves out', [
    '<h3>The federal tax deduction.</h3>',
    '<p>Missouri lets filers deduct the federal income tax they paid, within limits, on the state return. This estimate does not apply that deduction, so the Missouri line here runs a little high for most filers.</p>',
    '<h3>Kansas City earnings tax.</h3>',
    '<p>Kansas City charges residents and people working in the city a 1% earnings tax on wages. It is a city tax, withheld separately from state tax, and it is not in the table.</p>',
    '<h3>Pre-tax deductions.</h3>',
    '<p>A traditional 401(k), a health premium and an HSA contribution come out before federal income tax and lower the federal line. See <a href="/paycheck/401k-before-tax-what-it-changes-on-your-paycheck/">what a 401(k) does to a paycheck</a>.</p>',
    '<h3>Credits.</h3>',
    '<p>The child tax credit is modelled at $2,200 per child for 2026. Missouri\u2019s own credits and its earned income credit are not applied.</p>',
    '<h3>Self-employment.</h3>',
    '<p>A 1099 earner pays 15.3% for Social Security and Medicare rather than 7.65%, which this estimate does not cover.</p>',
  ]),
  ('what-to-do-with-the-number', 'What to do with the number', [
    '<p><strong>Budget from the check.</strong> $1,865.66 arrives 26 times, and two months a year hold three paydays.</p>',
    '<p><strong>Claim the $1,400 if it applies.</strong> A head of household can take an extra $1,400 exemption, which is worth $65.80 at 4.7% and does not appear in the table.</p>',
    '<p><strong>Keep the federal tax deduction in mind at filing.</strong> The state return lets you subtract federal income tax paid, which usually lowers the final bill below the withholding estimate.</p>',
  ]),
 ],
 'compare': [('MO', 'Missouri'), ('TX', 'Texas'), ('OH', 'Ohio'), ('MN', 'Minnesota'), ('IL', 'Illinois')],
 'faqs': [
  ('How much Missouri tax is owed on a $60,000 salary?',
   '$1,882.81. Missouri subtracts the $16,100 federal standard deduction, leaving $43,900: $263 in the seven steps up to $9,436, then 4.7% on the remaining $34,464.'),
  ('What is the Missouri income tax rate for 2026?',
   '4.7% on taxable income above $9,436. Below that the rate climbs in seven steps from 0%, so only the top slice of income pays 4.7%.'),
  ('Is Missouri\u2019s standard deduction the same as the federal one?',
   'Yes. For 2026 it is $16,100 for a single filer or a married person filing separately, $32,200 for a married couple filing jointly and $24,150 for a head of household.'),
  ('Does Missouri let me deduct the federal income tax I paid?',
   'Yes, on the state return, within limits. This estimate does not apply that deduction, so the Missouri line in the table is slightly higher than what most filers finally owe.'),
  ('Is there a local income tax in Missouri?',
   'Kansas City levies a 1% earnings tax on wages earned there and on the wages of residents, and St. Louis has a similar city tax. They are city taxes, not state ones, and they are not in the table.'),
 ],
 'sources': [
   ('Missouri Department of Revenue, MO-1040ES 2026 instructions: the 2026 rate schedule to 4.7% above $9,436, and standard deductions of $16,100 single, $32,200 joint and $24,150 head of household',
    'https://dor.mo.gov/forms/MO-1040ES_2026.pdf', 'dor.mo.gov'),
   ('Missouri Department of Revenue, Individual Income Tax',
    'https://dor.mo.gov/taxation/individual/tax-types/income/', 'dor.mo.gov'),
   ('City of Kansas City, Missouri, earnings tax: 1% of earned income for residents and for nonresidents working in the city',
    'https://www.kcmo.gov/city-hall/departments/finance/earnings-tax', 'kcmo.gov'),
 ] + COMMON_SRC,
 'reviewed': 'Reviewed 9 December 2026. Every figure is for tax year 2026 and is the site\u2019s own calculator output for one salary, one filing status (single), no children, no pre-tax deductions and the standard deduction. The federal figures, the federal standard deduction and the Social Security wage base are 2026; the Missouri rate schedule and standard deduction are the amounts in the Department of Revenue\u2019s 2026 estimated-payment instructions. The federal tax deduction and city earnings taxes are excluded. This is general information, not legal advice.',
 'related': [
   ('illinois-paycheck-calculator', 'Illinois Paycheck Calculator 2026: 4.95% Flat Tax', 'Illinois taxes wages at a flat 4.95% after a $2,850 exemption allowance. On a $60,000 salary that is $2,829 of state tax, leaving $47,561 a year.'),
   ('ohio-paycheck-calculator', 'Ohio Paycheck Calculator 2026: 2.75% Above $26,050', 'Ohio taxes wages on two brackets and takes $1,266 on a $60,000 salary, leaving $49,124 a year before city income taxes.'),
   ('texas-paycheck-calculator', 'Texas Paycheck Calculator 2026: No State Income Tax', 'Texas has no income tax on wages, so a $60,000 salary leaves $50,390 a year, or $1,938.08 every two weeks, after federal tax and FICA.'),
 ],
 'toc': [('work-out-your-own-take-home-in-missouri', 'Work out your own take-home in Missouri'),
         ('how-the-missouri-tax-is-worked-out', 'How the Missouri tax is worked out'),
         ('the-arithmetic-on-60-000', 'The arithmetic on $60,000'),
         ('the-same-salary-in-five-states', 'The same salary in five states'),
         ('what-this-estimate-leaves-out', 'What this estimate leaves out'),
         ('what-to-do-with-the-number', 'What to do with the number')],
}

STATES = [MN, MO]
