# -*- coding: utf-8 -*-
ARTICLES={}

ARTICLES['raise-calculator'] = """
<h2>Why a raise feels smaller than the number on the letter</h2>
<p>Most people expect a 5% raise on a $60,000 salary to be worth $3,000. It is worth $3,000 of gross pay. The money that reaches your account is that figure minus the tax the extra $3,000 attracts, and the tax it attracts is charged at the rate of your <em>next</em> dollar, not at the average rate you paid on the whole salary.</p>
<p>That distinction is the whole story. An average rate of about 16% does not mean 16% comes out of the raise. The raise sits on top of your income, where the marginal rate applies, and then Social Security, Medicare and state tax are added on top of that. The calculator runs both salaries through the full calculation and shows the difference, so the answer is not a rate estimate but the actual after-tax gap.</p>

<h3>Which rate the raise actually pays</h3>
<p>Federal income tax is bracketed: each slice of taxable income is taxed at its own rate, and the last slice is taxed at the highest rate you reach. A single filer in 2026 takes the standard deduction of $16,100, so $60,000 of gross pay leaves $43,900 of taxable income, which sits in the 12% bracket. Every dollar of a raise up to about $50,400 of taxable income is therefore taxed at 12%, not at 22%.</p>
<p>That is why the same 5% raise can be worth noticeably more to one person than another: a colleague in the 22% bracket keeps 22 cents less of each federal dollar of the raise. The calculator handles this automatically, because it re-runs the whole bracket calculation instead of applying a single rate to the raise.</p>

<h3>What else comes out of a raise</h3>
<p>Social Security takes 6.2% of the raise until your pay passes the annual wage base, and Medicare takes 1.45%, plus the extra 0.9% once a high earner crosses the additional Medicare threshold. State tax follows the state: a flat state takes its rate from the whole raise, a bracketed state takes its marginal rate, and nine states take nothing on wages. A raise can also move you across a state bracket line, which is one of the few places where the marginal effect is bigger than the headline rate suggests.</p>

<h3>Where the raise can disappear before it arrives</h3>
<p>Two things can make the first paycheck after a raise look wrong. The first is a pre-tax contribution set as a percentage rather than a dollar amount: if you put 5% into a 401(k), a bigger salary automatically takes a bigger contribution, so take-home rises by less than the calculator shows. The second is withholding tables, which are smoothed across the year rather than exact per check, so a single check can look a little high or low and settle by the following one.</p>

<h3>What to do with the number</h3>
<p>Once you know the after-tax figure, the useful move is to decide where the raise goes before it lands. Sending half of the extra take-home to a savings goal and letting the other half reach your spending account keeps the raise from being absorbed silently into everyday spending. The calculator gives you the exact monthly figure to split.</p>

<h3>Sources</h3>
<p>Federal brackets and the standard deduction for 2026 come from IRS Revenue Procedure 2025-32, and the 2027 figures from Revenue Procedure 2026-35. The Social Security wage base is published by the Social Security Administration. State figures are the ones each state revenue department publishes, and every state page on this site names its source and the date it was checked.</p>
"""

ARTICLES['bonus-tax-calculator'] = """
<h2>Why the 22% on your bonus is not the tax you pay on it</h2>
<p>When a bonus is paid separately from regular wages, employers withhold federal income tax at a flat 22%. That number is a withholding rule, not a tax rate. What you actually owe on the bonus is the difference between the tax on your salary and the tax on your salary plus the bonus, and that difference depends on your bracket.</p>
<p>The gap between the two figures is settled when you file. Withhold too little and the bonus adds to what you owe; withhold too much and it comes back as part of your refund. The calculator shows both numbers, which is the fastest way to know whether a bonus is going to cost you money in April.</p>

<h3>Who ends up owing, and who gets money back</h3>
<p>If your taxable income puts you in the 22% bracket, the flat withholding lands close to the real tax and the bonus is roughly settled. In the 24% bracket and above, 22% is short, so the difference shows up as a smaller refund or a bill. In the 12% bracket, 22% is more than the bonus really costs, and the excess comes back.</p>
<p>A second effect is easy to miss: a bonus can push part of your ordinary income into the next bracket. The calculator captures that because it recalculates the whole return at the higher income rather than taxing the bonus in isolation.</p>

<h3>Social Security and Medicare still apply</h3>
<p>Bonuses are wages for FICA. Social Security takes 6.2% until total pay passes the annual wage base, and Medicare takes 1.45%, with the extra 0.9% above the additional Medicare threshold. That is why a bonus can cost more than the federal income tax alone suggests, and why the real rate on the bonus in the calculator is usually a few points above your federal marginal rate.</p>

<h3>How to keep the bonus from surprising you</h3>
<p>If you expect to owe, ask payroll to withhold a flat percentage that matches your bracket, or set aside the difference yourself. If you expect a refund, treat it as a delay rather than a gain: the money was yours all along. Either way, deciding what the bonus is for before it lands is easier than deciding after it has been absorbed.</p>

<h3>Sources</h3>
<p>The 22% supplemental wage rate and the brackets are in IRS Publication 15 and the annual revenue procedure for the tax year; the 2026 brackets are in Revenue Procedure 2025-32. Social Security and Medicare rates and thresholds are published by the IRS and the Social Security Administration.</p>
"""

