# Gap work, December 2026

Every change goes through `scripts/fill_cells.py`. It never overwrites a sourced cell without a stated correction reason, needs an explicit flag to replace a named gap, rolls back if `verify_v1.py` fails, and appends to `data/domains/_fill-log.jsonl`.

Queue rule: only cells that are `not_collected` or whose gap says the page was never read (404, 403, not fetched, not re-read). A gap where the page was read and does not print the figure is finished and was left alone.

## Done, 2026-12-09

926 cell changes across 50 places: 684 new sourced values, 242 new or sharper named gaps.

### United Kingdom (14 new cities, 5 suburbs, Cambridge)

- **E (council tax), 14 cities.** Archive definition: 2026/27 Band D for the city's own area × 75% single-occupier discount ÷ 0.74. Sources: council pages or statutory notices (Manchester, Leeds, Brighton, Bournemouth, Oxford); MHCLG Table 10 line 17 where the authority has no parishes or special expenses (Liverpool, Bristol, Nottingham); MHCLG Table 10 line 9 + major precepts where parishes exist and special expenses do not (Gateshead, Birmingham, Newcastle; the same arithmetic reproduces Leeds's statutory notice to the penny); Scottish Government Council Tax by Band (Glasgow, Edinburgh; water charges excluded); Welsh Government Table 1 county + police elements (Cardiff, no community council). Bournemouth now has a town council precept (£29.47), included.
- **VAT rates, 14 cities + 5 suburbs.** gov.uk VAT rates, VAT Notice 701/14 (June 2026), Price Marking Order 2004 art. 2 for tax-inclusive prices.
- **Terror/war.** IRTL "The Terrorism Acts in 2024", para 2.1: one completed attack in Great Britain (Worcester, victim survived). City cells are named gaps (GB series only).
- **Road deaths.** Eurostat urb_ctran TT1060I (city codes, latest year printed; Glasgow and Gateshead 2016, Oxford 2014) and sdg_11_40 (UK 2018), the archive's sources.
- **Suburbs** Virginia Water, Esher, Gerrards Cross, Histon, Great Shelford: A and B recomputed from HMRC 2026-27 pages and The Pensions Regulator thresholds (reproduces the stored £50,817.60 and £2,201.50); E from each suburb's own council and parish line; VAT; healthcare gaps.
- **Cambridge** `uniqlo_tee`: Cambridge has a UNIQLO store (Grand Arcade, opened 24 September 2026); UNIQLO UK list price £19.90 (sale £14.90 not used).

### France (12 new cities, 7 suburbs)

- **A and B.** Recomputed from the 2026 pages (service-public income-tax scale, URSSAF employee rates and PASS €48,060, AGIRC-ARRCO 2026 rates, 10% allowance cap €14,555). Reproduces the archive's €49,721.95 and €12,519.06 exactly. A one-cent rounding slip in B was corrected through the logged correction path.
- **Strasbourg and Metz A: named gap.** The Alsace-Moselle 1.30% employee health line is deductible for income tax, and its wage base was not printed on URSSAF's page; regime-local.fr reset the connection and Légifrance returned 403.
- **VAT.** Entreprendre Service Public F22399 (5.5% / 10% / 20%) and F34344 (prices TTC).
- **Terror/war.** TE-SAT 2024 (the edition the archive used): France 80 attacks in 2023; deaths not split by country.
- **Road deaths, city: named gaps** except Aix-en-Provence. Eurostat's French codes are "greater city" areas, wider than the commune. The commune-level source (BAAC accident database, data.gouv.fr) was not read. Country: sdg_11_40 FR 2024 4.6.
- **Suburbs** Le Vésinet, Louveciennes, Ville-d'Avray, Sarcelles, Valbonne, Mougins, Opio: A, B, E = 0 (taxe d'habitation on a main home abolished), VAT, healthcare.

### Germany (6 new cities, 5 suburbs)

- **A.** §32a EStG 2026, §9a, §10 (health less 4% for sick-pay entitlement), SolzG §§3–4, DRV 2026 rates and ceilings, BMG average add-on 2.9%, SGB XI §§55/58. Leipzig uses the Saxony care split (AOK PLUS: 2.90% childless employee). Statutory health and care contributions are inside A, matching the archive's German rows.
- **B = 0** (BetrAVG §1a: a right, not an obligation). **E = 0** (GrStG §10: the owner owes property tax).
- **VAT.** UStG §12 (7% food and restaurant food from 2026; drinks 19%), PAngV §2–3.
- **Terror/war.** TE-SAT 2024: Germany 3. **Road deaths.** Eurostat city codes (the cities themselves), 2024; DE 3.3.
- Suburbs Kleinmachnow, Stahnsdorf, Grünwald, Pullach, Gerlingen: A, B, E, VAT. Healthcare left `not_collected` (see questions).

### Everywhere touched

Patch cells for new cities became a named gap ("no live-here patch has been named"), never the city rate.

## Second pass, 2026-12-09 (the owner: "update all data as needed, I trust your calls")

Decisions taken:

- **Health payroll stays inside A** where it is an employee social contribution (archive definition). The healthcare column shows the health part and is never added to A.
- **German archive A corrected** (Berlin, Munich, Stuttgart) to §10 EStG with the 4% sick-pay reduction: $78,119.97 → $78,245.09 (`scripts/_fix_de_a_2026_12_09.py`; archive working, snapshot and domain updated together).
- **German healthcare** was already split correctly by RelocationResearch (7.3% public; half of the 2.9% add-on as a mandatory top-up). Suburbs filled the same way.
- **Ottawa–Gatineau**: homicide is now the whole CMA (Ontario part 27 + Quebec part 5 over 1,647,112 = 1.94); robbery, assault, burglary and rent became gaps (only the Ontario part had been read).
- **Greater-city road deaths withdrawn in the archive too**: 17 archive cities used Eurostat "greater city" codes (Zurich, Geneva, Lausanne, Nice, Paris, Madrid, Vienna, Stockholm, Barcelona, Luxembourg, Gothenburg, Amsterdam, Eindhoven, Milan, Lisbon, Porto, Brussels). Withdrawn to gaps (`scripts/_geo_audit_roads_2026_12_09.py`, log `data/domains/_geo-audit-roads-2026-12-09.json`).
- **Swiss A recomputed with the ESTV Steuerrechner 2026** (official federal calculator, per commune) for all 13 Swiss rows, including the archive's Zurich ($40,936.49 → $39,766.25), Geneva ($43,554.80 → $47,183.75) and Lausanne ($52,516.80 → $49,293.75), via `scripts/fix_archive_tax.py`. The old figure used one taxable-income assumption for all cantons.

Countries done in this pass:

- **Netherlands** (Rotterdam, The Hague, Utrecht; Wassenaar, Blaricum, Laren, Waalre, Nuenen): A from box 1 2026 (reproduces the archive), B = 0 (no mandatory sector fund assumed), E from each municipality's 2026 ordinance (waste levy on the user, plus sewer levy where it has a user part a one-person home actually pays; diftar per-emptying charges excluded and said so), VAT 9/21, TE-SAT 0, healthcare for suburbs (average premium €1,884, deductible €385). Dutch Eurostat road codes are greater-city areas: city road deaths are gaps.
- **Switzerland** (Basel, Bern; Zollikon, Küsnacht, Zumikon, Cologny, Vandœuvres, Genthod, Lutry, Saint-Sulpice): A from the ESTV calculator per commune, B = BVG 3.5% of CHF 64,260, E = 0 (ESTV: property tax is owed by the land-register owner), VAT 8.1/2.6, healthcare = cantonal BAG adult average. Terror: Switzerland is outside TE-SAT; gap names the NDB report.
- **Italy** (Rome, Florence, Turin, Venice, Livorno; Basiglio, Arcore). A reproduces the archive's Milan figure to the cent (€69,065.46): INPS 9.19% to the €122,295 ceiling + 1% above €56,224 (INPS circ. 6/2026, 11/2024), IRPEF per TUIR art. 11 as in force for 2026 (23/33/43%; art. 13 credit is zero above €50,000), the region's 2026 add-on and the comune's add-on from the MEF registers. No comune has a 2026 add-on record yet, so the 2025 record is used under L. 296/2006 c. 169 (rates not re-adopted roll over), and the note says a resolution published by 20 December 2026 would replace it. B = 0 (Labour Ministry: complementary pensions are 'libera e volontaria'; the July 2026 auto-enrolment can be refused within 60 days). VAT from DPR 633/1972 art. 16 and Tabella A (4% bread/pasta/milk/cheese/fruit/veg; 10% meat/fish/eggs/restaurant; 22%). E = TARI (L. 147/2013 c. 642: owed by whoever holds the dwelling) for one occupant at the 45 m² 1BR class + TEFA 5% + ARERA UR1-3 (€7.60), each from the comune's final 2026 resolution (most read from the MEF portal copies). Suburb healthcare keeps Milan's gap (Sistema TS: no premium, no annual ticket).
- **Milan archive E corrected 0 → $134.21** (`scripts/fix_archive_tax.py`; archive profile, snapshot and domain updated together). The archive's 0 said "TARI is occupier but no official 1BR typical amount", which is a gap, not a sourced zero. The Florence tariff PDF first found on comune.firenze.it is a council group's press note, not the comune's annex; the official Allegato A on the MEF portal (same figures) is cited instead.
- **Spain** (Málaga, Valencia; Valldoreix, Alella, La Moraleja). A reproduces the archive's Madrid (€58,411.69) and Barcelona (€61,974.61) figures to the cent: Orden PJC/297/2026 employee rates (4.70 + 1.55 + 0.10 + MEI 0.15 = 6.50% to €5,101.20/month) + monthly solidarity contribution (0.19/0.21/0.24%), LIRPF art. 19.2 (SS + €2,000), state scale, regional scale **with the region's own personal allowance** (Madrid €5,956.65, Andalucía €5,790, Valencia €6,105, Cataluña €5,550; Hacienda, Tributación Autonómica. Medidas 2026, cap. IV). Valencia's 2026 scale is new (Ley 5/2026 art. 18). B = 0 (RDLeg 1/2002 art. 1.2: pension plans 'constituidos voluntariamente'). VAT from Ley 37/1992 arts. 90-91 (consolidated 25/11/2026). Valencia's Eurostat road code is a greater-city area: gap. E: TRLRHL art. 23 makes the occupant the taxpayer of municipal fees for services to a dwelling (the owner is only a substitute who may pass it on). Málaga has no household waste fee in force in 2026 (the Limasam charge is still a draft): E = 0 with that note. Valencia (water use), Valldoreix/Sant Cugat (cadastral band + AMB TMTR by water meter), Alella (0.127% of cadastral value, min €55) and La Moraleja/Alcobendas (built m²) are priced from data about the specific dwelling: named gaps quoting the ordinance and tariff rows.
- **Madrid and Barcelona archive E = 0 withdrawn** (`scripts/_withdraw_es_e_2026_12_09.py`, log `data/domains/_withdraw-es-e-2026-12-09.json`). The archive's reason, "IBI is the landlord", is right about IBI but both cities levy a 2026 household waste fee owed by the occupant (Madrid OF 14/2025 art. 5; Barcelona OF 3.18 art. 3 + AMB TMTR art. 4). Madrid prices it by cadastral band and barrio, Barcelona by water-meter class and use, so the cells are now gaps that print the tariff rows.
- **Poland** (Wrocław; Konstancin-Jeziorna, Zabierzów, Modlnica). A and B reproduce the archive's Warsaw/Kraków figures to the grosz (PLN 269,081.27 and 13,140), each parameter now read in the consolidated statutes via the Sejm ELI API: social insurance Dz.U. 2026 poz. 1474 (arts. 16, 19, 22), 2026 cap PLN 282,600 (M.P. 2025 poz. 1206), health 9% on pay less social contributions (Dz.U. 2025 poz. 1461 arts. 79, 81.6), PIT Dz.U. 2026 poz. 592 (arts. 22.2, 27), PPK 2% (Dz.U. 2026 poz. 192 arts. 16, 23, 27; counted like UK/IE auto-enrolment, as the archive). VAT: 5% Annex 10 food, 8% catering (art. 41.12f with 146ef), 23%. Wrocław E = 0 (property tax on owners, art. 3; block waste fee on the housing community, waste act art. 2.3). Suburb healthcare = the 9% health contribution from the act (already inside A, never added). Suburb E: in a rented house the tenant owes the gmina waste fee (waste act art. 2.2a), charged per resident in all three gminy: Konstancin-Jeziorna 46 zł/month (552 zł), Zabierzów 35 zł (420 zł), Wielka Wieś/Modlnica 33 zł then 39 zł from 1 October 2026 (414 zł); optional home-composting reductions not applied.
- **Belgium** (Antwerp; Lasne, Rhode-Saint-Genèse) and a **Brussels archive correction**. A for income 2026 with SPF's 2026 parameters (scale 25/40/45/50%, tax-free €11,550, lump-sum expenses €6,070), ONSS 13.07%, and the steps SPF Tax-Calc prints: reduced state tax = 75.043%, regional surcharge on it (Brussels 32.591%; Flanders and Wallonia 33.257%), communal tax on federal + regional (Antwerp 7% for 2026-2031; Rhode 6.0%, Lasne 5.8% and Ixelles 7.5% from the latest SPF list, with the exercice-2027 status in each note), CSSS €731.28. **Brussels archive A €79,999.22 → €79,605.26** ($93,022.35 → $92,564.26): the archive figure matches no official year; the €394 gap is the Brussels surcharge being 32.591%, not the full rate. B = 0 (FSMA: no employer is obliged to set up a supplementary plan). E: Lasne €84 (household-waste tax €34 for one adult + sewer tax €50, both owed by the occupying household); Antwerp and Rhode 0 (no annual household tax; waste per bag or kg, left out like Dutch per-emptying charges; the province of Antwerp dropped its household tax for 2026). Belgian VAT cells stay open: the AR n° 20 annex (tables A/B) could not be loaded (ejustice bot check).
- **Canada** (16 cities): A and B only. CRA T4127 124th edition prints the final 2026 tables (8.22-8.29, incl. BC's mid-year 5.60% lowest rate); federal basic personal amount phase-out from CRA's indexation table; Ontario surtax and Health Premium; Manitoba's basic-amount phase-out; Québec from Revenu Québec (2026 rates, basic amount 18,952 which "takes into account" QPP/QPIP/EI, workers' deduction 1,450) with the 16.5% federal abatement. B = 0 on the archive's US rule (CPP/QPP public, in A; RRSP is a plan "that you establish"). Canadian VAT (GST/HST/PST/QST and whether shelf prices include tax), E and crime cells are still open.

