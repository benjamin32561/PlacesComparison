# Tax

What the law takes from a salary, for every place: the same layers everywhere, filled from each place's own law.

The person: single, age 27, no children, an employee for the whole year, working where they live. The salary is the
site's setting (any amount from $1,000 to $10,000,000; default $180,000), converted to the local currency at the locked
rate (`data/fx/policy.json`).

## Layers

| ID | Name | What | Where it comes from |
|----|------|------|---------------------|
| **A** | Income tax | Income tax + employee social contributions + any city or municipal wage or income tax | The income law in code, at the salary |
| **B** | Forced savings | The legal minimum the employee pays into their own named fund | The income law in code, at the salary |
| **health** | Health bill | A health payment the law sets as a share of pay (health insurance contribution, health tax, the named health share of a social contribution) | The income law in code where it is a share of pay; otherwise the stored flat premium (`healthcare.json`) |
| **D** | Basket tax | VAT or sales tax inside a year of the locked basket | Each basket line × the place's basket tax rule (`data/tax/basket_rules.json`), computed when read |
| **E** | Renter levy | Housing levies the renter of the 45 m² class flat pays (arnona, council tax, municipal and broadcasting charges) | Stored bill (`tax.json`) |

The site shows each in dollars and as a share of the salary.

**Health is never inside A.** A payment that is a share of pay and funds health care is its own layer. (Until
2026-12-19 the stored A of 66 places in 15 countries included it, and the Money page added the health bill again.)

**Pension test.** A contribution to a state or social-insurance pool (US Social Security, UK National Insurance,
Bituach Leumi, German pension insurance) is A. A legal minimum into the employee's own named account (Israel's 6%
pension, UK automatic enrolment, Swiss BVG, Poland's PPK) is B. Voluntary or above-minimum saving is not B. Where the law
forces nothing, B is 0: a result, not a gap.

**Renter levy test.** Only what the occupant pays. A landlord's property tax is inside the rent and is not E. A
building's private fee (va'ad bayit, HOA) is not the state's and is left out.

**Not in the layers:** employer contributions; voluntary pension; car purchase taxes (the Cars page); refundable
credits and benefits beyond what the law takes (the engine keeps each layer at zero or above).

## The income law in code

`api/places_api/income/` holds one module per country (named by the place-id prefix: `uk.py` for `uk-london`), with
the contract in `core.py`. The numbers (rates, bands, thresholds, ceilings, credits) live in `data/law/<country>.json`
by tax year, each with its official source; per-place parameters (a US state and city tax, a Swiss canton and commune
multiplier, a Belgian commune surcharge, a Scottish taxpayer) sit under `places`. A module returns the law's lines,
each with its name and amount; the evidence sheet prints them ("Income tax (Scotland) GBP 54,126.58 + Class 1 employee
National Insurance GBP 4,781.11, on a gross of GBP 138,525.48 (2026 rates)").

A module must be right across the whole salary range: low-pay allowances and credits, minimum bases, caps. What a
module does not encode (dependants, church tax, special regimes) is named in its docstring.

Nothing the law computes is stored: the checker fails on stored income tax, forced savings or shares of the salary,
and on a stored public health bill where the law module computes health.

## Checks

`data/law/golden/<country>.json` holds each country's cases, which the API's guard reproduces to the cent:

- the stored, sourced $180,000 figures every place had before the law moved into code (health taken out of A where
  it had been inside);
- official calculators and worked examples at other salaries where they exist (the Swiss ESTV calculator, Skatteverket's
  SKV 433 examples, Revenue's USC examples, the German pension insurer's Übergangsbereich table, and others), otherwise
  arithmetic from the official tables, said so in the case's `source`.

Where a stored figure disagreed with the law, the golden case has the law's value and its source (Israel's pension
credit cap, Latvia's 2026 untaxed minimum, Finland's medical-care contribution base, Czechia's monthly rounding).

## Sources

Rates come from the tax authority, the statute, the social-insurance agency or an official withholding table. A
secondary page may be used to find the official one; where an official page could not be read (blocked or
script-only), the law file's `sources` and the module docstring say what the number rests on.

## Updating for a new tax year

Add the year's table under `years` in the country's law file, set `year`, and add golden cases for the new year from
official calculators or examples. Old years stay in the file.