ARTICLES['net-to-gross-calculator'] = """
<h2>Working backwards from the number that has to land</h2>
<p>Most pay conversations start with a salary and end with a take-home figure. Renting an apartment, budgeting for a car payment or agreeing to a savings target often starts the other way round: you know the amount that has to arrive each month and need to know what salary produces it.</p>
<p>That direction has no tidy formula, because the tax depends on the answer you are looking for. The calculator solves it by search: it tests salaries, runs the full tax calculation at each one, and narrows in on the salary whose take-home matches your target to within a dollar.</p>

<h3>Why the multiplier people use is wrong</h3>
<p>A common shortcut is to divide the take-home you want by 0.75 and call that the salary. It works only by accident, and only at one income level. The reason is that the tax system is progressive: the first dollars of income are taxed lightly, later dollars more heavily, and Social Security stops once pay passes the wage base. The average rate therefore changes as the salary changes, so no single multiplier holds across the range.</p>
<p>At the lower end, FICA alone is 7.65% and federal income tax can be close to zero after the standard deduction, so a target of $40,000 needs far less than $40,000 divided by 0.75. Higher up, the marginal rate is doing the work and the required gross climbs faster than the naive multiplier suggests.</p>

<h3>State tax is the part that moves the answer most</h3>
<p>Two people with the same take-home target in Texas and in California need different salaries, because one state takes nothing on wages and the other has a graduated tax that reaches 9.3% by the middle of the income range. Choosing your state in the calculator changes the answer by thousands of dollars a year at the same target.</p>

<h3>What this is useful for</h3>
<p>It is the right calculation for a job offer in a new state, for a contract rate that has to cover a household budget, and for checking whether a raise you were promised actually delivers the monthly figure you were counting on. It is not a payroll promise: withholding during the year is smoothed and can differ by a few dollars a check, and the final number settles at filing.</p>

<h3>Sources</h3>
<p>Federal brackets and the standard deduction for 2026 come from IRS Revenue Procedure 2025-32 and the 2027 figures from Revenue Procedure 2026-35. State rates are the published figures named on each state page of this site, with the date each was checked.</p>
"""

ARTICLES['refund-estimator'] = """
<h2>A refund is a gap, not a gift</h2>
<p>The number on your tax return is not a measure of how much tax you paid. It is the difference between two other numbers: the tax withheld from your paychecks during the year, and the tax you actually owed on the income you earned. When withholding is higher you get a refund; when it is lower you write a check.</p>
<p>This calculator puts the two figures side by side for a full year, using the federal income tax line on your pay stub as the withholding input. It is the quickest way to see whether the withholding on your stub is set about right.</p>

<h3>Why the gap happens at all</h3>
<p>Employers withhold using tables that assume a full year at the same pay, the same filing status and no other income. Anything that breaks that assumption creates a gap: a mid-year raise, a bonus, a second job, a spouse who also works, or a filing status that changed during the year. Credits you claim at filing, like the child tax credit or education credits, widen the gap in your favour.</p>

<h3>What the calculator does and does not include</h3>
<p>It compares withholding with the federal income tax on the salary you enter, assuming the standard deduction. Social Security and Medicare are left out on purpose: they are withheld at fixed rates and settle themselves unless you have two jobs that each reach the wage base. State tax is a separate return in most states and is not part of the federal gap.</p>

<h3>Setting withholding on purpose</h3>
<p>A large refund is an interest-free loan to the government; a large bill can carry a penalty if it is big enough and late enough. The usual target is to land within a few hundred dollars either way. If the calculator shows a gap you do not want, a new W-4 with an extra withholding amount or fewer dependents moves it, and payroll applies it from the next check.</p>

<h3>Sources</h3>
<p>Withholding rules and the tables behind them are in IRS Publication 15-T. The brackets used here for 2026 are in Revenue Procedure 2025-32 and the 2027 figures in Revenue Procedure 2026-35.</p>
"""

