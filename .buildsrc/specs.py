# -*- coding: utf-8 -*-
import sys
sys.path.insert(0,'/tmp/build')
from gen_core import tax_fields, BASE

ALL=[]  # (slug, h1) filled as specs are added

def S(slug,title,desc,h1,lede,btn,hero,note,inputs,rows,run,formula,example,guides,engine=False):
    ALL.append((slug,h1))
    prose=('<h2>How this is calculated</h2>\n<p>%s</p>\n<h2>Worked example</h2>\n<p>%s</p>\n'
           '<p class="calc-note">By Mohamed Ahmed &middot; Updated December 10, 2026. Every figure this calculator uses is listed on the page that explains it; nothing is typed in by hand.</p>')%(formula,example)
    rel=[]
    if guides:
        rel.append('<section class="related"><div class="wrap"><h2>Related guides</h2><div class="list">%s</div></div></section>'%''.join(
            '<a href="%s%s/"><h3>%s</h3><div class="meta">Guide</div></a>'%(BASE,g,t) for g,t in guides))
    return {'slug':slug,'title':title,'desc':desc,'h1':h1,'lede':lede,'btn':btn,'hero':hero,'note':note,
            'inputs':inputs,'rows':rows,'run':run,'prose':prose,'related':'\n'.join(rel),'engine':engine}

def other_calc_block(slugs):
    items=[]
    for s,h in ALL:
        if s in slugs: continue
        items.append('<a href="%s/calculators/%s/"><h3>%s</h3><div class="meta">Calculator</div></a>'%(BASE,s,h))
        if len(items)==3: break
    return '<section class="related"><div class="wrap"><h2>Other calculators</h2><div class="list">%s</div></div></section>'%''.join(items)

SPECS=[]

SPECS.append(S(
 'raise-calculator',
 'Raise Calculator: What a Raise Leaves After Tax',
 'See what a raise is worth after federal income tax, Social Security, Medicare and state tax: the extra take-home a year, per paycheck, and the share of the raise you keep.',
 'Raise Calculator: What a Raise Leaves After Tax',
 '<p class="lede">A raise is taxed at your marginal rate, not your average rate, so the extra take-home is smaller than the raise. Put in your current salary and the raise, and this calculator shows the extra money that actually reaches your account each year and each paycheck, using the same engine as the <a href="/paycheck-calculator/">paycheck calculator</a>.</p>',
 'Calculate the raise',
 'Extra take-home a year',
 'An estimate for planning, not tax advice. The raise is applied to a full year at your current filing status and state, and the same withholding model as the rest of the site is used.',
 [{'id':'cur','label':'Current salary, a year','value':'60000','step':'100','hint':'Gross pay before tax'},
  {'id':'raise','label':'Raise','value':'5','step':'0.1','hint':'Percent of your current salary'},
  {'id':'freq','label':'Paychecks a year','type':'select','options':[('26',True,'26 (every two weeks)'),('24',False,'24 (twice a month)'),('12',False,'12 (monthly)'),('52',False,'52 (weekly)')]},
 ]+tax_fields(),
 [('o-new','New salary, a year',''),('o-raise','The raise itself',''),('o-taxtotal','Extra tax on the raise',''),('o-net','Extra take-home, a year','total'),('o-check','Extra take-home, a paycheck',''),('o-keep','Share of the raise you keep','')],
 """function run(){
    var cur=num('cur',60000), p=num('raise',0), n=cur*(1+p/100), o=opts(), f=num('freq',26)||26;
    var a=netCalc(cur,o), b=netCalc(n,o);
    var g=n-cur, tax=(n-b.net)-(cur-a.net), net=b.net-a.net;
    set('o-hero',money(net)+' a year');
    set('o-new',money(n)); set('o-raise',money(g)); set('o-taxtotal',money(tax));
    set('o-net',money(net)); set('o-check',money(net/f)); set('o-keep',g>0?pct(net/g,1):'0%');
    stateNote(b);
  }""",
 'The raise is added to your salary, then the same federal brackets, FICA and state rules are applied to both the old and the new salary. The difference between the two take-home figures is what the raise is worth. Because the raise lands on top of your income, it is taxed at your marginal rate, which is why the share you keep is lower than one minus your average tax rate.',
 'Take $60,000 single in Illinois and a 5% raise: the new salary is $63,000, the raise is $3,000, and the extra take-home is the difference between the two after-tax figures, not the $3,000 itself.',
 [('paycheck/what-a-30k-raise-leaves-you','What a 30k raise leaves you'),('paycheck/how-a-bonus-is-taxed','How a bonus is taxed'),('calculators/effective-tax-rate-calculator','Effective tax rate calculator')],
 engine=True))