## FX refresh and archive re-read, 2026-12-09 (the owner: "refresh all rates to official ones"; Q3–Q5 answered)

**Rates.** `data/fx/policy.json` now holds each issuing central bank's official rate against USD for **2026-12-07**, the latest day all of them publish (the Bank of Japan had no 12-08 rate): EUR 0.920387, GBP 0.769586, CHF 0.852186 (ECB cross; SNB daily data unreachable, BAZG prints a selling rate), ILS 3.289, CAD 1.4239, DKK 6.8784, SEK 10.32121, NOK 9.8886, PLN 4.0919, CZK 22.444, JPY 160.77, HUF 340.06, RON 4.9215, RSD 108.7111, MDL 18.6273. Per-currency sources in `rate_sources`, copies in `data/sources/fx-2026-12-07/`. The old lock (EUR 0.86 etc.) is kept as `previous_lock` and in `data/fx/_history/policy-lock-2026-08-14.json`; the archive as it stood before the switch is frozen in `data/snapshots/_lock-2026-08-14/`.

**Method.** The person earns $180,000, so every non-US local gross changed (€154,800 → €165,669.66; £133,200 → £138,525.48; CHF 144,000 → 153,393.48; CAD 246,600 → 256,302; PLN 657,000 → 736,542; SEK 1,857,817.80; DKK 1,238,112; NOK 1,779,948; CZK 4,039,920; ILS 592,020). Tax was therefore **recomputed at the new local gross**, not re-converted:

- Fixed local amounts were re-converted (`scripts/fx_rebase_2026_12_07.py`, 210 cells + 4 Japanese car-tax fills now that JPY has a rate): rent, car tax, fares priced in ILS/EUR, fixed health premiums (DE, NL, CH, ES), Oslo's complete D basket. Each cell keeps `previous_value`, `fx_date` and a sentence with the arithmetic.
- Every country's A/B/E engine was parametrised by the rate and re-run, archive first (`scripts/fix_archive_tax.py`), then the new rows (`fill_cells.py` with `corrects`). Every engine was first checked to reproduce the stored figure at the old rate. Fixed local B/E (UK pension band £2,201.50, BVG CHF 2,249.10, ATP DKK 1,188, MyFutureFund €1,200, council tax, arnona, Dutch waste levies, TARI, Polish and Lasne fees) were re-converted; percentages of full pay (FI TyEL, EE II pillar, PL PPK, BE/FI/CZ health) keep their dollar value and only the local amount moved.
- Swiss A: ESTV Steuerrechner re-run for all 13 communes at CHF 153,393.48 (ALV now at its CHF 148,200 ceiling).
- Archive profiles carry `gross_local` at the new rate, the old one as `gross_local_2026_08_14`, and `fx_rebased` (`scripts/fx_rebase_profiles_2026_12_07.py`).
- Healthcare that is a share of pay was recomputed: Israel's health tax (₪49,335 a month, under the ₪51,910 ceiling) $8,708.25 → $8,760.77; Luxembourg's 3.05% now hits the contribution ceiling January–May, $5,490.00 → $5,442.43; Polish 9% for all six rows.

**Archive errors found while rebuilding the engines from the statutes** (each corrected archive-first and logged; the "old" figures below are at the old rate):

- **Denmark:** from income year 2026 the 44.57% ceiling (PSL §19 as rewritten by lov 482/2024) covers only municipal + bund + mellemskat, so topskat is not cut; and the employee's ATP share is not taxable (PBL §19) and comes off before AM-bidrag. Statutory A at the old gross DKK 486,515.86, not 470,531.56.
- **Israel:** the legal-minimum employee pension is 6% only up to the national average wage (extension order 2011 s.6(ג); ₪13,769 a month in 2026), so **B = ₪9,913.68, not 6% of the whole salary** (B $10,800 → $3,014.19); and the pension relief is the 35% credit of s.45A, not a deduction. Statutory A at the old gross ₪189,675.77, not 190,701.15.
- **Austria:** on the 13th/14th salaries only €620 is tax-free (EStG §67(1)); the archive subtracted the €2,615 threshold instead (+€119.70 tax). The BMF Brutto-Netto-Rechner gives the statutory figure.
- **Luxembourg:** no commuting allowance for someone living and working in Luxembourg City (LIR art. 105bis(3)), taxable income rounded down to €50 and the tax to the euro (arts. 126(2), 124(1)): +€168.99. The ACD calculator returns the statutory figures exactly.
- **Portugal:** Decreto-Lei 212/2026 of 4 November (under Lei 64-B/2026) cut the first six IRS brackets for all 2026 income; art. 68(2) average-rate method; and the municipal IRS refund the archive left out (Lisboa keeps 0% of its 5% share for 2026, Porto 2.5%). Lisbon and Porto now differ.
- **Czechia:** social and health insurance are rounded up to whole crowns each month (+CZK 0.46).
- **Poland (Q3):** the employer's 1.5% PPK payment is taxable pay; added to all six rows. **Polish city healthcare (Q4)** filled from the health act for Warsaw, Kraków and Wrocław.
- No error found: Sweden, Norway, Finland, Ireland, Estonia, Germany, the Netherlands, France, the UK, Switzerland, Spain, Italy, Belgium.

**Q5, archive E = 0 re-read** (`scripts/_withdraw_pt_e_2026_12_09.py`, log `data/domains/_withdraw-pt-e-2026-12-09.json`): **Vienna 0 confirmed** (waste levy on the owner, Wiener AWG §38; sewer fee on the registered water customer, who is the owner unless the owner consents in writing to the tenant, KKG §14 with WVG §7; tenants pay only through operating costs, MRG §21). **Lisbon and Porto withdrawn to gaps:** both bill the occupant a municipal waste tariff and a sewer tariff on the water bill (Lisbon RGTPOR arts. 20, 37, 46; Porto Reg. 26/2019 arts. 49, 55, 60). Porto's 2026 fixed waste part is €31.68 a year, but Águas do Porto's sewer tariff page is blocked; Lisbon's fixed parts (€63.66 a year) are printed only in the 2024 republished regulation's economic report, headed as the 2015 tariffs.