ARTICLES['effective-tax-rate-calculator'] = """
<h2>The difference between your bracket and your rate</h2>
<p>Two numbers get called "your tax rate" and they are not the same. The bracket is the rate applied to your last dollar of taxable income. The effective rate is all the tax you pay divided by all the pay you earned. For most people the second is much lower than the first, and it is the one that describes what actually happened to their money.</p>
<p>This calculator adds up the four pieces that come out of a paycheck: federal income tax, Social Security, Medicare and state income tax, then divides by gross pay.</p>

<h3>The four pieces, and which one is biggest</h3>
<p>For a single filer on $60,000 the federal income tax is around $5,000 and FICA is around $4,600, of which Social Security is the larger part. In a state with no wage tax that is the whole bill, and the effective rate lands near 16%. In a state with a graduated tax the state piece can add several hundred to several thousand dollars, and in a high-tax state it can rival the federal bill at the same salary.</p>
<p>Higher earners see a different shape. Social Security stops at the wage base, so its share falls as pay rises, while Medicare adds the 0.9% surtax above the additional Medicare threshold. Federal income tax grows faster than pay because each extra dollar is taxed at a higher marginal rate, which is why the effective rate climbs with income but never reaches the top bracket rate.</p>

<h3>Why the effective rate is the honest comparison</h3>
<p>Comparing job offers across states, or judging whether a raise is worth a move, only makes sense on the effective rate. A 24% bracket in one state and a 22% bracket in another tells you very little about which leaves more in your account; the total tax divided by gross pay tells you exactly.</p>

<h3>What it leaves out</h3>
<p>The calculation assumes the standard deduction, no pre-tax contributions, no credits beyond the child tax credit, and no local income tax. City taxes in places like New York City or Philadelphia are real and are not included here. Pre-tax contributions lower taxable income and therefore the federal and state pieces, which is why a 401(k) contribution changes the picture.</p>

<h3>Sources</h3>
<p>Federal brackets and the standard deduction for 2026 are in IRS Revenue Procedure 2025-32, and the 2027 figures in Revenue Procedure 2026-35. The Social Security wage base and the additional Medicare threshold are published by the Social Security Administration and the IRS. State figures are the published rates named on each state page, with the date each was checked.</p>
"""

ARTICLES['hourly-to-salary-calculator'] = """
<h2>What an hourly rate is worth over a year</h2>
<p>An hourly wage tells you what one hour costs. A salary tells you what a year costs. Turning the first into the second needs three numbers: the rate, the hours you are actually paid for in a week, and the weeks in the year you are paid at all.</p>
<p>The standard full-time figure is 2,080 hours, which is 40 hours across 52 weeks. Multiply the rate by 2,080 and you have the yearly gross for a full-time year with no unpaid time off. Most people should not use 2,080 without checking, because unpaid leave, a slow season or a schedule under 40 hours changes the answer by hundreds or thousands of dollars.</p>

<h3>The hours that matter are paid hours</h3>
<p>If you are scheduled 40 hours but only paid for 38 after unpaid breaks, the second number is the one that pays the bills. If your employer pays for breaks, 40 is right. Overtime is not in this figure: hours above 40 are usually paid at a higher rate, and the overtime calculator handles that part separately.</p>

<h3>Weeks a year is the number people get wrong</h3>
<p>Hourly work rarely pays 52 full weeks. A two-week unpaid gap drops the year to 50 weeks, which is $2,000 less at $25 an hour. Seasonal work can drop it much further. The honest way to fill this field is to look at last year's pay stubs: count the weeks that carried paid hours and use that number.</p>
<p>Salary jobs usually include paid vacation, which is why a salary of $52,000 and a rate of $25 an hour look equal on paper but are not equal in practice if the hourly job has unpaid time off. Comparing the two means comparing the yearly gross each one actually pays, not the rate against the salary.</p>

<h3>Going the other way</h3>
<p>To turn a salary into an hourly figure, divide by the hours it covers. A $60,000 salary over 2,080 hours is about $28.85 an hour; over 1,900 paid hours, which is what a job with three weeks of unpaid time looks like, it is about $31.58. The same salary is a better deal per hour when the hours are fewer, which is why the two directions belong side by side.</p>

<h3>What this number is not</h3>
<p>Everything here is gross pay. Federal income tax, Social Security, Medicare and state tax come out of it before the money reaches you, and the amount that survives depends on your filing status, your state and your deductions. Use the paycheck calculator with the yearly figure from this page to get the take-home number.</p>

<h3>What a good hourly wage looks like</h3>
<p>Whether a rate is good depends on the work, the hours and the place. The Bureau of Labor Statistics publishes median hourly earnings by occupation every year in the Occupational Employment and Wage Statistics program, and that figure is the honest yardstick: it tells you where a rate sits among people doing similar work, which is more useful than comparing it with a national average across every job.</p>
<p>Two things distort the comparison. The first is hours: a rate that comes with 45 hours a week is not the same job as the same rate at 35. The second is benefits. Health coverage, a retirement match and paid time off are worth money, and an hourly job that offers none is paying less in practice than one that does, even at the same rate. Adding the employer's share to the yearly figure before comparing two offers is the fair way to do it.</p>

<h3>Comparing an hourly offer with a salary offer</h3>
<p>Put both on the same footing: yearly gross for the hourly job at the hours you will actually be paid, and the stated salary for the other. Then look at what the salary includes. A salary that carries ten paid holidays and three weeks of vacation is paying for about 240 hours you do not work; an hourly job that pays only for hours worked is not. Dividing the salary by the paid hours it covers, and the hourly year by the hours it pays, gives two rates that can be compared.</p>
<p>The last piece is stability. Hourly work moves with the schedule, and a slow month is a smaller paycheck, not a smaller salary. That risk is real and it does not show up in a yearly multiplication, which is why the yearly figure is a planning number rather than a promise.</p>

<h3>Sources</h3>
<p>The 40-hour week used for the 2,080-hour convention comes from the Fair Labor Standards Act, which sets the overtime threshold at 40 hours in a workweek; the U.S. Department of Labor publishes the rule. Tax treatment of the resulting pay follows IRS Publication 15 and the brackets in Revenue Procedure 2025-32 for 2026.</p>
"""