SPECS.append(S(
 'bonus-tax-calculator',
 'Bonus Tax Calculator: 22% Withheld vs Real Tax',
 'A bonus is withheld at a flat 22%, but the real tax is your marginal rate. See the gap between what your employer sends the IRS and what the bonus actually costs you.',
 'Bonus Tax Calculator: 22% Withheld vs What You Owe',
 '<p class="lede">Employers withhold 22% on a bonus, which is often not your real rate. If you are in the 22% bracket the bonus is roughly settled; if you are in a higher bracket you can owe at filing, and in a lower one you get money back. This calculator shows both numbers side by side.</p>',
 'Compare withholding and real tax',
 'Real tax on the bonus',
 'An estimate for planning, not tax advice. It assumes the bonus is paid separately from regular wages, which is the case the 22% flat rate is written for.',
 [{'id':'sal','label':'Salary, a year','value':'60000','step':'100'},
  {'id':'bonus','label':'Bonus','value':'5000','step':'100'},
 ]+tax_fields(),
 [('o-bonus','Bonus',''),('o-wh','Withheld at 22%',''),('o-real','Real extra tax',''),('o-gap','Refund (+) or owed (-) at filing','total'),('o-net','Bonus after its real tax',''),('o-rate','Real rate on the bonus','')],
 """function run(){
    var s=num('sal',0), b=num('bonus',0), o=opts();
    var a=netCalc(s,o), c=netCalc(s+b,o);
    var real=(s+b-c.net)-(s-a.net), wh=b*0.22, gap=wh-real;
    set('o-hero',money(real));
    set('o-bonus',money(b)); set('o-wh',money(wh)); set('o-real',money(real));
    set('o-gap',(gap>=0?money(gap)+' back':money(-gap)+' owed'));
    set('o-net',money(b-real)); set('o-rate',b>0?pct(real/b,1):'0%');
    stateNote(c);
  }""",
 'The 22% is a withholding rate, not a tax rate. The calculator runs your salary and then your salary plus the bonus through the same brackets and takes the difference: that difference is the real tax the bonus adds. The refund or amount owed is the 22% withheld minus that real tax.',
 'On a $60,000 salary with a $5,000 bonus, the employer sends $1,100 to the IRS. If the bonus really adds $1,100 of tax you break even; in a higher bracket the real figure is larger and the difference is what you settle at filing.',
 [('paycheck/how-a-bonus-is-taxed','How a bonus is taxed'),('paycheck/how-overtime-is-taxed','How overtime is taxed'),('calculators/refund-estimator','Refund estimator')],
 engine=True))