Archive rows, A / B / E in USD, before (2026-08-14 lock, after this morning's corrections) → after:

| City | A | B | E |
|---|---|---|---|
| Vienna | 70,364 → 71,040 | 0 | 0 |
| Brussels (Ixelles) | 92,564 → 93,525 | 0 | 0 |
| Zurich / Geneva / Lausanne | 39,766 → 40,946 / 47,184 → 48,379 / 49,294 → 50,562 | 2,811 → 2,639 | 0 |
| Prague | 49,263 → 49,278 | 0 | 0 |
| Berlin, Munich, Stuttgart | 78,245 → 78,345 | 0 | 0 |
| Copenhagen | 73,292 → 77,253 | 185 → 173 | 0 |
| Tallinn | 38,906 → 39,047 | 3,600 | 0 |
| Madrid / Barcelona | 67,921 → 68,559 / 72,064 → 72,901 | 0 | gap |
| Helsinki | 61,350 → 62,248 | 13,140 | 0 |
| Paris, Nice | 57,816 → 58,815 | 14,557 → 14,766 | 0 |
| Dublin, Cork | 74,528 → 75,808 | 1,395 → 1,304 | 0 |
| Tel Aviv / Ramat Gan / Herzliya | 63,567 → 66,288 | 10,800 → 3,014 | 1,362 → 1,242 / 1,695 → 1,546 / 639 → 583 |
| Milan | 80,309 → 80,417 | 0 | 134 → 125 |
| Luxembourg City | 73,928 → 75,145 | 0 | 0 |
| Amsterdam / Eindhoven | 77,393 → 78,161 | 0 | 409 → 382 / 267 → 249 |
| Oslo | 68,211 → 67,845 | 0 | 0 |
| Warsaw, Kraków | 73,721 → 74,874 | 3,600 | 0 |
| Lisbon / Porto | 85,134 → 82,661 / 85,134 → 84,315 | 0 | 0 → gap |
| Stockholm / Gothenburg | 71,519 → 72,982 / 75,220 → 76,712 | 0 | 0 |
| London / Cambridge | 68,672 → 69,285 | 2,975 → 2,861 | 2,136 → 2,054 / 2,500 → 2,404 |

Sourced rows across all countries were re-based the same way: UK 19, France 19, Germany 11, Netherlands 8, Switzerland 10, Italy 7, Spain 5, Belgium 3, Poland 4, Canada 16.

**Canada VAT** (16 cities, 112 cells): basic groceries 0% everywhere (CRA; BC, Manitoba and Québec exempt or zero-rate them too). Restaurant / clothing / standard: Ontario 13/13/13 (HST; Ontario rebates its 8% on prepared food orders of $4 or less, GI-064), Nova Scotia 14 (HST since 1 April 2025), Alberta 5 (GST, no PST), BC 5/12/12 (gov.bc.ca: food including restaurant meals is PST-exempt), Manitoba 12/12/12 (RST Act s. 3(4.2) leaves restaurant food taxable; general rate 7%, s. 1(1)), Québec 14.975 (GST + QST; Revenu Québec restaurants page). `prices_include_tax` = false: ETA s. 223(1) lets the seller show tax separately or say it is included, and Competition Act s. 74.01(1.1) lets a price leave out taxes imposed by law; no law requires tax-inclusive shelf prices.

**Canada crime** (Statistics Canada police-reported crime by police service, 2025, released 2026-07-22): 10 city rows filled where the police service polices exactly the city (Toronto, Vancouver, Winnipeg, Calgary, Edmonton, Hamilton, Victoria, London, Barrie, Kingston). Homicide, robbery and breaking-and-entering are StatCan's printed rates; every count ÷ StatCan's 2025 city population reproduces them. Assault is serious assault = levels 2 + 3 (StatCan tables the levels separately), computed from the counts, with the all-levels figure in the note. Montréal (the SPVM polices the whole island) and Oshawa (Durham Regional Police) are gaps naming the mismatch. The metro rows (Ottawa–Gatineau, Kitchener–Waterloo–Cambridge, St. Catharines–Niagara) and Halifax keep their stored CMA values. Kingston's row carries StatCan's cyber-attack undercount warning. Country road deaths: Transport Canada 2024, 4.9 per 100,000 (Ontario and Alberta preliminary); no official city series. Terror: no official Canadian count of attacks, attempts or deaths; StatCan's terrorism-violation incidents (68 in 2024) count offences, not attacks, so all terror cells are gaps that say so.

**Canada E** (occupier-owed levies; property tax is the assessed owner's in every province whose statute was read: Ontario Assessment Act s. 17(1) with Municipal Act ss. 339, 349 / City of Toronto Act s. 314; Vancouver Charter s. 413; BC Community Charter s. 251; Alberta MGA ss. 304, 331; Winnipeg Charter s. 332). Class flat: a one-bedroom rental in a multi-unit building with a building water meter and building waste collection. **E = 0** with each city's provisions in the note: Toronto (utility bill on the registered owner, Code ch. 849), Ottawa (water charges a lien on the owner's land, By-law 2025-227 s. 92; waste fee on the owner, 2024-453 s. 22(1)), Calgary (MGA s. 42; cart fees only for buildings of four units or fewer), Edmonton (Bylaw 20363 s. 5: owner on title or the building's utility account), Winnipeg (multi-unit waste fee charged to owners; by-law 30/2025 itself unreadable), London (7+ units on a bulk meter), Kingston (over 3 units on a commercial meter), Barrie (owner responsible even when a tenant is billed, By-law 2016-115 s. 8.3, 8.16), St. Catharines (account stays in the owner's name), Oshawa (Durham opens residential accounts in the owner's name, By-law 89-2003 s. 22(1)). **Vancouver E = CAD 24.00 ($16.86)**: the street-cleaning levy per dwelling unit, which 'the owner or occupier of … an apartment or rental apartment must pay' (Solid Waste By-law 8417 s. 7.6(2), s. 10.1(1), s. 10.8). **Gaps:** Hamilton (occupier jointly liable for water and stormwater, but only for building-level charges; none is billed to one flat) and Kitchener (the by-law on who owes the $4.67 per-unit stormwater charge returned 403). **Filled 2026-12-10, E = 0:** Montréal (by-law 26-004 taxes the property; Lachine's per-dwelling charge and the school tax are the owner's; a tenant can be made to pay property tax under the Cities and Towns Act s. 498 but deducts it from rent, s. 497), Halifax (property assessed to the owner; from 13 July 2026 rental water accounts go to the landlord), Victoria (apartment buildings use private waste collection, so the City's per-unit fee does not arise for the class flat; a building on City collection would pay $287.79 a unit).

## New countries, 2026-12-10 (computed at the 2026-12-07 rates)

- **Japan** (Tokyo, Osaka, Kyoto, Kobe), statutes read through the e-Gov law API. A = income tax (art. 89 scale, ¥1.95M employment deduction, no basic deduction above ¥25M of income) + 2.1% reconstruction surtax + inhabitant tax on the same income (6% municipal + 4% prefectural; 8% + 2% in the designated cities; each city's per-capita levies and prefectural forest taxes) + employee social insurance (Kyokai Kenpo health at each prefecture's FY2025/FY2026 rate on the ¥1.39M top grade, the 0.23% child-support levy from April 2026, pension 9.15% on the ¥650,000 cap, employment insurance). Tokyo ¥11,705,823 ($72,810.99), Osaka $72,887.17, Kyoto $72,829.95, Kobe $72,887.11. B = 0 (pension is public; iDeCo voluntary). E = 0 (fixed-asset and city-planning taxes are the owner's, Local Tax Act arts. 343, 702; household waste is free or charged per bag or kg). VAT 8% food, 10% eat-in restaurant and standard; shelf prices must include tax (Consumption Tax Act art. 63).
- **Monaco**: no personal income tax for a non-French resident (MonServicePublic; BOFiP on the 1963 convention). A = CAR pension 6.85% to its ceiling + unemployment 2.40% = €9,033.84 ($9,815.26); CCSS health is employer-only. B = the employee's AGIRC-ARRCO share collected by the CMRC, €13,360.08 ($14,515.72), classed like France's. E: the tenant pays the 1% leasehold duty on rent plus charges, but there is no Monaco rent figure, so it is a gap. VAT 5.5% food, 10% restaurant, 20% standard (Code des taxes sur le chiffre d'affaires arts. 51, 52-0, 56); no Monegasque price-display rule found, so `prices_include_tax` is a gap.
- **Gibraltar**: income tax on the lower of the two systems (the gross-income system, after the £1,500 pension deduction) + employee social insurance 10% capped at £2,121.21 = £36,317.58 ($47,191.06). B = 2% workplace pension by statutory default (Private Sector Pensions Act 2019 ss. 10-11; opt-out allowed), £2,770.51. E: general rates fall on the occupier at 60p per £ of net annual value (Public Health Act s. 272, Sch. 3), but the flat's NAV is per property and was not read, so it is a gap. No VAT at the till: the 15% transaction tax from 15 July 2026 is charged at import on customs value, so food and restaurant are 0, standard and clothes are gaps explaining why, and shelf prices include whatever tax there is.
- **Hungary** (Budapest): 15% income tax + 18.5% employee contribution, no ceiling = HUF 20,505,618 ($60,300.00). B = 0. E = 0 for a flat let by a private person (communal tax falls on tenants only of flats not owned by private persons, Htv. § 24; building tax owner's; waste fee per bin, billed to the condominium). VAT: bread 18%, meat/fish/eggs/fresh milk 5%, fruit and vegetables 27%, restaurant 5%, standard 27%; prices must include VAT (Fgytv. § 14(5)).
- **Romania** (Bucharest): income tax 10% + CAS 25% + CASS 10%, no caps. **Pillar II (4.75% of gross, mandatory to age 35, paid from the employee's CAS into a personal account) is B**: A RON 325,557.22 ($66,150.00), B RON 42,078.83 ($8,550.00). E = 0 in all six sectors (building tax owner's, art. 455; block waste contracted by the owners' association). VAT 11% food and restaurant, 21% standard; prices include VAT (HG 947/2000).
- **Serbia** (Belgrade): salary tax 10% above RSD 34,221 a month + contributions 19.9% to the RSD 732,820 monthly cap + **annual income tax on 2026 income**, which needs the 2026 average wage (published about February 2027): estimated from the January–September average, flagged `estimate`. A RSD 3,990,934.16 ($36,711.38). B = 0. **E RSD 10,165.05 ($93.51)**: Belgrade's waste charge per m², owed by the owner, tenant or other user (city ordinance art. 6, 35-36), 45 m² at the 2026 prices incl. VAT. VAT 10% food, 20% restaurant and standard.
- **Moldova** (Chișinău): health premium 9% (employee) + income tax 12% on gross less the premium; no employee social contribution = MDL 667,900.47 ($35,856.00). B = 0. E gap: no city sanitation tax in 2026, but the city waste company charges MDL 17.50 a person a month in blocks and the act saying who owes it was not read. VAT 8% bread, dairy, fresh produce and restaurant; 20% meat and standard. Tax Code read on the e-lex.md mirror (legis.md blocked).
- **Latvia** (Riga): income tax 25.5% to the €105,300 social-insurance cap and 33% above (art. 15), €570 a month untaxed minimum, employee social insurance 10.5% plus the 10.5% solidarity tax above the cap (the year-end refund goes to the employer only) = €57,988.80 ($63,004.80). B = 0: the 2nd-pillar 6% is carved out of the combined employer + employee contribution, not paid by the employee. E = 0 (real-estate tax on the owner; Riga's waste contract held by the owner or manager). VAT 12% bread, milk and fresh produce from 1 July 2026, 21% meat and restaurant.
- **Greece** (Athens, Thessaloniki): 2026 scale 9/20/26/34/39/44% with the automatic 9% on €10-20k for ages 26-30 (ν. 5246/2025), employee EFKA 13.37% to €7,761.94 a month on 14 statutory payments = €66,970.76 ($72,763.70). B = TEKA 3% into a personal account (compulsory for anyone first insured from 2022) €3,260.01. **E: the cleaning-lighting fee and the electrified-spaces tax, owed by whoever owes the electricity bill** (ν. 3979/2011 art. 43; ν. 5314/2026 art. 390): Athens €77.85, Thessaloniki €114.30 (zone A). VAT 13% food and restaurant, 24% standard. Scale read in taxheaven's copy of the AADE circular (AADE returned 403).
- **Slovakia** (Bratislava): new 2026 bands 19/25/30/35%, social insurance 9.4%, health 5% uncapped = €64,084.08 ($69,627.32). B = 0 (pillar II is paid from the employer's share). E gap: the tenant owes the city waste fee (zákon 582/2004 § 77(2)(a)), but Bratislava prices it by the building's container volume. VAT 5% on fresh bread, milk, meat, vegetables and restaurant food, 23% standard.
- **Lithuania** (Vilnius): 20/25/32% on gross, social insurance 12.52% to 60 average wages, health 6.98% uncapped = €68,074.00 ($73,962.37). B = 0 (pillar II by contract only from 2026). E = 0 (Vilnius waste levy on owners). VAT 21% on all lines. Statutes read on Infolex (official register behind a bot check).
- **Bulgaria** (Sofia): flat 10%, employee contributions 11.58% (excl. the universal fund) to the cap (€2,111.64 a month to July, €2,300 from August) = €19,248.21 ($20,913.17). B = universal pension fund 2.2% employee share, €578.19. E = 0 (property tax and waste fee on owners, ЗМДТ arts. 11, 64). VAT 20% on all lines.
- **Croatia** (Zagreb): 23%/33% Zagreb rates above a €600 monthly allowance, with the automatic 50% reduction for ages 26-30, pension 15% pillar I (A) + 5% pillar II (B) to €11,958 a month = A €51,448.65 ($55,898.93), B €7,174.80. E = 0 (utility charge, waste charge and property tax on owners). VAT 5% basic food, 13% restaurant, 25% standard.

## United States, 2026-12-10

Federal stays the archive's (2026 standard deduction $16,100, the 2026 brackets, Social Security to $184,500, Medicare): $45,704 at $180,000, re-checked against the IRS 2026 page. Each row adds state and local income taxes and every mandatory employee payroll contribution. B = 0 everywhere (state auto-IRAs apply only without an employer plan and allow opt-out). E is a named gap on every new US row: property tax is the owner's (read for CA, AZ, UT, TX, FL), but no city or county fee ordinance (per-unit solid-waste, stormwater, rent-registration pass-throughs) was read. Sales tax is the combined rate at the place; `prices_include_tax` = false.

- **West** (21 new rows): California $60,394.86 (2026 Schedule X; standard deduction $5,900 and exemption credit $158 taken from EDD's 2027 tables; SDI 1.3% uncapped; no local income tax, R&TC 17041.5); Mercer Island, Sammamish $48,200.89 (WA Cares 0.58% + WA PFML employee 71.43% of 1.13%); Lake Oswego, West Linn $63,230.90 (Oregon tax, Paid Leave 0.6%, transit 0.1%, Metro housing tax; Lake Oswego's Clackamas part); Cherry Hills Village, Highlands Ranch $53,707.60 (CO 4.4% + FAMLI 0.44%, the 2026 rate after SB 25-144); Phoenix, Tucson $49,801.50 (AZ 2.5%); Las Vegas $45,704.00; Salt Lake City $53,714.00 (UT 4.45% for 2026).
- **West archive corrections** (archive first, logged): Palo Alto, Mountain View, San José, San Diego $60,538.98 → $60,394.86 (2025 CA amounts → 2026); **Seattle $45,704.00 → $48,200.89** (WA Cares and WA PFML were missing); **Portland $61,442.40 → $64,062.40** (federal-tax subtraction is $0 above $145,000 AGI, no exemption credit above $100,000, Arts Tax $50 for 2026, Paid Leave and transit tax were missing, Metro and Preschool for All follow); **Denver $52,984.60 → $53,776.60** (FAMLI was missing).
- **South and Midwest** (28 new rows): Texas and Florida rows $45,704.00; Baltimore, Potomac $60,078.20 (MD + 3.20% local); McLean, Great Falls $55,239.90 (VA); Atlanta $53,937.50 (GA 4.99%, HB 463); Charlotte $52,377.28 (NC 3.99%); Chicago $54,469.21 (IL 4.95%); Cleveland, Columbus $54,717.38 and Cincinnati $53,457.38 (Ohio + city 2.5% / 1.8%; their main school districts levy no income tax); Detroit $57,408.85 (MI 4.25% + city 2.4%); Minneapolis $57,792.94 (incl. MN Paid Leave employee 0.44% from 2026); Milwaukee $54,603.36 (renter's school property tax credit of $300 left out, finding 19). Archive Austin, Dallas, Miami and DC reproduce exactly. Atlanta's sales-tax cells are gaps (Georgia DOR site down). Rate changes found: Palm Beach County 6.5% from 2026, Chicago 10.50% from 1 August 2026 (groceries 1.5%), Charlotte 8.25% from 1 July 2026, Fairfax County 4% meals tax from 2026.
- **Northeast** (31 new rows): Queens, Bronx, Staten Island $62,388.18 (NYS tax with the high-income recapture $10,147.65, NYC tax $6,541.72 less the $448.30 refundable NYC school tax credit, NY SDI $31.20, PFL $411.91); Albany and the NY suburb/county rows $56,294.76 (county rows priced at the county seat; Yonkers residents would add the city surcharge); New Jersey rows $55,889.07 (NJ tax + employee UI/WF/DI/FLI $909.02; the tenant property-tax deduction or $50 credit left out, finding 19); Connecticut rows $56,654.00 (incl. both benefit recaptures and CT Paid Leave 0.5%); Massachusetts rows $55,212.00 (5% after the $2,000 FICA deduction and $4,400 exemption; PFML 0.46%; rental deduction left out, finding 19); Providence $53,752.13 (incl. TDI 1.1% to $100,000); Portland ME $58,575.28 (incl. paid leave 0.5%); Fox Chapel $53,208.00 and Upper St. Clair $53,748.00 (PA 3.07% + UC 0.07% + local EIT 1.0% / 1.3% + LST $52). E = 0 for Queens, Bronx, Staten Island (NYC water and sewer charged to the owner, residential trash free) and Albany (trash fee on the owner's tax bill); gaps elsewhere.
- **Northeast archive corrections**: Manhattan, Brooklyn $62,393.89 → $62,388.18 (NY SDI and PFL were missing, the NYC school tax credit too); **Boston $54,484.00 → $55,212.00** (MA PFML missing; FICA deduction missing; rental deduction left out); Pittsburgh $56,682 → $56,808 and Philadelphia $57,957.50 → $58,083.50 (the employee's PA unemployment withholding 0.07% was missing). **Boston VAT corrected** archive-first (`data/snapshots/d-rules.json`, `data/tax/basket_d_rules.json`, `scripts/build_d_rules.py`, then the domain cells): restaurant 6.25% → 7% (Boston's 0.75% local meals excise since 2009), and clothing over $175 is taxed only on the excess; `scripts/compute_d.py` now handles both threshold rules (NY: the whole price at or above $110; MA: only the excess over $175) and a non-zero rate below the threshold (Nassau, Suffolk).

**US E, West** (2026-12-10, provisions per row in each note): E = 0 for 18 rows, each item checked cited to the provision that puts it on the owner or the building's utility account (e.g. Cal. R&TC 405(a) for property tax; S.F. Health Code 291.1, Sacramento City Code 13.10, Los Altos Hills 6-3.03 for refuse; Oakland and San Francisco rent-program fees are the owner's with an optional half pass-through; RCW 59.18.060(10) puts refuse on Washington landlords). **Los Angeles E = $18.51**: LAMC 66.41(c)(2) makes the tenant of a separately metered unit pay half of the multi-family bulky-item fee ($3.04 a month, $3.13 from July 2026). Gaps: West Linn (who owes the per-dwelling street and park fees in a shared-meter building; the code site returned 403) and Cherry Hills Village (sewer fee liability; municode 403).

**US crime, roads and terror** (80 new US rows; `scratchpad/us_crime_me.py` on the FBI Crime Data Explorer downloads the subagents had fetched): city rows use the archive's method, FBI CDE summarized agency data for 2024 / CDE agency population x 100,000, stored only when the agency reported all 12 months. Aggravated assault is the serious-assault line. The three NYC boroughs use NYPD's 2024 precinct table summed by borough over Census 2024 county populations, because the CDE has the NYPD only citywide. County rows are the sum of every CDE agency in the county over the Census county population, stored only if every populated agency reported all year: Rockland filled; Nassau, Suffolk, Westchester, Orange, Middlesex-Monmouth, Broward and Sarasota-Manatee are gaps naming the agencies with missing months. Gaps where no agency matches the row: unincorporated places policed by a county force (Potomac, McLean, Great Falls, Rancho Santa Fe, Fairbanks Ranch, Highlands Ranch, Portola Valley), Las Vegas Metro (city plus unincorporated Clark County), Great Neck, Roslyn, Short Hills (inside Millburn Township), the survey regions (Northern NJ, MetroWest, Southern Fairfield, South Palm Beach) and 'Lakewood / Ocean County'. Orlando is a gap: its 2024 CDE record lists the department as reporting every month with zero offenses on all four lines, which is not a usable report. Chicago's aggravated assault (128 per 100,000, steady every month) is the FBI's published figure. Country road deaths: FARS 2024, all fatalities / Census 2024 population. City road deaths: FARS 2024 fatalities filed under the city name / Census 2024 place population, stored only where FARS 2023 or 2024 has records under that name (otherwise a gap, since a zero could be a different spelling). Terror: gaps (no official US annual series), as in the archive.

**Later on 2026-12-10** (Sonnet subagents writing patches, applied one at a time through `fill_cells.py`):

- **US E, Northeast and South**: E = 0 for 13 Northeast rows and 26 South rows, each with the provisions that put property tax, refuse, water and sewer on the owner or the building's account; gaps for the rest (Nassau, Suffolk, Westchester, Orange, Great Neck, Roslyn, Northern NJ, MetroWest, Lakewood, Tenafly, Cherry Hill, Lexington, Fox Chapel, Upper St. Clair, San Antonio, South Palm Beach), each naming the unread provision. San Antonio's environmental fee and Austin's Clean Community and Transportation User fees follow the electric account (finding 41).
- **Crime**: European suburbs (67 cells: French SSMSI commune data without homicide, Dutch police data, Swiss cantonal data, Belgian, Finnish, Swedish and German cells; gaps where the reporting area is wider than the suburb); Japan's four cities (prefectural police figures for the 23 wards, Osaka, Kyoto and Kobe; Kyoto's burglary covers all premises, Kobe's is a gap), Moldova and Serbia roads, Gibraltar roads (no fatal collision in 2024/25); Vilnius, Bratislava, Sofia, Bucharest (homicide and robbery), Budapest burglary. Gibraltar homicide is a gap: the police report's 'Murder/Manslaughter' count includes attempts.
- **Belgian VAT** for Antwerp, Lasne and Rhode-Saint-Genèse: 6% food, 12% restaurant food, 21% clothes and standard; prices include VAT (FPS Finance and FPS Economy pages via the Internet Archive; the decree annex itself stayed unreadable).
- **Lisbon and Porto E filled** (`scripts/_restore_pt_e_2026_12_10.py`, archive first): Lisbon €63.66 a year ($69.17) from the council's 2026 sewer and waste tariff sheets; Porto €55.95 ($60.79), sewer from the 2026 Águas e Energia do Porto sheet (Internet Archive copy) plus the Porto Ambiente waste part. Fixed parts only; no VAT on municipal fixed tariffs (AT Ofício Circulado 25031/2024).
- **Strasbourg and Metz A** (`west_tax.fr(alsace=True)`): the Alsace-Moselle local health regime adds 1.30% of uncapped gross (regime-local.fr: same base as CSS L.242-1), deductible for income tax: A €55,491.74 ($60,291.75). Every city row now has tax A and B (177/177).
- **Oslo restaurant VAT corrected 12% → 25%** (archive first: `scripts/build_d_rules.py`, `data/tax/basket_d_rules.json`, `data/snapshots/d-rules.json`, then the domain cell). The archive's own source, Skatteetaten's 2026 rate table, lists 12% only for passenger transport, cinema and room letting; served food takes the 25% normal rate. `scripts/compute_d.py` re-run: **Oslo D $793.43 → $898.62** (0.50% of gross), the four restaurant lines (Big Mac, cappuccino, pizza, dinner for two) now at 25%.
- **Three more archive VAT rules corrected** (`scripts/_fix_vat_at_ee_lu_2026_12_10.py`, archive first: `build_d_rules.py`, `basket_d_rules.json`, `d-rules.json`, then `compute_d.py`, then the cells). The archive had taken these from the Your Europe summary:
  - **Tallinn** food and restaurant 9% → **24%**. EMTA's 9% list covers only books, medicines/medical items and press; 13% is accommodation.
  - **Luxembourg City** restaurant 8% → **3%**. Loi TVA, Annexe B point 9: restaurant services, excluding the alcoholic-drinks part.
  - **Vienna**: from 1 July 2026, BGBl. I Nr. 37/2026 (UStG § 10 Abs. 1a, Anlage 3) taxes these basket items at **4.9%**: milk, bread, rice, pasta, flour, butter, yoghurt, frozen peas, eggs, potatoes, tomatoes, onions, cucumbers and apples. Bananas (CN 0803), cheese, cottage cheese, tuna, oil, cereal, peanut butter, sugar, coffee, meat and fish stay at 10%.
  - `compute_d.py` now takes per-item `sku_rates` where an item's legal rate differs from its category's rate.
  - No D figure changed: none of the three rows has a complete basket (Vienna lacks only the cappuccino).
  - The other 31 archive rules were then audited against primary law (`scripts/_fix_vat_audit_2026_12_10.py`, same archive-first order; finding 45).
- **Archive VAT audit applied** (26 of 31 rules changed; Israel, UK, Ireland, Netherlands, Denmark and Portland matched the law).
  - **Systematic error:** the rule builder put soft drinks (100% orange juice, still water) and chocolate at the standard rate. Corrected where they are food:
    - 5.5–6%: France (drinks only), Belgium.
    - 10% or less: Spain 10%, Finland 13.5%, Sweden 6% from 1 April 2026, Switzerland 2.6%, Czechia chocolate 12%.
    - 0%: California, Massachusetts, Pennsylvania, DC, Denver (drinks), Texas and Florida (drinks), Washington (candy and juice), New York (juice).
  - **Item-level rates** (new `sku_rates`):
    - **Spain:** tuna, pasta, butter, cereal, peanut butter, sugar and coffee 10%. The 4% list is bread, flour, milk including yoghurt, cheese, eggs, natural produce and olive oil.
    - **Italy:** eggs, yoghurt, tuna, sugar, cereal and peanut butter 10%; roasted coffee 22%; bar beer 10%.
    - **Portugal:** juice 6%, mineral water 13%, wine 13%; sugar, coffee, peanut butter, sweetened corn flakes and shrimp 23% (Lista I covers fish and molluscs, not crustaceans).
    - **Poland:** juice 5%, sugar 8%, coffee 23%, shrimp 23% (Annex 10 excludes CN 0306–0308).
    - **Café cappuccino at the drinks rate:** Germany 19%, Belgium 21%, Poland 23%, Czechia 21%. Their catering rates exclude drinks.
  - **US alcohol:** Boston packaged alcohol 0% (c. 64H s. 6(g)); DC 10.25% off-premises and 10% in bars; Denver 8.00%; Philadelphia bars 10% (city liquor tax).
  - **Kept as stored, with reasons:**
    - French milk chocolate stays 20%; the basket bar is "Chocolat Lait", and only plain chocolate is 5.5%.
    - Miami's conditional 1% surtax stays out, per the earlier decision on conditional surtaxes.
    - Philadelphia's packaged six-pack depends on the seller's licence.
    - Bottled water stays taxable in Washington and New York.
  - No computed D changed: no corrected row has a complete basket. The domain cells keep their headline category rates; their notes now give the item-level rates.
- **Israeli suburb crime** (Israel Police 2024 records, same method as the Israeli cities):
  - **Savyon** (code 587, 4,494 residents): assault 22.25, burglary 111.26 per 100k; no homicide or robbery.
  - **Kfar Shmaryahu** (267, 2,077 residents): assault 96.29, burglary 96.29.
  - **Neve Monosson:** police statistical area 94000008 'Neve Efraim (Monosson)' in Yehud-Monosson, CBS 2022 area 8, 2,810 residents. Burglary 177.94; no homicide, robbery or assault.
  - **Rishpon, Ga'ash, Shefayim:** gaps. Their cases carry only the Hof HaSharon regional council, not the locality.
  - Small populations: one case moves a rate by 22–48 points.
- **Suburb national crime fields** (74 non-US suburbs):
  - Road deaths: Eurostat sdg_11_40 re-read 2026-12-10. Values match the city rows: 2024, UK 2018 (latest printed). Israel uses WHO GHO RS_198 2021, 4.2, as its city rows do.
  - National terror counts: the same TE-SAT 2024 / Independent Reviewer / CBS tables as each country's city rows.
  - Suburb-level terror: gaps (national series only). Switzerland and Norway: gaps (outside TE-SAT; national report not read).
- **Place facts for 127 merged cities** (transit, car-needed, nature, tech hours):
  - The patch is the city core, or for county-type US rows the town named in their tax cells.
  - Transit is stated from the operator's own pages. Travel-time bands and walkability are map judgements. A few statements rest on general knowledge, flagged in the notes (Leeds has no tram, the Venice mainland tram, JR and private rail in Japan).
  - Tech hours:
    - US 38.7 (BLS CES NAICS 5415, national, Oct 2026 preliminary).
    - UK: ONS ASHE 2026 provisional, IT professionals by region.
    - France: Syntec, 35.
    - Germany: Destatis J62, national, 39.3.
    - Switzerland: the federal statistics office's IT figure, 41.3.
    - Italy: metalworking agreement, 40.
    - Netherlands: ICK agreement, 40.
    - Belgium: Joint Committee 200, 38.
    - Canada: gaps. StatCan's NAICS 5415 hours cover hourly-paid employees only.
    - Japan, Spain's merged rows and most eastern rows: gaps.
- **Place facts for the 106 suburbs.** The patch is the suburb itself; transit is the service in the suburb and the trip to the parent city's core.
  - Sources: operator timetables and GTFS feeds (Israel's Ministry of Transport feed, HSL, SWR, Koleje Małopolskie, Palm Bus; US feeds matched to Census boundaries for Wednesday 16 Dec 2026).
  - Car-needed: yes 36, sometimes 51, no 19. Every US suburb is "yes" or "sometimes".
  - Nature: 74 values; 32 gaps where no official page was read.
  - Tech hours: the parent's series re-read; gaps where the parent is a gap.
  - Notable:
    - Atherton has had no Caltrain station since Dec 2020.
    - Mercer Island has had the 2 Line light rail since March 2026; Sammamish lost bus 554 this autumn.
    - Westlake Hills, Lakeway, Fairbanks Ranch and Highland Park have no stop inside the town.
    - Zabierzów's rail timetable expires on 12 December.
  - The US suburbs and the 48 merged US cities carry BLS 38.7 (Oct 2026). The 16 archive US cities still carry 38.4 (June 2026), the same series at an older month.
- **Nordic suburbs** (Djursholm, Danderyd, Hovås, Särö, Charlottenlund, Vedbæk, Holte, Asker, Stabekk, Kauniainen, Westend): A from the country engines with each municipality's 2026 rates (e.g. Danderyd A SEK 757,855.29, Charlottenlund DKK 539,007.01, Kauniainen €56,393.25), B as the city rows, E = 0 with the owner-liability provisions, national VAT re-read for each row, Finnish health contributions; Swedish, Danish and Norwegian healthcare cells are gaps.
- **US suburb healthcare** (32 rows): the employee Medicare tax, 1.45% of $180,000 = $2,610 (IRS Publication 15), re-read for each row as for the US cities; already inside A. Second premium a gap (no employer plan priced).
- **Israeli suburbs** (Savyon, Rishpon, Neve Monosson, Kfar Shmaryahu, Ga'ash, Shefayim): A ₪218,022.40 and B ₪9,913.68 from the national engine; health tax ₪28,814.18; national VAT re-read. E = arnona for 45 m² from each authority's 2026 order: Savyon ₪2,175.30, Kfar Shmaryahu ₪2,048.40, Neve Monosson (billed by Yehud-Monosson) ₪2,554.65; in Hof HaSharon, arnona plus the local-committee tax: Rishpon ₪2,850.30, Ga'ash ₪2,684.25, Shefayim ₪2,681.10 (finding 43).

**Healthcare for the new countries** (from the tax engines' itemised employee health contribution, each already inside A): Japan (Kyokai Kenpo employee half, less the child-support levy collected with it from April 2026) Tokyo $5,114.90, Osaka $5,264.48, Kyoto $5,142.57, Kobe $5,253.22; Hungary 7% health share of the 18.5% contribution (Tbj. § 26) $12,600.00; Romania CASS 10% $18,000.00; Serbia 5.15% $4,165.93; Moldova 9% $16,200.00; Slovakia 5% $9,000.00; Lithuania PSD 6.98% $12,564.00; Bulgaria 3.2% to the cap $913.76; Croatia and Monaco 0 (employer-only health contribution); Latvia 0.5% employee health share of the social contribution on the €105,300 cap (Finance Ministry split) $572.04; Athens and Thessaloniki 2.05% EOPYY health (1.65% in kind + 0.40% cash) on capped pay $2,420.37. Gibraltar is a gap: health is funded from the combined 10% social insurance, with no printed health share.

**Roads and terror for the new EU rows** (Riga, Athens, Thessaloniki, Bratislava, Vilnius, Sofia, Zagreb, Budapest, Bucharest): country road deaths from Eurostat sdg_11_40 and TE-SAT 2024 country counts (Greece 1 attack; the others none), as for the other EU rows. City road deaths from Eurostat urb_ctran where the code is the city (Riga, Vilnius, Sofia, Zagreb); gaps where it is a greater-city area (Athens, Thessaloniki, Bratislava, Budapest) and for Bucharest, whose series stops in 2008.

## The owner's decisions, 2026-12-10 (Q1–Q9, all as recommended)

1. **Rent (finding 46):** apply the method's 45 m² rule to official one-bedroom series on merged rows (labelled `assumed_45m2`). All-dwelling averages stay gaps.
2. **Class flat (finding 41):** it has its own electric meter, with a building water meter and building waste collection as before. Per-unit fees on the electric account count in E (Austin, San Antonio; Los Angeles stays).
3. **Renter credits (finding 19):** statutory renter credits and deductions with no binding income test at this income go into A (Ireland, Portugal, Wisconsin, New Jersey, Massachusetts, and any others found).
4. **US car tax (finding 48):** add state and local vehicle sales tax to `tax_on_new_usd`; the destination fee is shown separately.
5. **Broadcasting levies (finding 21):** device-free household levies owed by the occupant go into E (Germany, Austria, Switzerland), plus those billed on the flat's own electricity contract (Italy, Portugal, others found). Receiver-based fees (NHK, UK and Irish TV licences) stay out.
6. **Agreement pensions (finding 7):** B counts statute-only defaults. The Netherlands and Italy stay B = 0.
7. **IRS Jovem (finding 18):** A unchanged; the Portuguese notes give the saving by year.
8. **Canadian assault (finding 25):** re-read Halifax, Kitchener–Waterloo–Cambridge and St. Catharines–Niagara at levels 2+3.
9. **Tech hours (finding 47):** one series per country: a statistical series where one exists, else the main agreement. Archive rows are re-read too.

**Applying the decisions (2026-12-10, evening):**

- **Rent, UK (decision 1):** 11 merged UK rows: ONS one-bed average (Sept 2026) ÷ 45 m².
  - Values: Gateshead $17.13, Liverpool $19.87, Nottingham $21.22, Leeds $22.61, Newcastle $23.56, Birmingham $24.08, Cardiff $26.27, Manchester $29.08, Brighton $34.47, Bristol $35.51, Oxford $38.87 per m² a month.
  - Glasgow, Edinburgh and Bournemouth stay gaps: ONS prints no city-grain one-bed figure for them.
- **Canadian assault (decision 8):** StatCan 35-10-0177-01, 2024, levels 2+3 only.
  - Halifax 638.65 → 175.82; Kitchener–Cambridge–Waterloo 766.37 → 219.73; St. Catharines–Niagara 354.60 → 114.32.
  - The level 1–3 sum reproduced the stored values exactly, so the right series was read.
- **IRS Jovem (decision 7), working for the Portuguese A notes:**
  - At this income the 55 × IAS cap (€29,542.15) binds in every year 1–10.
  - Exempt income still sets the rate (art. 12-B(4) → art. 22(4)), so the saving is the average rate (40.16%) × €29,542.15 = €11,864, plus €739 of solidarity surcharge.
  - Net of the municipal refund: about €11,973 a year in Lisbon and €12,288 in Porto, for up to 10 earning years and not past age 35.
  - Not available to anyone who has had NHR or IFICI.
  - Written into the Portuguese A notes (Lisbon and Porto archive-first, plus the four suburbs). The Cascais net saving is about €12,540.
- **Renter relief in A (decision 3).** Read from the statutes; rows with no rent on file assume the cap is reached, since the class flat's rent is far above it.
  - **Ireland** (7 rows): Rent Tax Credit €1,000 (TCA s.473B). A €69,772.30 → €68,772.30 ($74,721.07). Dublin and Cork archive-first.
  - **Portugal** (6 rows): rent deduction 15% up to €900 (art. 78-E, 2026 cap) plus general expenses up to €250 (art. 78-B), both off the tax before the municipal refund. Lisbon A €76,080.10 → €74,987.60, Porto → €76,481.39, Cascais suburbs → €77,676.42, Gaia suburbs → €76,481.39.
  - **Massachusetts** (Boston archive-first, Worcester, Springfield, Wellesley, Lexington): rental deduction $4,000 × 5% = −$200.
  - **Wisconsin** (Milwaukee): renter's school property tax credit −$300.
  - **Manitoba** (Winnipeg): Renters Affordability Tax Credit −CAD 625.
  - **New Jersey** (7 rows): tenant property-tax deduction, 18% of rent at the 6.37% rate, on the class flat's HUD FY2026 one-bedroom rent.
    - Northern NJ −$299.95, MetroWest −$250.69, Middlesex–Monmouth −$272.16, Lakewood −$227.03.
    - Suburbs, from HUD's figure for their own area (not stored as rent): Short Hills −$250.69 (Newark area), Tenafly −$418.28 (ZIP 07670), Cherry Hill −$272.43 (ZIP 08002).
  - **Ruled out by income or age tests:** California, Minnesota, DC, Michigan, Maine, New York, Maryland, Connecticut, Rhode Island, Ontario, Québec, BC, Vaud, the Spanish regions, Italy, Greece. Sweden's and Finland's public-service fees were already in A.
- **Broadcasting levies in E (decision 5),** 46 rows (`scripts/_add_broadcast_levies_2026_12_10.py`, archive-first for 10):
  - Germany €220.32 (Rundfunkbeitrag); Austria €183.60 (ORF-Beitrag, no regional surcharge in Vienna or Lower Austria); Switzerland CHF 335 (Serafe).
  - On the electricity bill: Italy €90 (canone RAI), Portugal €36.25 (CAV), Greece €36 (ERT), Serbia RSD 4,188.
  - Examples: Berlin E $0 → $239.38, Zürich → $393.11, Vienna → $199.48, Milan $125.40 → $223.19, Lisbon $69.17 → $108.55.
  - Receiver-based fees stay out (UK, Ireland, Poland, Czechia, Croatia, Japan).
  - The Cascais suburbs' E stays a gap (waste tariff unread).
  - Bulgaria has a meter-based fee in statute, deferred to 1 January 2027.
- **Own electric meter (decision 2):**
  - Austin E $0 → $322.54, archive-first: Clean Community fee $10.25, then $10.60 a month, plus Transportation User Fee (5+ units) $16.57 a month. Without the TUF (exempt on application with no car, or age 65+): $123.70.
  - San Antonio gap → $36.75: the environmental fee per electric meter account (City Code s.14-30(b)). The $2–2.25 parks line is not counted (no liability text read; with it $61.50).
  - Los Angeles stays $18.51.
  - The other archive US rows stay at 0 on the reading that their electric utilities bill no flat city fee; not researched row by row.
- **US car tax (decision 4),** all 64 US city rows (`scripts/_us_vehicle_tax_2026_12_10.py`, 16 archive-first):
  - State and local vehicle sales/titling tax on $37,195 (MSRP $36,100 + $1,095 destination).
  - Examples: Portland OR $185.98 (0.5% privilege tax), DC $929.88, Charlotte $1,115.85, Austin $2,324.69, NYC $3,301.06, Chicago $3,626.51, LA $3,812.49, Seattle $4,110.05.
  - The destination fee is shown separately.
  - `new_otr_local` still differs: archive rows include the $1,095, merged rows don't.
  - Recheck the quarterly rate tables (CA, WA, OH, UT) in January 2027.
- **Tech hours, one series per country (decision 9),** all 283 rows (`scripts/_tech_hours_one_series_2026_12_10.py`; the 50 archive rows in `data/snapshots/place-facts.json` first):
  - Order: a software/IT statistic (J62, NAICS 5415, IT occupations), else the software collective agreement, else the statistics office's NACE section J labelled "not J62", else a gap. A software agreement ranks above a section-J statistic, because section J also covers publishing, broadcasting and telecoms.
  - **Software/IT statistics:** US 38.7 (BLS CES 5415, Oct 2026); UK 37.0–37.5 by region (ASHE 2025 revised, which also fills Brighton and Oxford); Germany 39.3 (Destatis J62, paid hours); Switzerland 41.3; Ireland 37.6; Spain 39.4 (branch includes telecoms); Norway 37.9; Japan 39.4.
  - **Agreements:** France 35 (Syntec), Netherlands 40, Italy 40, Sweden 40 (a ceiling), Denmark 37 ("up to"), Belgium 38, Austria 38.5, Finland 37.5.
  - **Section J:** Israel 38.7 (CBS), and Eurostat 39.9–40.7 for Portugal, Poland, Czechia, Luxembourg, Estonia, Greece and the eastern rows.
  - **Gaps:** Canada (no all-employee NAICS 5415 series, no sector agreement), Moldova, Monaco, Gibraltar.
  - Consistent within each country. Not strictly comparable between countries: agreed, paid, usual and actual hours differ.
- **Rent, US and Canada (decision 1):** 63 of 64 merged rows. The one-bedroom figure ÷ 45 (`assumed_45m2`).
  - **US:** HUD FY2026 revised FMRs. Where HUD requires ZIP-level pricing, the city-hall ZIP of the main town (`grain: ZIP`); elsewhere the area-wide FMR. HUD's figure is a gross rent including utilities. FY2026 matches the archive's Austin cell; FY2027 has been in effect since 1 October 2026.
  - **Canada:** CMHC October 2026 one-bedroom average, at city grain, except Kitchener and St. Catharines (CMA grain); Halifax covers the regional municipality. CMHC's figure is an average contract rent in purpose-built apartments.
  - Ottawa stays a gap: CMHC prints Ottawa and Gatineau separately, and they are not averaged.
  - ZIP and metro grain can differ (Jacksonville ZIP $1,150 vs metro $1,382).
- **Rent, Europe and Japan (decision 1):** 16 official per-m² figures.
  - France: the ministry rent map, modelled asking rents including charges, 1–2 rooms; Bordeaux €18.54 … Cannes €22.80. Lyon's merged row is an OLL contract median (€13.70), so French rows mix asking and contract rents.
  - Germany: 2022 census, all existing tenancies, Leipzig €6.44 … Cologne €9.39.
  - Basel CHF 21.4, Bern CHF 20.9; Vilnius €12.92.
  - Japan (Retail Price Survey): Tokyo ¥2,971 … Kobe ¥1,680.
  - Wrocław (NBP annex blocked), Rotterdam (consultancy figure only) and 14 others stay gaps.

## Collect everything, 2026-12-10 (night) — the owner: "continue running agents until we have everything we need"

**Rules added**
- **Delivery-app exception (the owner):** Big Mac and cappuccino may take the chain's delivery-platform menu price (`price_kind: delivery_app`, fees excluded) when no in-store price is published. Written into `docs/v1-till-price-protocol.md`.
- **`price_includes_tax`** per till cell, for tax-inclusive sellers in tax-exclusive places (LCBO, SAQ).

**D for every row**
- `scripts/compute_d_merged.py` computes D for the 233 merged cities and suburbs. Prices come from `data/domains/till.json`; rules from `data/tax/basket_d_rules_merged.json` (60 new rules for the US, Canada, Japan, Monaco, Gibraltar and 10 European countries, researched from primary law), else the archive rule of the same country.
- The archive path (`compute_d.py`) is unchanged; archive rows' D cells follow `d-180k.json`.
- **D complete for 20 rows** (was 1):
  - Oslo.
  - All 16 UK cities, about $290–302 a year: UK food is zero-rated, so D is restaurant, clothes and alcohol.
  - Hamilton, London ON and Kitchener, about $183–194.

**Archive till corrections** (`scripts/_fix_archive_till_2026_12_10.py`, archive first)
- US archive `apples_1kg` was BLS APU0000FL2101, romaine lettuce: withdrawn in 15 rows.
- 91 clothing lines in archive rows were read from another country's shop and are withdrawn: Zara `/pt/`, Nike `/de/`, UNIQLO `/es/`, H&M `en_ie` and adidas.de for France, Germany, Austria, the Netherlands, Belgium, Luxembourg, Ireland, Spain, Portugal, Italy, Finland and Estonia.
- New board prices for archive rows are synced into `data/till/prices.json` (138 lines).

**Price passes**
- Applied after a filter, `till_filter.py` in the session scratchpad, which drops:
  - on archive rows, lines from a chain other than the locked one (Helsinki S-group, Prague Košík, Copenhagen REMA 1000, Frisco, Jumbo, ALDI, Migros, Tiv Taam, Wegmans, Target);
  - organic lines;
  - stores outside the row's place (Lakewood, Cleveland);
  - prices in another currency.
- Canada: Superstore listings tied to a Toronto store were not used for western cities.
- Applied so far: Canada (rounds 1–2), US groups 1–2, eastern Europe, Japan / Israel / UK / Ireland, south and Nordics, western Europe. Round 2 is running for all of them.

**More rules from the owner (2026-12-10), all in `docs/v1-till-price-protocol.md`**
- **Cappuccino fallback:** a named national café chain or McCafé where Starbucks can't be read.
- **Dinner without water:** 2 × median main when the menu lists no water.
- **Locked chain unreadable:** another named chain in the same city for the original 50 (`chain_fallback`).
- **Cucumbers sold per piece:** piece price ÷ 0.35 kg (`assumed_weight_kg`).

**Board (`compare.html`)**
- Overview grouped by theme: Money, Housing (with the 45 m² flat's monthly rent, derived), Safety (adds assault, burglary, road deaths), Getting there, Everyday life (adds car needed, tech hours), Climate (adds winter daylight), Community.
- The place panel opens with an "at a glance" block against Tel Aviv.
- Compare defaults to the headline view, with a switch to every field.
- New region filter.

**Restaurant and price sweeps applied:**
- Cappuccino in 53 cities, from substitute chains' delivery menus.
- Dinners in all 25 North American and 34 European cities that lacked one; pizzas; bar beer in 30 US cities.
- US group 1 rounds 2–4: Austin complete. USDA ERS national averages for apples, cucumbers and onions, since BLS stopped apples in 2017.
- Canada round 3: 10 cities complete.
- East round 2: national statistics-office averages for Prague and Bratislava.
- West round 2: clothing re-read from each country's own site; STATEC for Luxembourg.
- D complete for 46 rows.
- Dropped:
  - Hoboken (Northern NJ dinner) and Hewitt (Northern NJ beer): outside the row's area.
  - Target stores outside seven US towns.
  - Honeycrisp and beefsteak grades.
  - Riga's casino-spam menu.
  - Rozengrāls (not casual).
  - Irish baby cucumbers.

**UNIQLO line, archive D (2026-12-10 night)**
- `compute_d.py` skipped the UNIQLO line without counting it missing when the lock said the city has a store and no price was recorded. That is how Warsaw got D on a 43-line basket. Such a line now counts as missing unless the board marks it `no_store`. `compute_d_merged.py` now withdraws an archive row's D when the snapshot no longer has one.
- Fast Retailing's Group Outlets table (updated 2026-10-08) lists 2 stores in Poland, both in Warsaw, and none in Austria, Czechia or Estonia. Kraków, Prague, Tallinn and Vienna: `no_store`.
- Warsaw: a named gap. UNIQLO's only Polish web shop (`uniqlo.com/eu-pl`) prices in EUR, and the PLN shelf price isn't published, so Warsaw has no D.
- Known inconsistency, left as locked: `stores.json` says there is no UNIQLO in San Jose, San Diego, Philadelphia, Dallas, Cambridge and Gothenburg. The board still shows the national price there, but the archive D leaves the line out.

**Wave 3 (the owner's chain-fallback and cucumber rules)**
- Archive Europe/Israel: 185 prices; 13 archive cities complete.
- Archive US: 109 prices, from in-city Whole Foods, or Target in Mountain View.
- US merged groceries: 173 prices. The kosher supermarkets in Queens, Staten Island, Rockland, Orange County and Lakewood run high (Cheerios at $13.21 per 500 g). New York and New Jersey exempt groceries from sales tax, so D barely moves.
- Bar beer in Europe: 31 of 35 cities.
- US restaurants: 45 cells; dinner and pizza are now complete for every US city row.
  - Dropped: Cincinnati beer (Hoppin' Vines, 8150 Montgomery Rd, is in Kenwood, Sycamore Township) and Columbus dinner (Figlio is in Grandview Heights). Both rows are the city itself; crime comes from the city police.
  - Kept: venue-verified Untappd menus (8 cities) and Hartford's BeerMenus list, which the venue's own site links to. These are the venue's own price lists on a menu host, not delivery markups.
  - South Palm Beach is a Sheskin survey region (Boca Raton and Delray Beach), so Delray Beach venues are inside the row.
  - Bar beer is still missing in 13 US rows, and the Palo Alto Big Mac is still missing.

**Wave 4 (2026-12-17): suburb baskets, clothes everywhere, city leftovers**
- the owner: national prices count for suburbs. That covers clothes at the brand's national list price, and a national-price chain only with a branch inside the suburb. Restaurants and store-specific prices need a venue or shop inside the suburb (protocol).
- **Clothes:** every country, cities and suburbs.
  - Zara: read live for 33 countries from the category JSON.
  - adidas Samba: from Internet Archive captures, because the live sites block reads.
  - H&M: from `api.hm.com`.
  - UNIQLO: `no_store` everywhere except McLean (Tysons) and Cherry Hill among the suburbs. Nice and Stuttgart have stores, so their earlier `no_store` cells were wrong and are now priced.
- **Suburb groceries** come from in-suburb branches:
  - Tesco UK (Esher, Gerrards Cross, Histon, Great Shelford); Sainsbury's (Virginia Water).
  - Tesco IE (Malahide, Douglas); Shufersal Express (Savyon).
  - Jumbo (4 Dutch suburbs); Delhaize (Lasne, Rhode-Saint-Genèse); ALDI (Sandweiler, Le Vésinet).
  - Coop (Zollikon, Küsnacht, Zumikon, Lutry); BILLA (Perchtoldsdorf); REWE (Kleinmachnow, Grünwald).
  - REMA 1000 (Vedbæk); Whole Foods (Highlands Ranch, Upper St. Clair, Lake Oswego, Cherry Hill).
- **Suburb gaps:**
  - The rest are named gaps: no supermarket inside (Cologny, Saint-Sulpice, Killiney, Rancho Santa Fe, Fox Chapel…), or the chain site blocks reads.
  - Most suburb restaurant lines are gaps "not reached": the OpenStreetMap Overpass service was down, so the venues inside each boundary could not be listed.
- **Bookkeeping cells:**
  - Suburb crime `patch.*`: gaps, since a suburb's patch is the suburb itself and its figures are in `city.*`.
  - Suburb `used_otr_local`: "no official used index", as for the cities.
- **City leftovers:**
  - Five Italian cities: 10 lines each from Esselunga's guest list, one national list.
  - US: bar beer in 10 more cities; USDA ERS orange juice and peas.
  - French cucumbers from Auchan.fr, piece price ÷ 0.35.
  - Chișinău, Monaco and Gibraltar groceries stay gaps: no grocer prices could be read.
- **US suburbs part 1:** Wellesley 36 of 38 lines. Atherton, Los Altos Hills and Monte Sereno have no shop or venue inside them. Northern NJ beer from Jersey City was dropped: Hudson County is outside the row, as Hoboken was.
- **Closed 2026-12-17:** no `not_collected` cell is left in any domain. The basket has 8,901 sourced cells and 3,551 named gaps; D is complete for 126 of 283 rows (42 of the archive 50).

**Nearest city for suburbs (the owner, 2026-12-17)**
- the owner: pricing every suburb on its own is not practical. Keep anything read for the suburb itself; where the suburb has no figure, use the nearest city's (its `parent_id`). This applies to all topics, not just the basket.
- **Basket:** 3,147 suburb lines copied from the parent city (`price_kind: parent_city`, `copied_from`). D is now complete for 219 of 283 rows, including the suburbs, each at its own tax rules (US state and local sales tax, national VAT).
- **Other topics:** 535 cells: antisemitism, summer humidity, flight times, rent per m², nature notes, renter levy E. Each carries `estimate: true`, `estimate_kind: parent_city`, and the suburb's own search in the note.
- **Crime first looks for the suburb's own figure (the owner: validate crime, use the most valid source):**
  - US: FBI CDE agency data, from the suburb's own police where it has one. Otherwise the containing unit, marked `estimate_kind: containing_unit`. That unit is Millburn Township for Short Hills, the county police or sheriff for Great Neck, Roslyn, McLean, Great Falls, Highlands Ranch, Rancho Santa Fe, Fairbanks Ranch and Portola Valley, and the geocoded Montgomery County records for Potomac. Local reports were cross-checked; Rancho Santa Fe's own patrol logs show more burglaries than the sheriff-area rate.
  - UK: police.uk for 2025 inside each ward or parish, divided by the Census 2021 population. Assault is police.uk "violence and sexual offences", which is wider.
  - Israel: Neve Monosson road deaths from Yehud-Monosson as a whole.
  - Western Europe: no new figures. The SSMSI, CBS and BFS rows were already worked, and their remaining gaps are confirmed.
  - Where nothing exists, the nearest city's figure, labelled.

**The atlas site (`site/index.html`, 2026-12-17; replaced the same evening by the Places site, below)**
- the owner asked for a real website to view and explore everything. The views were Atlas (map, routes into Tel Aviv, aircraft), Measures, Relations, Places, place profiles and Compare.

**Other domains filled**
- **Rent:** 53 suburbs plus Wrocław.
  - US suburbs at their own HUD Small Area ZIP figure. 14 were first given the metro-wide figure; that is replaced with the ZIP figure, from ZIPs confirmed by the Census geocoder or the town's own site.
  - Also France commune, Germany Gemeinde, Ireland RTB, the Swiss communes, Czech municipalities, Sweden, Finland, Spain and Luxembourg.
- **E:** 14 rows. Cascais €154.45 (fixed waste and sanitation parts plus the CAV levy); 12 US rows at 0 with the owner-liability provisions.
- **Cars:**
  - All 106 suburbs; US suburbs carry their own vehicle tax.
  - All 6 missing city prices.
  - 25 of the 29 city tax gaps. Left: Athens, Thessaloniki, Chișinău, Gibraltar.
- **Healthcare:** 131 cells.
  - US: the employee share of named public-sector or university plans.
  - France: a €510.84 mandatory top-up from a named public employer plan.
  - Ontario Health Premium CAD 900; Strasbourg and Metz local regime (already inside A).
- **Antisemitism:** 238 rows. 18 US suburbs from their own police agency; ADL local counts.
- **Climate:** all 106 suburbs and the 8 US county rows, from the nearest official station's 1991–2020 normals (NOAA, WMO, Met Office, IPMA). Alella uses ERA5.
- **Flights:** 96 suburbs and 34 cities.
- **Crime:**
  - Neighbourhood figures for 27 US/Canadian cities, Tokyo Minato, Osaka Chuo, Kobe Chuo and Bratislava Staré Mesto.
  - Suburb road deaths for 31 suburbs, as 4–5-year averages.
  - Edmonton and Ottawa neighbourhood assault not stored (all levels).
- **VAT:** Atlanta (Georgia DOR chart: 8.9%, groceries 4.9%).

## The Places site and the deep round, 2026-12-17 (evening)

The owner: build a proper website at the level of the DroneWindowBarrier planner, with plenty of graphs; redo the research deeply, no shortcuts.

**The site** (`api/` FastAPI read API, `web/` React + TypeScript + Vite + d3; `python dev.py`; see README). Pages: Board (values, against Tel Aviv, strips), Place (profile against Tel Aviv, strips by theme, $180k table and waterfall, boarding card, climate bands, basket dot chart, suburbs, every field), Map, Measures (swarm by zone, histogram, measured vs estimate, ranking, gaps by reason), Relations, Compare, Money (stacked bars; places with a part missing are left out of the ranking by default), Basket (heatmap against Tel Aviv, year totals, one line, one place), Your lens (private weights), Sources & coverage, Methods. Every value opens its evidence. Checked in headless Chrome at 1440, 1100 and 820 px: every page, the evidence sheet, the palette, board modes, sorting; no console errors. `site/`, `compare.html`, `scripts/build_site.py`, `scripts/build_compare.py`, `data/board-data.js` and the checker's bundle test are deleted.

**Rules recorded today** (`docs/v1-till-price-protocol.md`, `docs/methods/flights.md`): a wider official unit may stand for a city (`estimate_kind: containing_unit`, unit and population named); connections built from published schedules (`constructed_itinerary`, stops 1); a brand's EUR-only national shop counts for a non-EUR row (kept in EUR; `compute_d.py` and `compute_d_merged.py` now convert such a line to the row currency via USD at the policy rates); no disguised browser or changed user-agent to get past a bot wall (values read that way are not stored); age gates may be confirmed.

**Applied** (each through `fill_cells.py`, one place at a time, checker after each):
- **Healthcare:** 34 statutory zeros with the statute in each cell: England (NHS Act 2006 s.1(4)), Scotland, Wales, Montréal, Winnipeg, Halifax, Ireland, Sweden, Denmark, Norway, Portugal, Italy. Renter-levy E gap texts rewritten for 10 rows (Hamilton, Kitchener, Barcelona, Madrid, Valencia, Gibraltar, Monaco, Bratislava, Orange NY, South Palm Beach): they stay gaps.
- **Rent:** 24 cities. Official: Glasgow and Edinburgh (Scottish Government, council area, one-bed ÷ 45), Milan (Agenzia delle Entrate OMI 2025), Budapest (KSH mean rent ÷ mean area, `mean_rent_over_mean_area`). Containing units: Bournemouth (ONS one-bed for Bournemouth, Christchurch and Poole, 400,196 residents) and Ottawa (CMHC Ottawa CMA Ontario part, one-bed CAD 1,625 ÷ 45; 1,135,014 residents, StatCan 98-10-0005-01; the Gatineau part is not averaged in). Asking-rent averages over all flat sizes from portals or trade bodies (`portal_average`, shown with an est tag): Amsterdam, Utrecht, The Hague, Rotterdam, Eindhoven (NVM), Copenhagen (EjendomDanmark), Athens, Tallinn, Bucharest, Riga, Sofia, Belgrade, Bratislava, Brussels, Antwerp, Chișinău, Monaco, Gibraltar. Archive rows synced into `data/snapshots/rent.json` (`scripts/_sync_archive_rent_2026_12_17.py`).
- **Antisemitism:** Brussels and Antwerp police count 147 (Belgium, national, ODIHR 2025).
- **Crime:** French cities' homicide from their département (containing unit); Hanover (BKA city table); Montréal, Ottawa, Oshawa (StatCan police services, containing units); NJ regions (state police county totals); Lakewood from Lakewood Township PD (the place's own figure, kept exact); Athens and Thessaloniki (Eurostat regions); Basel, Geneva, Lausanne homicide (cantons); Orlando homicide (OPD); Milan (ISTAT, exact comune); Stockholm and Gothenburg (Brå kommun); Oslo assault and burglary; Dublin and Cork (Garda regions, containing units); Nice (département); Tallinn (Harju County); Bucharest roads (DGPMB). Road deaths from Eurostat greater-city codes as containing units (Amsterdam, Rotterdam, The Hague, Utrecht, Zurich, Basel, Bern, Athens 2013, Bratislava): this reverses the 2026-12-09 withdrawal under the owner's containing-unit rule. Thessaloniki's only figure is from 2001 and was not stored. Archive crime synced (29 cells).
- **Flights:** 39 rows with a published shortest itinerary (Kayak route pages, flymyairport schedules, Lufthansa's timetable) or a connection built from schedules (Victoria, Liverpool, Cardiff); Chișinău fare $155. Metz and Nancy stay gaps (no leg to any hub that flies to Tel Aviv).
- **Basket:** Chișinău 16 lines (BNS official averages); Target store-level prices for the Bronx, Cleveland and Springfield MA (10 lines each) and single lines in NYC boroughs and NY/NJ counties; Italian Big Macs (Glovo, delivery-app exception); bar beers (Ramat Gan, Worcester, Stamford, Northern NJ); Nike HU/CZ and UNIQLO PL in EUR; Bucharest tomatoes; Zagreb and Thessaloniki pizza; Grenoble cappuccino; Aix, Venice, Livorno beer; Riga dinner. Not stored: three values read with a disguised user-agent (only their gap texts were kept, reworded to say what the browser was), Mountain View cottage cheese (not the archive row's locked chain), the Halifax six-pack (a search-engine copy with no date and unknown tax treatment). Kept with a flag: Bronx and Cleveland salmon are frozen own-brand fillets.
- **Suburbs:** 103 more cells from the parent city (healthcare 25, rent 14, crime 56, antisemitism 4, basket 4).
- **D:** complete for 245 of 283 rows (45 of the archive 50) after these batches.

**Last follow-up (`deep_last`, the same evening):**
- **Crime:** Wrocław robbery, assault and burglary 2024 (Eurostat `crim_gen_reg`, Miasto Wrocław, the table Kraków and Warsaw use); Porto homicide 2024 (4, INE/DGPJ); Lisbon and Porto road deaths 2024 (ANSR's fatal-accident list by municipality, 11 and 5). The Portuguese populations (Lisboa 665,141, Porto 273,979, 31 Dec 2024, INE's revision of 22 June 2026) were read from search-index copies of INE's own API responses because www.ine.pt refused this machine all day; they equal PORDATA's and sum to Eurostat's regional totals. Containing units: Luxembourg robbery, assault and burglary from the police Capitale region (Luxembourg and Hesperange, 151,533, a 2025 ministerial answer), Luxembourg road deaths from the canton (STATEC 2025), Lisbon and Porto robbery, assault and burglary from Eurostat NUTS 3 (Grande Lisboa, Área Metropolitana do Porto). Archive crime synced.
- **Basket:** Palo Alto Big Mac $10.38 (DoorDash, the McDonald's at Stanford Shopping Center, Internet Archive copy of 2026-07-16; delivery-app exception); bar beers in Sacramento and Cincinnati and a Columbus dinner for two, from venues inside city limits; Montpellier, Lille and Metz cucumbers from FranceAgriMer's national supermarket survey (€1.53 a piece ÷ 0.35 kg; no in-city shop could be read); Tokyo frozen peas (Rakuten Mart, 250 g scaled); Halifax six-pack CAD 14.98 from NSLC's own price list of 24 March 2025 (dated but stale; the live site stayed behind Cloudflare).
- **Still open, with every route in the gap:** Osaka, Kobe and Kyoto peas; Victoria cottage cheese, water and chocolate; Albany, Hartford and New Haven (10 lines each; in-city chains block or sell only through Instacart); Copenhagen bananas; Luxembourg yogurt, cottage cheese, tomatoes and onions; Nike, adidas and H&M in the Baltics, Sofia, Zagreb, Belgrade and Luxembourg (Nike sends these countries to its US shop; H&M rejects the locales).
- One early curl to statystyka.policja.pl carried a browser user-agent string; it got a redirect and nothing from it was used.
- **D:** complete for 256 of 283 rows (46 of the archive 50).

## Findings for the owner

1. **Health payroll inside A.** The archive defines A as income tax plus all employee social contributions, so statutory health payroll sits inside A for Germany, Czechia, Poland, Austria, Belgium, Luxembourg, the US (Medicare) and Israel. The healthcare column repeats the health part and is never added to A. New German rows follow the archive. Removing health payroll from A everywhere would change archive numbers; not done.
2. ~~German archive A about €108 low~~ — corrected 2026-12-09 (second pass).
3. ~~German healthcare definition~~ — kept as RelocationResearch defined it; suburbs filled (second pass).
4. ~~Ottawa–Gatineau Ontario part only~~ — homicide now the whole CMA; the rest are gaps (second pass).
5. ~~place-facts not collected for the 127 new cities~~ — filled 2026-12-10 for all 177 cities and 106 suburbs (see above).
6. **Shop pages that never rendered.** Zara France product pages returned 403; UNIQLO France was read without JavaScript, so no price showed. A rendered read (as done for UNIQLO UK) could fill them; left for a later pass.
7. **Auto-enrolment and B (needs your call).** The archive counts statutory auto-enrolment defaults in B (UK 5%, Ireland MyFutureFund 1.5%, Poland PPK 2%) but sets the Netherlands to 0 because its pensions are set by collective agreement (CAO), "not a national statute". Italy's July 2026 auto-enrolment default includes the employee contribution "nella misura minima fissata dagli accordi applicabili" (set per CCNL, zero where no agreement applies). Italy is at B = 0 on the Dutch rule, with the note saying so. If CAO/CCNL defaults should count, both countries become gaps (the amount depends on the contract).
8. **Occupier waste fees in E.** Where the law makes the occupant the taxpayer, E now carries the fee: Italy (TARI, c. 642), Spain (tasas, TRLRHL art. 23), Polish house suburbs (waste act art. 2.2a). Madrid, Barcelona and Milan archive values were corrected or withdrawn for this. Re-read 2026-12-09 (Q5): Lisbon and Porto withdrawn to gaps, Vienna 0 confirmed (see the FX section). Still not re-read: Brussels (communal household waste tax on the 'ménage'). Owner-liable levies passed through charges (France TEOM, German and Polish block waste fees) stay out of E, as before.
9. ~~Poland: employer PPK 1.5% is taxable pay~~ — added to all six Polish rows, archive first (the owner, Q3).
10. ~~Polish city healthcare~~ — Warsaw, Kraków and Wrocław filled from the health act (the owner, Q4).
11. **Italian municipal add-on** uses each comune's latest (2025) record, carried into 2026 by L. 296/2006 c. 169; 2026 resolutions published by 20 December 2026 would replace it. Worth one re-check after that date.
12. ~~Still open after this pass~~ — all closed by 2026-12-10:
  - Belgian VAT: filled.
  - Canadian E: filled, except Hamilton and Kitchener (named gaps).
  - Strasbourg and Metz A: filled.
  - Crime for the new countries: filled or named gaps.
  - US A: all rows filled.
  - Montréal and Oshawa crime stay named gaps.
14. ~~FX added for JPY/HUF/RON/RSD/MDL at 2026-08-14~~ — superseded the same day by the full refresh to 2026-12-07 (see the FX section); the 2026-08-14 copies stay in `data/sources/fx-2026-08-14/`.
15. **RelocationResearch folder deleted** (the owner, 2026-12-09), after the cell-by-cell check recorded in `docs/merge-2026-12-08.md`.
13. **Regional water-sanitation charges are not in E** (Flemish saneringsbijdrage and Brussels assainissement on the water bill), matching the Dutch water-board levy, which the archive does not score. Municipal sewer taxes owed by the household (Lasne) are in E, matching the Dutch municipal sewer levy.
16. **Danish ATP and AM-bidrag (needs your call).** ATP withholds 8% AM-bidrag (DKK 95.04) out of the employee's DKK 1,188 ATP share. B stays 1,188 as in the archive, with the 95.04 named inside B. The alternative is B = DKK 1,092.96 and A + 95.04; A + B is the same either way.
17. **Israel assumptions.** The pension credit treats the person as *amit mutav* (deposits incl. the employer's severance part reach 16% of the average wage). If severance does not count, the credit falls to ₪2,851.80 and A rises ₪617.99. Credit points stay at the archive's 2.25 (a woman gets 2.75); no locality, degree or discharged-soldier points.
18. **Portugal IRS Jovem (needs your call).** Art. 12-B gives people up to 35 a partial exemption (100% in the first year of earned income, falling to 25% by year 10, capped at €29,542.15 of income), claimed in the return. Left out as in the archive; with it, Portuguese A would fall a lot, by an amount that depends on how many years the person has already earned income. Also an interpretation: the municipal refund base includes the solidarity surcharge (the order of the AT assessment); excluding it changes Lisbon's A by about €84.
19. **Renter credits not modelled (needs your call).** Ireland's Rent Tax Credit (up to €1,000 for a single renter, no income test, claimed through myAccount) and Portugal's general-expenses (up to €250) and rent deductions would lower income tax for this renter. Neither archive row counts them. Wisconsin's renter's school property tax credit ($300, no income limit) is left out of Milwaukee the same way.
20. ~~Lisbon E as provisional~~ — the council's 2026 tariff sheets print the same fixed parts; Lisbon E = €63.66 ($69.17), Porto €55.95 ($60.79), filled 2026-12-10.
21. **Broadcasting levies (needs your call).** Some countries charge every household a broadcasting levy owed by the occupant whatever devices it has: Germany's Rundfunkbeitrag, Austria's ORF-Beitrag, Switzerland's Serafe fee. Others bill it with electricity (Italy's canone RAI, Portugal's contribuição audiovisual) or tie it to a receiver or live TV (Japan's NHK fee, the UK TV licence). The archive scores Germany at E = 0 without the Rundfunkbeitrag, so none are in E; the new-country engines report them separately. Amounts not yet read.
22. **Paris flight fare is probably in euros.** The `fr-paris` fare 429 (monde-du-voyage.com, read 2026-10-28) is stored as USD, but the site prints its fares in euros (checked 2026-12-09: every fare shows €). As €429 it would be $466.11. Not changed: the page has moved on and the cell is sourced.
23. **Helsinki healthcare base.** The healthcare cell takes the 1.10% medical-care fee on salary (ministry table, as its note says); A takes it on municipal taxable income (Vero), which is the legal base. At the new gross that is €1,822.37 vs €1,648.83. Candidate correction of the healthcare cell.
24. **Canada prices_include_tax = false** rests on the law allowing tax-exclusive prices (ETA s. 223, Competition Act s. 74.01(1.1)), not on a rule requiring them. A shop that prints tax-included prices would be read as such on its own price page.
25. **Canadian assault definition differs between old and new rows (needs your call).** The crime method asks for serious/aggravated assault where the publisher splits it, so the new Canadian city rows use StatCan levels 2 + 3. The three metro rows filled on 2026-12-08 (Halifax, Kitchener–Waterloo–Cambridge, St. Catharines–Niagara) use levels 1–3 (common assault included), about three to four times higher. Recommendation: re-read those three at levels 2 + 3 so Canada is on one definition.
26. **Halifax crime is the CMA, wider than the municipality.** The stored 2024 values use the Halifax CMA (530,610 people, includes East Hants), while StatCan's 2025 police-service row covers the Halifax Regional Municipality itself (517,115 = HRM plus 293 people on reserves inside it). Not replaced (sourced cells). Recommendation: replace with the HRM row, which also fixes finding 25 for Halifax.
27. **Reserve enclaves in two police rows.** Vancouver's row includes the Musqueam 2 reserve (1,879 people, 0.25%) and Halifax's HRM row 293 reserve residents, both inside the city's boundary and policed by the same service. Stored for Vancouver with the note; no cleaner row exists. If the "never wider than the city" rule should be literal here, Vancouver becomes a gap.
28. **Canadian E rests on a building class (needs your call).** Several cities charge a per-unit or per-meter utility fee to whoever holds the account, which a tenant can be only when the flat has its own meter or the building is on City collection (Calgary $54.28 per 30 days, London $20.69 a month, Kingston $58.07 a month, Edmonton $27.08 a month, Victoria $287.79 a year). E is set for a flat in a building with one water meter and building waste collection, the usual rental, so those are 0 (or a gap in Victoria). If you would rather model a small building with its own meter, those cities get a value instead.
29. **Vancouver's $24 street-cleaning levy is a joint owner-and-occupier debt** collected on the owner's tax bill. It is in E because the by-law makes the occupier liable. If joint liability collected through the owner should stay out (as a pass-through), Vancouver E becomes 0.
30. **Monaco B includes the equilibrium contribution.** Of B €13,360.08, €1,683.81 is the CEG, which earns no pension points; France's archive row also keeps CEG and CET in B. If it should be tax-like, Monaco A becomes €10,717.65 and B €11,676.27 (and France would move the same way).
31. **Gibraltar B assumes 12 months with the employer** and an employer already in the phase-in (all sizes by July 2027). In the first year of a job B is 0 and A rises by £375 (no pension deduction).
32. **Gibraltar's consumption tax is import-stage.** The 15% transaction tax is on the importer's customs value, so the tax share of a shop price is unknown; standard and clothing cells are gaps, which keeps D empty for Gibraltar unless you accept 15% as an upper bound.
33. **Japan's food rate** stays 8% for 2026; a Cabinet bill would cut it to 1% from April 2027 (not checked whether it passed). Japan's NHK fee (¥1,100 a month terrestrial) is reported separately, not in E (see finding 21).
34. **Carved-out funded pillars count as B.** Romania's Pillar II is part of the employee's 25% CAS but goes to a personal account, so it is B and A excludes it (A + B unchanged). Applied the same way where the employee's own payment goes to a personal account: Croatia pillar II 5%, Bulgaria's universal fund 2.2% (employee share), Greece TEKA 3%. Not B where the money is carved from the employer's or the combined contribution (Latvia 6%, Slovakia 4%) or joining is by contract (Lithuania from 2026). If you prefer funded pillars in A, those B values move into A.
35. **Serbia A is an estimate until about February 2027**, when the 2026 average annual wage is published; with the 2025 figure the annual tax would be RSD 104,663 (about $963) higher. Re-check then.
36. **Budapest E = 0 assumes a private landlord.** If the flat is let by a company or the municipality, some districts levy the communal tax on the tenant (Htv. § 24); the district list was unreachable. Chișinău also assumes a resident landlord (otherwise the tenant can owe property tax).
37. **Youth rules applied where automatic.** Greece's 9% band for ages 26-30 and Croatia's 50% income-tax reduction for ages 26-30 apply without a claim, so they are in A (without Croatia's, A would be €58,348.65). Portugal's IRS Jovem needs a claim and is left out (finding 18).
38. **Greece assumptions.** B assumes the first Greek insurance is in 2026 (with insurance before 2022: B = 0, A = €70,230.78). The 13.37% employee rate is the 2025 rate; no 2026 EFKA circular was found. The new Local Government Code (June 2026) replaces ΤΑΠ and the electrified-spaces tax with an owner-paid fee; E assumes the old tax still runs for all of 2026.
39. **US E is open on every new row.** No city fee ordinance was read; candidates per row are listed in each gap. The archive's Austin E = 0 may also be wrong (Austin's Clean Community and Transportation User fees are per unit on the utility bill, which a tenant can hold). A second pass on US municipal fees would settle both. (West done 2026-12-10, see the US E paragraph; Los Angeles E assumes the unit has its own electric meter, as most Los Angeles rentals do; master-metered, it would be 0.)
40. **US assumptions.** California's 2026 standard deduction and exemption credit come from EDD's 2027 withholding tables (FTB's 2026 booklet was 404). Maryland's 2026 standard deduction ($3,400) is computed from the statute's inflation rule. Lake Oswego is the Clackamas part (the Multnomah part adds Preschool for All, $781.50). Highlands Ranch is taken inside the RTD district. WA PFML, CO FAMLI and MN Paid Leave are at the legal maximum employee share. Conditional restaurant surtaxes (Miami-Dade 1%, downtown Minneapolis 3%, Chicago's downtown 1%) are not in the restaurant rate.
41. **Does the class flat have its own electric meter? (needs your call).** Some US per-unit fees follow the electric account: Los Angeles's bulky-item fee (tenant pays half for a separately metered unit, $18.51, stored), Austin's Clean Community and Transportation User fees ($266.64 a year, archive E = 0 not changed) and San Antonio's environmental fee ($38.88, gap). Most US rentals have their own electric meter. One rule should apply to all three.
42. **Crime definitions differ across rows.** Assault is serious-only in Switzerland, Finland, the US (aggravated) and Canada (levels 2+3), broader elsewhere; burglary is residential in some rows and all premises in Sofia, Kyoto and Switzerland; Dutch suburb robbery is narrower than the Dutch city rows. Each cell's citation says which. Chicago's stored assault (300.74, from the merge) differs from the FBI CDE 2024 agency figure (128.32); the stored cell was not changed.
43. **Hof HaSharon arnona for 2026 is derived, and E includes the local-committee tax.** No 2026 order was found, so the rate is the 2025 order × the 2026 statutory automatic update (1.01626); the same step reproduces the printed 2027 rates exactly. The local-committee tax (מס ועד מקומי) is owed by the occupant like arnona, so it is in E; without it Rishpon is ₪2,208.60 and Ga'ash and Shefayim ₪2,061.00. These are house communities; the 45 m² class rate is applied as elsewhere.
44. **Four archive VAT rules were wrong** (Oslo restaurant, Tallinn food and restaurant, Luxembourg restaurant, Vienna's 4.9% staples), all taken from summary pages. They are corrected from the law texts. The other 31 rules are being audited against primary sources. One open point for Vienna: its restaurant rule puts every restaurant line at 10%, but Austrian law taxes drinks served in gastronomy at 20% unless they are on the reduced list (milk drinks with at least 75% milk). A café cappuccino's rate needs a read before Vienna's last missing price (the cappuccino) completes its D.
45. **The archive VAT rules had a systematic default error**: soft drinks and confectionery were put at the standard rate, and every item took its category's rate. After the audit, 26 of 31 rules changed, all from primary law (list above).
  - Item-level rates now live in `sku_rates`.
  - Two calls are left open:
    - The French basket chocolate is milk chocolate (20%). Plain chocolate would be 5.5%.
    - Philadelphia's packaged six-pack could carry the 10% city liquor tax instead of 8% sales tax if the store holds a restaurant licence.
  - The audit did not read a primary source for `prices_tax_inclusive` anywhere.
46. **Rent per m² for merged rows needs your call.** The rent method divides an official one-bedroom rent by an assumed 45 m² when no floor area is printed. The archive rows do this; Austin, for example, uses HUD FMR ÷ 45.
  - The merged rows declined to, and stored named gaps. UK rows hold an ONS one-bed rent, for example Leeds £783.
  - Applying the method's 45 m² rule to official one-bed figures would fill about 12 UK rows now, and possibly the Canadian and US rows that have one-bed series (CMHC, HUD FMR).
  - All-dwelling averages (ONS all-property, Census median gross rent) would stay gaps.
  - The 8 US county climate rows are the same kind of case. They hold named gaps from a Wikipedia read, and the method's ERA5 fallback (Open-Meteo, 1991–2020) could fill them.
47. **Tech hours mix contractual and measured hours.** The archive rows mostly carry collective-agreement hours: Munich and Stuttgart 35 (IG Metall), Zürich, Geneva and Lausanne 40 (Swissmem), Paris 35 (Syntec), Amsterdam 40 (ICK). The merged rows in the same countries carry statistical series: Frankfurt and others 39.3 (Destatis J62), Basel and Bern 41.3 (the Swiss statistics office). Within Germany and Switzerland the difference is the measure, not the place. One series per country would fix it.
48. **US car tax holds only the destination fee.** `tax_on_new_usd` = on-the-road price minus pre-tax price on the national sticker. US stickers exclude state and local sales tax, so all 64 US rows, archive included, store $1,095. Europe's rows hold full VAT (London $10,985). Adding each state's vehicle sales tax (e.g. Illinois 6.25% plus local) would make the column comparable; it changes the cars method.
50. **Weak archive tech-hours cells.** The archive cells have no URL.
  - Madrid and Barcelona store 40 h "ordinary week" from the engineering-offices agreement. The 2026-12-10 suburb reader found that its art. 22 sets 1,792 h a year and no weekly figure; 40 h is the Workers' Statute maximum.
  - Milan's 40 h was confirmed only in the 2021 agreement text, and Munich's 35 h only on IG Metall's general page.
  - Stockholm's 40 h is a ceiling ("≤40").
  - Not changed (archive cells); one re-read per country would settle them.
51. **Wassenaar's parent is Amsterdam in `data/places.json`,** but its buses run to The Hague and Leiden. The Hague is now a city row (nl-hague), so The Hague may be the better parent.
49. **Israel's national road-death rate has a newer year.** WHO GHO RS_198 now prints 2023: 4.0 (stored: 2021, 4.2, on the Israeli cities and, for consistency, the six suburbs).
52. **Asking-rent averages now stand in for 18 cities' rent.** They are all-size asking rents from portals or trade bodies, not a one-bed rent ÷ 45 m², and carry an est tag (`portal_average`). Riga, Antwerp, Chișinău and Gibraltar rest on weak sources (aggregators disagree by up to 20%). An official one-bed series, where one appears, should replace them.
53. **Greater-city road deaths are back as containing units** for Amsterdam, Rotterdam, The Hague, Utrecht, Zurich, Basel, Bern, Athens (2013) and Bratislava, under the 2026-12-17 rule. Thessaloniki's only figure (2001) was not stored as too old; if any age is acceptable, it is 6.2 per 100,000.
54. **Newer figures exist for stored values** (not applied; values are only replaced with your decision): Swiss cantonal crime 2025, Latvia's 2025 crime workbook, Hyogo 2025, SIG/GRA's 2025 Swiss antisemitic incidents (177, stored 221 for 2024), KSH Budapest rent 273 thousand HUF (2026 H1, stored 254,000 from 2024).
55. **Kept with a flag:** Bronx and Cleveland salmon are frozen own-brand fillets (no fresh fillet listed at those stores); Lakewood crime is Lakewood Township PD's own figure rather than Ocean County's.
56. **Two archive homicide values have exact-city replacements** (not applied): Lisbon stores 2.18 (Eurostat 2017, greater city); INE gives 8 completed homicides in 2024 ÷ 665,141 = 1.20 for the municipality. Luxembourg stores 0.9 (2015, greater city); the police Capitale region recorded 1 homicide in 2024.
57. **Halifax's six-pack is NSLC's March 2025 list price,** about 7% below what the live site appears to show; replace it when mynslc.com can be read.

## Actual prices at actual places, 2026-12-18 (the owner)

The owner found eating out cheaper in Tel Aviv than in London or New York, against their experience. There were three causes:
- **Pizza Hut:** the Israeli and Portuguese pizza and dinner lines were priced at Pizza Hut (10bis).
- **Delivery apps:** cappuccino and Big Mac lines came from delivery-app menus (Uber Eats, Wolt, Just Eat), which carry markups.
- **Premium venues:** several US lines were priced at premium venues.

The groceries had a matching problem: 18 US rows were priced at Whole Foods. The new rules are in `v1-till-price-protocol.md` ("Actual prices at actual places" and "Mainstream shop").

**Eating out.** About 25 research batches re-read each restaurant line as the median of three ordinary venues' own menus.
- **The agents:** Sonnet ran the first rounds; Grok 4.7 ran the last, with every Grok price checked against the quoted page.
- **Big Mac:** where only a delivery price existed, the line takes The Economist's July 2026 in-store index price (168 cities). Luxembourg and Monaco take the euro-area price.
- **Delivery cells:** none is left in any row.

Of the restaurant lines that are not suburb copies or index prices, 513 rest on three venues, 137 on two and 14 on one. Each single venue replaced a delivery price. Another 58 rest on one older reading: a single venue menu or an official average.

**Before and after (a year at the till, USD):**

| | Eating out before | Eating out after | Groceries after | Whole basket after |
|---|---|---|---|---|
| Tel Aviv | 946 | 1,067 | 2,607 | 4,085 |
| London | 1,205 | 971 | 1,590 | 2,908 |
| Manhattan | 1,428 | 1,235 | 2,160 | 3,730 |

**Groceries.** 684 Whole Foods cells moved to a mainstream shop or an official average:
- 507 in 18 rows: Target store prices.
- 177 in 26 rows: Target, or BLS/USDA averages where no store could be read.

Corrected lines fall to about 0.75–0.8× their old value. 65 cells stay at Whole Foods because no mainstream or official price exists, each marked "kept":
- Palo Alto: 9 lines (no Target inside the city).
- Detroit, Portland ME and Providence: 10 lines each.
- Boneless chicken thighs in 6 western rows.

Wellesley and Lake Oswego take their cities' cells.

### Findings for the owner (2026-12-18)
58. **QR menus and tap lists count as the venue's own menu.**
   - Israeli venues on MenuAsk (QR menus) are used. The pages show no sign of being copied from Wolt or 10bis. Without them, Tel Aviv pizza would rest on Rustico alone.
   - US beer lists on Untappd for Business are used the same way.
59. **Japan beer stays on the official survey.** The Statistics Bureau surveys a 500 mL bottle at izakaya, city by city (Tokyo ¥663). The chain-menu alternative rested on glass sizes that no menu prints. Japan pizza and dinner are now the median of three national chains (Saizeriya, Coco's, Capricciosa). The spread is wide.
60. **Left out on purpose:**
   - Denver's The Greenwich (premium).
   - Sofia's BLEND (upscale).
   - Vapiano for pizza (fast-casual).
   - Chișinău's 1 L pitcher halved into a 0.5 L price.
   - Cambridge beer from two venues, one of them unconfirmed (the ONS average stays).
   - La Grotta (DC) and Riley's (Oshawa), whose prices could not be confirmed behind Cloudflare or JavaScript.
61. **Gibraltar's three cappuccino and beer venues share one owner** (Hunter Group). Their prices differ, so they are kept as three.
62. **Thessaloniki's cappuccino is Gregory's own listed price** (Regular €2.70), one venue. Store prices vary.
63. **Big Mac gaps:**
   - Belgrade: mcdonalds.rs refuses automated reads, and the index has no Serbia price.
   - Gibraltar: no price can be read.
   Both stay named gaps.
64. **Still on one older reading** (real venue menus, not delivery):
   - Canada: beer in Barrie, Calgary, Halifax, Hamilton, Kingston, Kitchener, Montreal, Oshawa and Winnipeg; pizza and dinner in Hamilton and Kitchener.
   - UK: beer outside the big cities.
   - US: beer in ten cities.
   - Livorno cappuccino.
65. **Tooling.** The research scratchpad lost `rebase_lib.py` and a download folder during the day. The helper was rebuilt from its compiled copy, and the bytecode matches.