ARTICLES['credit-card-payoff-calculator'] = """
<h2>How a balance actually goes away</h2>
<p>A credit card balance is charged interest every month on whatever is left after the last payment. That single fact decides how long a payoff takes: as long as the payment is smaller than the interest, the balance grows; as soon as it is larger, the balance falls, and it falls faster each month because the interest charge shrinks with it.</p>
<p>This calculator runs that month by month at a fixed APR and tells you how many payments it takes, how much interest you pay along the way, and what the last payment is.</p>

<h3>The APR is not the monthly rate</h3>
<p>The rate printed on the statement is annual. The monthly charge is one twelfth of it, which is why a 24% APR is 2% a month on the balance. On $5,000 that is $100 of interest in the first month, so a $100 payment would leave the balance exactly where it started. Anything at or below the first month's interest never pays the card off, and the calculator says so instead of printing a schedule that runs forever.</p>

<h3>Why a bigger payment saves more than it looks like it should</h3>
<p>Doubling a payment from $250 to $500 on a $5,000 balance at 24% cuts the schedule from 26 months to 12 and the interest from about $1,449 to about $635. The saving is larger than the extra money because every month you carry less balance, you are also charged less interest, and the two effects compound.</p>

<h3>What moves the answer most</h3>
<p>For a given balance, the payment size matters more than the APR. The rate is worth negotiating, and a 0% balance transfer changes the arithmetic completely for its promotional period, but the payment is the lever you control every month without asking anyone. The calculator makes that visible: change the payment field and watch the months move; change the APR and watch them move less.</p>

<h3>What this calculator leaves out</h3>
<p>It assumes no new charges, a fixed rate, and a payment made on time every month. Real statements add interest on purchases made after the statement closes, and a missed payment can raise the rate. Minimum payments are also not fixed: card issuers usually set them as a percentage of the balance with a floor, so a minimum-payment schedule slows down as the balance falls. Enter your real payment to see your real schedule.</p>

<h3>Where the first year's money goes</h3>
<p>On a $5,000 balance at 24% with a $250 payment, roughly $1,449 of the $6,449 you hand over is interest. Almost a quarter of the payments in the first year do nothing but hold the balance still. That ratio is the reason paying a card down slowly feels like nothing is happening: early in the schedule, most of the payment is rent on the debt.</p>
<p>Watch what changes if the payment rises with your income instead of staying fixed. Adding $25 to the payment in the example cuts months and interest by more than the extra $25 suggests, because every dollar above the interest charge reduces the balance that next month's interest is calculated on.</p>

<h3>Minimum payments and why they stretch the schedule</h3>
<p>A minimum payment is usually a small percentage of the balance, often one to three percent, with a floor of a fixed dollar amount. As the balance falls, so does the minimum, which is the opposite of what a payoff needs. On a large balance the minimum can take decades and cost more in interest than the original purchase. The calculator lets you enter that minimum to see the schedule it produces, and it is usually the most convincing argument for paying more.</p>

<h3>Balance transfers, in one paragraph</h3>
<p>A 0% promotional transfer moves the balance to a new card and stops the interest clock for a set number of months, for a fee of a few percent of the amount moved. It helps only if the balance is cleared, or nearly cleared, before the promotional rate ends and the standard rate returns. Read the transfer fee and the length of the promotion before treating it as a fix; the calculator cannot model a rate that changes mid-schedule, so run the promotion period on its own.</p>

<h3>Sources</h3>
<p>The monthly interest method follows the standard daily-balance and average-daily-balance disclosure rules for credit cards in Regulation Z, published by the Consumer Financial Protection Bureau. Your own statement's terms, including the APR and how it is applied, control the real numbers.</p>
"""