SPECS.append(S(
 'net-to-gross-calculator',
 'Net to Gross Calculator: Hit a Take-Home Target',
 'Work backwards from the take-home pay you need to the salary that produces it, after federal income tax, FICA and state tax.',
 'Net to Gross Calculator: Salary for a Take-Home Target',
 '<p class="lede">Sometimes the number you know is the one that has to land in your account. This calculator solves the other way round: give it a yearly take-home target and it finds the gross salary that produces it in your state, using the same engine as the <a href="/paycheck-calculator/">paycheck calculator</a>.</p>',
 'Find the salary',
 'Salary needed',
 'An estimate for planning, not tax advice. The answer is found by search, so it matches the calculator to the dollar; real payroll withholding can differ by a few dollars a check.',
 [{'id':'target','label':'Take-home you need, a year','value':'50000','step':'100','hint':'After federal, FICA and state tax'},
  {'id':'freq','label':'Paychecks a year','type':'select','options':[('26',True,'26 (every two weeks)'),('24',False,'24 (twice a month)'),('12',False,'12 (monthly)'),('52',False,'52 (weekly)')]},
 ]+tax_fields(),
 [('o-gross','Salary needed','total'),('o-tax','Total tax on it',''),('o-eff','Effective tax rate',''),('o-check','Gross per paycheck',''),('o-netcheck','Take-home per paycheck','')],
 """function run(){
    var t=num('target',0), o=opts(), f=num('freq',26)||26;
    var lo=0, hi=Math.max(1000, t*3), mid=0, r=null;
    for(var i=0;i<60;i++){ mid=(lo+hi)/2; r=netCalc(mid,o); if(r.net<t){lo=mid;} else {hi=mid;} }
    var g=Math.round(hi), rr=netCalc(g,o);
    set('o-hero',money(g));
    set('o-gross',money(g)); set('o-tax',money(g-rr.net)); set('o-eff',g>0?pct((g-rr.net)/g,1):'0%');
    set('o-check',money(g/f)); set('o-netcheck',money(rr.net/f));
    stateNote(rr);
  }""",
 'There is no closed formula for this direction, because the tax itself depends on the answer. The calculator halves the range between zero and three times your target, runs the full tax calculation at the midpoint, and keeps the half that brackets your target, sixty times over. That lands on the salary that produces your take-home to within a dollar.',
 'To take home $50,000 a year as a single filer in Texas, the calculator returns the gross salary that, after federal income tax and FICA, leaves exactly $50,000. In a state with income tax the gross figure is higher by roughly the state rate.',
 [('paycheck/what-each-state-takes-from-a-60k-salary','What each state takes from a 60k salary'),('calculators/effective-tax-rate-calculator','Effective tax rate calculator'),('paycheck-calculator/','Paycheck calculator')],
 engine=True))

SPECS.append(S(
 'refund-estimator',
 'Refund Estimator: Withholding vs Tax Owed',
 'Compare the tax withheld from your paychecks with the tax you actually owe for the year, and see whether the difference is a refund or a bill.',
 'Refund Estimator: Withholding vs Tax Owed',
 '<p class="lede">A refund is not a bonus; it is the gap between what your employer withheld and what you actually owed. This calculator shows both figures for a full year so you can see the gap before you file.</p>',
 'Estimate the refund',
 'Refund or amount owed',
 'An estimate for planning, not tax advice. It compares withholding with the tax on the same salary and ignores credits you claim at filing, other income and pre-tax deductions.',
 [{'id':'sal','label':'Salary, a year','value':'60000','step':'100'},
  {'id':'wh','label':'Federal income tax withheld per paycheck','value':'180','step':'1','hint':'Look at the federal income tax line on your stub'},
  {'id':'freq','label':'Paychecks a year','type':'select','options':[('26',True,'26 (every two weeks)'),('24',False,'24 (twice a month)'),('12',False,'12 (monthly)'),('52',False,'52 (weekly)')]},
 ]+tax_fields(),
 [('o-tax','Tax on the salary, a year',''),('o-withheld','Withheld over the year',''),('o-gap','Refund (+) or owed (-)','total'),('o-eff','Effective federal rate',''),('o-take','Take-home before the refund','')],
 """function run(){
    var s=num('sal',0), wh=num('wh',0), f=num('freq',26)||26, o=opts();
    var r=netCalc(s,o), withheld=wh*f;
    var totalTax=s-r.net, fedTax=r.fed, gap=withheld-fedTax;
    set('o-hero',(gap>=0?money(gap)+' back':money(-gap)+' owed'));
    set('o-tax',money(fedTax)); set('o-withheld',money(withheld));
    set('o-gap',(gap>=0?money(gap)+' back':money(-gap)+' owed'));
    set('o-eff',s>0?pct(fedTax/s,1):'0%'); set('o-take',money(r.net));
    stateNote(r);
  }""",
 'Withholding is compared with the federal income tax on the same salary, not with the total tax: Social Security and Medicare are withheld at a fixed rate and settle themselves. The gap is your withholding over the year minus the federal income tax the brackets produce. A positive gap is a refund, a negative one is a bill.',
 'On a $60,000 salary the federal income tax is about $5,020. Withholding $180 a paycheck over 26 paychecks is $4,680, so the estimate is about $340 owed; withhold $220 instead and $5,720 is withheld, which flips it to roughly $700 back.',
 [('paycheck/how-to-read-a-pay-stub','How to read a pay stub'),('calculators/effective-tax-rate-calculator','Effective tax rate calculator'),('calculators/net-to-gross-calculator','Net to gross calculator')],
 engine=True))

