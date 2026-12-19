"""The measure catalog: every comparable number the site shows, defined once.

A measure names the cell it reads (domain and path), how its value becomes a
comparable number (dollars stay dollars, local money converts at the locked FX,
VAT fractions become percents), and the words the site prints for it.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Literal

Kind = Literal["pct", "usd", "rate", "minutes", "celsius", "hours", "mm", "count", "int"]
Money = Literal["none", "usd", "local"]

THEMES: tuple[str, ...] = (
    "Money", "Housing", "Basket", "Safety", "Getting there", "Everyday life", "Climate", "Community",
    "Tax detail", "Safety detail", "Basket: groceries", "Basket: eating out", "Basket: clothes",
)
GROUP_THEME = {"food": "Basket: groceries", "restaurant": "Basket: eating out", "clothes": "Basket: clothes"}


@dataclass(frozen=True)
class Measure:
    """One comparable number.

    Attributes
    ----------
    id:
        Stable identifier used in URLs.
    theme:
        One of ``THEMES``.
    label, unit, description:
        Words the site prints.
    kind:
        How the number is formatted.
    domain, path:
        The cell it reads: ``data/domains/<domain>.json`` → place → path.
    money:
        ``usd`` when the stored value is dollars, ``local`` when it is in the cell's (or row's) currency and
        must be converted, ``none`` otherwise.
    scale:
        Multiplier applied after reading (100 for VAT fractions).
    derive:
        Name of a derived computation instead of the raw value: ``flat45`` (rent per m² × 45), ``count`` (a yearly
        count from the rate cell at ``path``), ``per100k`` (the count cell at ``path`` ÷ the population of the area it
        covers), ``group:<food|restaurant|clothes|all>`` (a year of that part of the basket at the till),
        ``tax:<part>`` (the VAT or sales tax inside that year), ``rule:<line id|standard>`` (a basket tax rate),
        ``law:<A|B|health>`` (a layer of the income law at the salary, from ``income/``; for ``health``, the cell at
        ``path`` where the country's law module does not compute it: a flat premium) or ``share:<measure id>`` (that measure ÷ the gross salary).
    headline:
        True for the measures on the board by default and on every place page.
    sku:
        Basket line id for basket measures.
    """

    id: str
    theme: str
    label: str
    unit: str
    kind: Kind
    domain: str
    path: tuple[str, ...]
    description: str = ""
    money: Money = "none"
    scale: float = 1.0
    derive: str | None = None
    headline: bool = False
    sku: str | None = None
    extra: dict[str, Any] = field(default_factory=dict)

    def public(self) -> dict[str, Any]:
        """The measure as JSON for the web app.

        Returns
        -------
        dict
            All attributes, with ``path`` as a list.

        Raises
        ------
        This method does not raise.
        """
        d = asdict(self)
        d["path"] = list(self.path)
        return d


def _m(*a: Any, **k: Any) -> Measure:
    """Shorthand constructor.

    Parameters
    ----------
    *a, **k:
        Passed to ``Measure``.

    Returns
    -------
    Measure

    Raises
    ------
    TypeError
        A required attribute is missing.
    """
    return Measure(*a, **k)


BASE_MEASURES: tuple[Measure, ...] = (
    _m("A_pct", "Money", "Income tax A", "% of gross", "pct", "tax", (),
       "Income tax plus employee social contributions on the gross salary, single, age 27, as a share of it. Healthcare is "
       "not in A.", derive="share:A_usd", headline=True),
    _m("B_pct", "Money", "Forced savings B", "% of gross", "pct", "tax", (),
       "The legal minimum paid into your own fund (pension, provident), as a share of the gross salary. 0 where no law "
       "forces it.", derive="share:B_usd", headline=True),
    _m("E_usd", "Money", "Renter levy E", "$ a year", "usd", "tax", ("E_usd",),
       "Housing levies the renter of the 45 m² class flat pays: council tax, municipal and broadcasting charges.", money="usd", headline=True),
    _m("D_usd", "Money", "Basket tax D", "$ a year", "usd", "till", (),
       "VAT or sales tax inside a year of the locked 44-line basket: each line's tax × its yearly quantity, under the place's "
       "basket tax rule. Only when every line is priced.", money="usd", derive="tax:all", headline=True),
    _m("health_pub", "Money", "Health bill", "$ a year, public system", "usd", "healthcare", ("public_annual_usd",),
       "What the public health system bills a resident employee at the gross salary, outside tax A: computed where the law "
       "sets it as a share of pay, else the stored premium.", money="usd", derive="law:health", headline=True),
    _m("health_other", "Money", "Other required health", "$ a year", "usd", "healthcare", ("other_annual_usd",),
       "A second compulsory health payment (top-up, mandatory private cover), when the law requires one.", money="usd"),
    _m("rent_m2", "Housing", "Rent per m²", "$ per m² a month", "usd", "rent", ("rent_per_m2_month_usd",),
       "Monthly rent per square metre. Where only a one-bed rent is published: that rent ÷ 45 m².", money="usd", headline=True),
    _m("flat45", "Housing", "45 m² flat", "$ a month", "usd", "rent", ("rent_per_m2_month_usd",),
       "Rent per m² × 45 m², the class flat used for the renter levy.", money="usd", derive="flat45", headline=True),
    _m("basket_food", "Basket", "Grocery basket", "$ a year at the till", "usd", "till", (),
       "The basket's 33 grocery lines at fixed yearly quantities (e.g. 52 litres of milk, 24 dozen eggs, 12 kg of chicken "
       "breast) at a mainstream supermarket's own-brand price, paid at the till: VAT included, or sales tax added where shelf "
       "prices exclude it. A fixed basket, not a household's whole food bill. Only when every line is priced.",
       money="usd", derive="group:food", headline=True),
    _m("basket_restaurant", "Basket", "Eating-out basket", "$ a year at the till", "usd", "till", (),
       "A fixed eating-out basket a year: 12 Big Macs, 52 cappuccinos, 12 margherita pizzas at a casual sit-down pizzeria, "
       "24 half-litre beers at a bar and 6 dinners for two at a casual restaurant (2 mains + water). Menu prices with tax; "
       "no tips. Big Mac and cappuccino come from a delivery app where the chain publishes no in-store price, which runs "
       "above the counter price. Not a year's whole eating-out bill.", money="usd", derive="group:restaurant", headline=True),
    _m("basket_clothes", "Basket", "Clothes basket", "$ a year at the till", "usd", "till", (),
       "Six fixed items a year (Nike Air Force 1, adidas Samba, Zara jeans and tee, H&M jeans, UNIQLO tee) at each brand's "
       "own list price, tax included: not sale, outlet or off-price stores (Marshalls, TJ Maxx), which sell far below list. "
       "Only when every item is priced (the UNIQLO tee is left out where there is no UNIQLO).", money="usd", derive="group:clothes", headline=True),
    _m("basket_all", "Basket", "Whole basket", "$ a year at the till", "usd", "till", (),
       "All 44 lines at their yearly quantities, tax included.", money="usd", derive="group:all"),
    _m("homicide", "Safety", "Homicide", "per 100k a year", "rate", "crime", ("city", "homicide_per_100k"),
       "Completed homicides per 100,000 residents, latest full year.", headline=True),
    _m("homicide_n", "Safety", "Homicides", "count a year", "count", "crime", ("city", "homicide_per_100k"),
       "Homicides in a year: the source's own count, else the rate × the population it is per (the area the rate covers).",
       derive="count", headline=True),
    _m("assault", "Safety", "Assault", "per 100k a year", "rate", "crime", ("city", "assault_per_100k"),
       "Recorded assaults per 100,000; serious assault where the publisher splits it (read each note).", headline=True),
    _m("assault_n", "Safety", "Assaults", "count a year", "count", "crime", ("city", "assault_per_100k"),
       "Assaults in a year: the source's own count, else the rate × the population it is per (the area the rate covers).",
       derive="count", headline=True),
    _m("robbery", "Safety", "Robbery", "per 100k a year", "rate", "crime", ("city", "robbery_per_100k"),
       "Recorded robberies per 100,000."),
    _m("robbery_n", "Safety", "Robberies", "count a year", "count", "crime", ("city", "robbery_per_100k"),
       "Robberies in a year: the source's own count, else the rate × the population it is per (the area the rate covers).",
       derive="count"),
    _m("burglary", "Safety", "Burglary", "per 100k a year", "rate", "crime", ("city", "burglary_per_100k"),
       "Recorded burglaries per 100,000; residential where split.", headline=True),
    _m("burglary_n", "Safety", "Burglaries", "count a year", "count", "crime", ("city", "burglary_per_100k"),
       "Burglaries in a year: the source's own count, else the rate × the population it is per (the area the rate covers).",
       derive="count"),
    _m("road", "Safety", "Road deaths", "per 100k a year", "rate", "crime", ("roads", "city_deaths_per_100k"),
       "People killed on the roads per 100,000 residents.", headline=True),
    _m("flight", "Getting there", "Flight to Tel Aviv", "one way, block time", "minutes", "flights", ("block_time_minutes",),
       "Shortest published (or built from schedules) itinerary to TLV, scheduled departure to arrival.", headline=True),
    _m("fare", "Getting there", "Fare to Tel Aviv", "$ economy return", "usd", "flights", ("fare_usd",),
       "A published economy return fare to TLV.", money="usd", headline=True),
    _m("stops", "Getting there", "Stops", "on the shortest itinerary", "int", "flights", ("stops",), "Stops on the shortest itinerary."),
    _m("tech_hours", "Everyday life", "Tech work week", "hours a week", "hours", "place-facts", ("tech_hours_week",),
       "Usual weekly hours in tech and IT, national series.", headline=True),
    _m("rav4", "Everyday life", "New RAV4", "on the road, $", "usd", "cars", ("new_otr_local",),
       "A new Toyota RAV4 hybrid, on-the-road price, converted at the locked FX.", money="local", headline=True),
    _m("car_tax", "Everyday life", "Tax inside a new car", "$", "usd", "cars", ("tax_on_new_usd",), "Taxes inside the new-car sticker.", money="usd"),
    _m("coldest", "Climate", "Coldest month", "mean °C, 1991–2020", "celsius", "climate", ("coldest_month_c",),
       "Mean temperature of the coldest month.", headline=True),
    _m("hottest", "Climate", "Hottest month", "mean °C, 1991–2020", "celsius", "climate", ("hottest_month_c",),
       "Mean temperature of the hottest month.", headline=True),
    _m("daylight", "Climate", "Winter daylight", "hours on the shortest day", "hours", "climate", ("winter_solstice_daylight_hours",),
       "Hours of daylight at the December solstice.", headline=True),
    _m("precip", "Climate", "Rain and snow", "mm a year", "mm", "climate", ("precip_mm_year",), "Annual precipitation.", headline=True),
    _m("humidity", "Climate", "Summer humidity", "% relative, hottest month", "int", "climate", ("summer_humidity",),
       "Relative humidity in the hottest month."),
    _m("antisem", "Community", "Anti-Jewish crimes", "police count, latest year", "count", "antisemitism", ("police_incidents",),
       "Police-recorded anti-Jewish crimes. Mostly a national count, the same for every place in the country (marked nat).", headline=True),
    _m("antisem_rate", "Community", "Anti-Jewish crimes per 100k", "per 100k people a year", "rate", "antisemitism", ("police_incidents",),
       "The police count ÷ the population of the area it covers (usually the whole country) × 100,000.", derive="per100k", headline=True),
    _m("antisem_violent", "Community", "Violent anti-Jewish crimes", "police split", "count", "antisemitism", ("police_violent",),
       "The violent subset where the police publish it."),
    _m("antisem_violent_rate", "Community", "Violent anti-Jewish crimes per 100k", "per 100k people a year", "rate", "antisemitism",
       ("police_violent",), "The violent police count ÷ the population of the area it covers × 100,000.", derive="per100k"),
    _m("antisem_org", "Community", "Community-organisation count", "incidents, same year", "count", "antisemitism", ("org_incidents",),
       "Incidents counted by the Jewish community's own monitoring organisation."),
    _m("antisem_org_rate", "Community", "Community-organisation count per 100k", "per 100k people a year", "rate", "antisemitism",
       ("org_incidents",), "The organisation's count ÷ the population of the area it covers × 100,000; only where that area is "
       "known (national when every place in the country has the same count from the same source).", derive="per100k"),
    _m("A_usd", "Tax detail", "Income tax A", "$ a year", "usd", "tax", (),
       "Income tax plus employee social contributions at the gross salary, from the country's law in code "
       "(api/places_api/income, rates in data/law).", money="usd", derive="law:A"),
    _m("B_usd", "Tax detail", "Forced savings B", "$ a year", "usd", "tax", (),
       "The legal minimum the employee pays into their own fund at the gross salary, from the country's law in code.",
       money="usd", derive="law:B"),
    _m("D_pct", "Tax detail", "Basket tax D", "% of gross", "pct", "till", (), "D as a share of the gross salary.", derive="share:D_usd"),
    _m("vat_standard", "Tax detail", "Standard VAT or sales tax", "%", "pct", "till", (),
       "The standard rate of the place's basket tax rule.", derive="rule:standard"),
    _m("vat_grocery", "Tax detail", "Grocery VAT or sales tax", "%", "pct", "till", (),
       "The rate on the basket's white bread, the staple most rules name.", derive="rule:bread_white"),
    _m("vat_restaurant", "Tax detail", "Restaurant VAT or sales tax", "%", "pct", "till", (),
       "The rate on a restaurant dinner.", derive="rule:dinner_for_2"),
    _m("vat_clothes", "Tax detail", "Clothes VAT or sales tax", "%", "pct", "till", (),
       "The rate on the basket's Zara jeans (where clothes are taxed by price, at their price).", derive="rule:zara_jeans"),
    _m("p_homicide", "Safety detail", "Homicide, live-here patch", "per 100k", "rate", "crime", ("patch", "homicide_per_100k"), "The neighbourhood you would live in."),
    _m("p_assault", "Safety detail", "Assault, live-here patch", "per 100k", "rate", "crime", ("patch", "assault_per_100k")),
    _m("p_robbery", "Safety detail", "Robbery, live-here patch", "per 100k", "rate", "crime", ("patch", "robbery_per_100k")),
    _m("p_burglary", "Safety detail", "Burglary, live-here patch", "per 100k", "rate", "crime", ("patch", "burglary_per_100k")),
    _m("road_country", "Safety detail", "Road deaths, country", "per 100k", "rate", "crime", ("roads", "country_deaths_per_100k")),
    _m("terror_deaths", "Safety detail", "Terror and war deaths, country", "latest year", "int", "crime", ("terror_war", "country_deaths")),
    _m("terror_attempts", "Safety detail", "Terror attempts, country", "latest year", "int", "crime", ("terror_war", "country_attempts")),
)


def catalog(basket: list[dict[str, Any]]) -> list[Measure]:
    """All measures: the fixed ones, then one per basket line.

    Parameters
    ----------
    basket:
        The basket lines from ``Store.basket()``.

    Returns
    -------
    list[Measure]
        Fixed measures in theme order, then basket lines in basket order.

    Raises
    ------
    This function does not raise.
    """
    skus = []
    for s in basket:
        short = s["name"].split(",")[0].split(" (")[0].split(" ~")[0].strip()
        skus.append(_m(f"sku_{s['id']}", GROUP_THEME.get(s["group"], "Basket: groceries"), short, "price, $", "usd", "till",
                       ("skus", s["id"]), f"{s['name']}. Bought {s['qty']}× a year in the basket.", money="local", sku=s["id"],
                       extra={"qty": s["qty"], "group": s["group"], "cat": s["cat"]}))
    return list(BASE_MEASURES) + skus