ARTICLES['savings-goal-calculator'] = """
<h2>Turning a target into a date</h2>
<p>A savings goal is easy to set and hard to schedule. The number you need is not the interesting part; the interesting part is when you get there, and whether the plan depends on how much you add or on what the balance earns.</p>
<p>This calculator answers both: it runs the balance forward month by month, adding your contribution and applying the return, and stops when the balance passes the goal. It also splits the final figure into what you paid in and what growth added.</p>

<h3>Why the contribution usually decides the date</h3>
<p>Over a few years, monthly contributions do most of the work. Growth needs time to matter: at 4% a year, a balance doubles roughly every eighteen years without new money, so a goal reached in three years is mostly your own saving. That is not an argument against returns; it is an argument for not planning a short goal around them.</p>

<h3>The order of operations matters</h3>
<p>Here the return is applied to the balance first and the contribution is added after. That is the conservative order: money added at the end of the month does not earn that month. Add at the start of the month instead and the timeline shortens slightly, which is why automatic transfers on payday beat transfers at the end of the month.</p>

<h3>What the return field should hold</h3>
<p>For a savings account, use the current APY, which is a real number you can read on the account. For a goal held in investments, use a conservative long-run figure rather than last year's return, and remember that a bad year does not just slow the plan, it can move the date by months. A goal with a hard deadline, like a deposit or a tax bill, belongs in cash.</p>

<h3>Reading the two halves of the result</h3>
<p>The contributions figure is what the plan costs you; the growth figure is what the plan earns. If growth is a small share, raising the monthly amount is the only lever that reliably moves the date. If growth is a large share, the timeline is more sensitive to the return than to the contribution, and that is a risk worth naming before you count on it.</p>

<h3>Working the other way: from a deadline to a monthly amount</h3>
<p>If the date is fixed, the question flips. Take the gap between the goal and what you have, divide by the number of months, and you have the contribution the plan needs before any growth. Growth reduces that figure slightly, which is why the calculator's answer and the simple division are close for short goals and drift apart for long ones.</p>
<p>Doing the division by hand is worth it even with a calculator, because it shows how much of the plan rests on the return assumption. A goal that only works if the return arrives on schedule is a plan with a risk in it.</p>

<h3>Starting late costs more than it looks</h3>
<p>Every month you delay removes a month of both contributions and growth, and the growth part is the one that compounds. Pushing a three-year goal back by six months means either a larger monthly amount or a later date; there is no third option. That is the useful thing about putting a date on the result: it makes the trade-off visible while there is still time to choose.</p>

<h3>Where the money should sit</h3>
<p>A goal with a date inside a few years belongs somewhere the balance cannot fall: a deposit account or a short-term instrument with a known rate. Money that might be needed in eighteen months should not be in the stock market, because a bad stretch can move the date by years and there is no time to wait for a recovery. For longer goals the return field becomes meaningful, and a conservative long-run figure is the right input rather than last year's number.</p>
<p>One more check before you trust the result: confirm the account's rate is the one you entered, and that the institution is insured. The FDIC publishes the coverage limits for deposit accounts, and a savings plan built on a rate that quietly resets is a plan that quietly slows down.</p>

<h3>Sources</h3>
<p>Savings rates and account terms are set by the institution holding the money; the FDIC publishes the insurance limits that apply to deposit accounts. Return assumptions are yours to choose, and this page does not forecast any market return.</p>
"""