SPECS.append(S(
 'effective-tax-rate-calculator',
 'Effective Tax Rate Calculator: What You Really Pay',
 'Your effective rate is total tax divided by gross pay, not your bracket. See the federal, Social Security, Medicare and state pieces and the share each takes.',
 'Effective Tax Rate Calculator: Federal, FICA and State',
 '<p class="lede">Your bracket is the rate on your last dollar; your effective rate is the share of every dollar that goes to tax. This calculator splits the total into federal income tax, Social Security, Medicare and state tax so you can see which part is actually large.</p>',
 'Show the breakdown',
 'Effective tax rate',
 'An estimate for planning, not tax advice. It uses the 2026 and 2027 federal schedules and the state figures published on this site, and assumes the standard deduction.',
 [{'id':'sal','label':'Salary, a year','value':'60000','step':'100'}]+tax_fields(),
 [('o-fed','Federal income tax',''),('o-ss','Social Security',''),('o-med','Medicare',''),('o-state','State income tax',''),('o-total','Total tax','total'),('o-net','Take-home, a year',''),('o-eff','Effective rate',''),('o-marg','Top bracket you reach','')],
 """function run(){
    var s=num('sal',0), o=opts(), r=netCalc(s,o);
    var stateTax=(r.stateTax===null?0:r.stateTax), total=r.fed+r.ss+r.medTotal+stateTax;
    var st=o.status||'single', br=r.bracket.b[st]||r.bracket.b.single, ti=Math.max(0,s-r.bracket.std[st]), marg=0;
    for(var i=0;i<br.length;i++){ if(ti>br[i][0]) marg=br[i][1]; }
    set('o-hero',s>0?pct(total/s,1):'0%');
    set('o-fed',money(r.fed)); set('o-ss',money(r.ss)); set('o-med',money(r.medTotal));
    set('o-state',(r.stateTax===null?'not included':money(stateTax)));
    set('o-total',money(total)); set('o-net',money(r.net)); set('o-eff',s>0?pct(total/s,1):'0%');
    set('o-marg',pct(marg,1)+' federal');
    stateNote(r);
  }""",
 'The effective rate is every tax added together and divided by gross pay. Federal income tax comes from the brackets after the standard deduction; Social Security is 6.2% up to the annual wage base and Medicare is 1.45% with the extra 0.9% above the threshold for higher earners; state tax follows that state\u2019s own rules. The bracket shown is the one your last dollar falls in.',
 'On $60,000 single in Texas the federal income tax is about $5,020, Social Security $3,720 and Medicare $870, with no state tax. That is about $9,610 of tax on $60,000, an effective rate near 16%, while the top bracket reached is 12%: the 22% bracket starts above $50,400 of taxable income, which is about $66,500 of gross pay for a single filer.',
 [('paycheck/what-each-state-takes-from-a-60k-salary','What each state takes from a 60k salary'),('calculators/raise-calculator','Raise calculator'),('paycheck/fica-tax-what-comes-out-of-your-paycheck','What FICA takes')],
 engine=True))

SPECS.append(S(
 'hourly-to-salary-calculator',
 'Hourly to Salary Calculator: Your Yearly Pay',
 'Turn an hourly wage into a yearly salary, a monthly figure and a per-paycheck amount, using the hours and weeks you actually work.',
 'Hourly to Salary Calculator: Your Yearly Pay',
 '<p class="lede">An hourly rate only becomes a salary once you decide how many hours and weeks it covers. This calculator multiplies the rate by your real schedule and shows the yearly, monthly and per-paycheck figures, so a job offer on hourly pay can be compared with one on salary.</p>',
 'Convert to a salary',
 'Gross pay a year',
 'Gross pay before tax. Take-home depends on your state and filing status; use the <a href="/paycheck-calculator/">paycheck calculator</a> for that.',
 [{'id':'rate','label':'Hourly rate','value':'25','step':'0.25'},
  {'id':'hrs','label':'Hours a week','value':'40','step':'0.5','hint':'Paid hours, not just scheduled hours'},
  {'id':'wks','label':'Weeks a year','value':'52','step':'1','hint':'52 with no unpaid time off'},
  {'id':'freq','label':'Paychecks a year','type':'select','options':[('26',True,'26 (every two weeks)'),('24',False,'24 (twice a month)'),('12',False,'12 (monthly)'),('52',False,'52 (weekly)')]},
 ],
 [('o-year','Gross pay a year','total'),('o-month','A month',''),('o-check','A paycheck',''),('o-week','A week',''),('o-day','An 8-hour day',''),('o-hours','Paid hours a year','')],
 """function run(){
    var r=num('rate',0), h=num('hrs',40), w=num('wks',52), f=num('freq',26)||26;
    var hrs=r>0?Math.max(0,h)*Math.max(0,w):0, year=r*hrs;
    set('o-hero',money(year)+' a year');
    set('o-year',money(year)); set('o-month',money(year/12)); set('o-check',money(year/f));
    set('o-week',money(year/52)); set('o-day',money(r*8)); set('o-hours',Math.round(hrs).toLocaleString('en-US'));
  }""",
 'Multiply the hourly rate by the hours in a week and by the weeks you are paid for. The yearly figure is divided by 12 for a month and by the number of paychecks for a paycheck. An 8-hour day is simply the rate times eight, which is useful when a shift is quoted in hours.',
 'At $25 an hour for 40 hours across 52 weeks, the year comes to $52,000 before tax: $2,000 a week, $4,333 a month and $2,000 per biweekly check. Drop to 50 paid weeks and the same rate pays $50,000.',
 [('calculators/salary-to-hourly-calculator','Salary to hourly calculator'),('paycheck/what-a-30k-raise-leaves-you','What a 30k raise leaves you'),('paycheck-calculator/','Paycheck calculator')]))

SPECS.append(S(
 'credit-card-payoff-calculator',
 'Credit Card Payoff Calculator: Months and Interest',
 'See how long a balance takes to clear at a fixed monthly payment, and how much of what you pay is interest rather than the balance.',
 'Credit Card Payoff Calculator: Months and Interest',
 '<p class="lede">A credit card balance only shrinks when the payment beats the interest it earns that month. This calculator runs the balance month by month at your APR and shows how many payments it takes and how much interest you hand over on the way.</p>',
 'See the payoff schedule',
 'Months to clear the balance',
 'An estimate. It assumes the APR stays fixed, no new charges are added, and the payment is made every month on time.',
 [{'id':'bal','label':'Balance','value':'5000','step':'50'},
  {'id':'apr','label':'APR','value':'24','step':'0.1','hint':'The rate on the statement, as a percent'},
  {'id':'pay','label':'Monthly payment','value':'250','step':'10'},
 ],
 [('o-months','Months to pay off','total'),('o-years','That is, in years',''),('o-interest','Interest paid in total',''),('o-total','Total paid',''),('o-first','Interest in the first month',''),('o-last','Last payment','')],
 """function run(){
    var b=Math.max(0,num('bal',0)), apr=Math.max(0,num('apr',0))/100, p=Math.max(0,num('pay',0));
    var m=apr/12, first=b*m;
    if(b<=0){ set('o-hero','Nothing owed'); set('o-months','0'); set('o-years','0'); set('o-interest',money(0)); set('o-total',money(0)); set('o-first',money(0)); set('o-last',money(0)); return; }
    if(p<=first){ set('o-hero','Payment never clears it'); set('o-months','Never'); set('o-years','&mdash;'); set('o-interest','&mdash;'); set('o-total','&mdash;'); set('o-first',money(first)); set('o-last','&mdash;'); return; }
    var bal=b, months=0, interest=0, paid=0, last=0;
    while(bal>0.005 && months<1200){ var i=bal*m; interest+=i; var pay=Math.min(p,bal+i); bal=bal+i-pay; paid+=pay; last=pay; months++; }
    set('o-hero',months+' months');
    set('o-months',months+' months'); set('o-years',(months/12).toFixed(1)+' years');
    set('o-interest',money(interest)); set('o-total',money(paid)); set('o-first',money(first)); set('o-last',money(last));
  }""",
 'Each month the balance is charged interest at one twelfth of the APR, then the payment is taken off. The loop repeats until the balance reaches zero. Because interest is charged on what is left, a larger payment shortens the schedule by more than proportionally: it cuts both the months and the balance those months are charged on.',
 'A $5,000 balance at 24% APR with a $250 payment clears in 26 months and costs about $1,449 in interest. Raise the payment to $500 and the same balance clears in 12 months for about $635 of interest.',
 [('calculators/refund-estimator','Refund estimator'),('paycheck/what-each-state-takes-from-a-60k-salary','What each state takes from a 60k salary'),('calculators/effective-tax-rate-calculator','Effective tax rate calculator')]))

SPECS.append(S(
 'savings-goal-calculator',
 'Savings Goal Calculator: How Long to Reach a Target',
 'Work out how many months of saving it takes to reach a target, with or without growth, and see how much of the total comes from interest.',
 'Savings Goal Calculator: How Long to Reach a Target',
 '<p class="lede">A savings target is a date, not just a number. This calculator takes what you already have, what you add each month and the return you expect, and shows when the balance reaches the goal and how much of it you contributed yourself.</p>',
 'Find the date',
 'Months to reach the goal',
 'An estimate. Returns are applied monthly at a fixed rate; real returns vary and can be negative in a given year.',
 [{'id':'goal','label':'Goal','value':'20000','step':'500'},
  {'id':'have','label':'Already saved','value':'2000','step':'100'},
  {'id':'mo','label':'Added each month','value':'500','step':'25'},
  {'id':'ret','label':'Annual return','value':'4','step':'0.1','hint':'0 for a plain savings account'},
 ],
 [('o-months','Months to the goal','total'),('o-years','That is, in years',''),('o-contrib','You put in',''),('o-growth','Growth earns',''),('o-final','Balance at that point',''),('o-date','Roughly','')],
 """function run(){
    var goal=Math.max(0,num('goal',0)), have=Math.max(0,num('have',0)), add=Math.max(0,num('mo',0)), r=Math.max(0,num('ret',0))/100/12;
    if(goal<=0){ set('o-hero','No goal set'); set('o-months','0'); set('o-years','0'); set('o-contrib',money(0)); set('o-growth',money(0)); set('o-final',money(have)); set('o-date','&mdash;'); return; }
    if(have>=goal){ set('o-hero','Already there'); set('o-months','0'); set('o-years','0'); set('o-contrib',money(0)); set('o-growth',money(0)); set('o-final',money(have)); set('o-date','Now'); return; }
    if(add<=0 && r<=0){ set('o-hero','Never at this rate'); set('o-months','Never'); set('o-years','&mdash;'); set('o-contrib',money(0)); set('o-growth',money(0)); set('o-final',money(have)); set('o-date','&mdash;'); return; }
    var bal=have, m=0, contrib=0;
    while(bal<goal && m<1200){ bal=bal*(1+r)+add; contrib+=add; m++; }
    var reached = bal>=goal;
    var d=new Date(); d.setMonth(d.getMonth()+m);
    var dt=d.toLocaleDateString('en-US',{month:'long',year:'numeric'});
    set('o-hero',(reached?m+' months':'Over 100 years'));
    set('o-months',reached?m+' months':'Over 100 years'); set('o-years',(m/12).toFixed(1)+' years');
    set('o-contrib',money(contrib)); set('o-growth',money(Math.max(0,bal-have-contrib))); set('o-final',money(bal)); set('o-date',reached?dt:'&mdash;');
  }""",
 'The balance grows by the monthly return, then the monthly contribution is added, and the loop repeats until the balance passes the goal. Splitting the final balance into what you paid in and what growth added shows whether the timeline depends on saving more or on earning more on what is already saved.',
 'To reach $20,000 from $2,000 while adding $500 a month at 4% a year takes 34 months. You add $17,000 and growth covers about $1,200 of the goal; at 0% the same plan takes 36 months.',
 [('calculators/compound-interest-calculator','Compound interest calculator'),('calculators/effective-tax-rate-calculator','Effective tax rate calculator'),('paycheck-calculator/','Paycheck calculator')]))
