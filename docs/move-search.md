# Move search — decisions

The 2026-10-28 decision log for why the extra places are on the list. Since 2026-12-08 those places live in this project (`data/places.json`, `docs/places.md`) on the one board, `compare.html`. The $180k method and the Israel baseline are unchanged.

Purpose: find places the owner might actually move to. The v1 list was a research starting point (US, EU, Israel, tech R&D cities). This file is the personal filter on top of that.

Population source: DellaPergola, core Jewish population, 1 Jan 2024; US community counts from Sheskin and Dashefsky 2024; Canada metros from the 2021 census via Brym. The long population board is the canvas `move-candidates-jewish-holidays`. Do not invent a city that is not in those sources.

## Locked

| Decision | What it means |
|----------|----------------|
| Leaving Israel | Israel stays the comparison baseline. It is not a destination in this search. |
| Language | Not a filter. The owner will learn what they need. |
| Jewish life | Enough to celebrate holidays. A large community is not required. |
| “Smaller room” tier | **In.** Countries with about 1,000–10,000 Jews, usually one city, are acceptable. |
| Latin America | **Out.** Argentina, Brazil, Mexico, Uruguay, Chile, Panama, Colombia, Peru, Paraguay, Ecuador, Venezuela, Bolivia, Guatemala, Cuba, Jamaica, Puerto Rico, Curaçao, the Bahamas, Suriname, US Virgin Islands. |
| Australia | **Out.** Melbourne, Sydney, Perth, Brisbane, Adelaide, Gold Coast, Canberra. |
| Where to look (2026-10-28) | **US, Canada, and Europe** (UK, Switzerland, and Norway included). **Japan added by name:** Tokyo, Kobe, Osaka, Kyoto. |
| Off after that answer | New Zealand. South Africa. Turkey, Morocco, Tunisia. Hong Kong, India, Singapore, UAE, Thailand, South Korea, the Philippines, Taiwan. Tbilisi, Baku, Almaty, Tashkent. |
| Thin European seats (2026-10-28) | **In:** Luxembourg, Monaco, Gibraltar. **Out:** Cyprus. The rest of the under-1,000 list stays out (those countries were already cut). |
| Jobs | Do not drop a place because it lacks a local tech employer. Local work and remote work both count. Show both when a city is written up. |
| Visa | Not a filter. The owner will do what it takes for a place they want. Do not research visa paths as a reason to cut the list. |
| Household / income | The v1 person ($180k, single, age 27) does **not** decide which places stay. Money figures, once collected, still use that person so they match the existing board. |
| Where the owner would live | Suburbs close to the city. Use the v1 suburb rule when a suburb is named: houses on the ground near that city, not a second city. Name them when a city is being written up. Do not invent one early. |
| Deadline | None. Map the places before treating any city as a plan. |
| Schools (2026-10-28) | **Out for now.** Do not collect public-school outcomes or Jewish day-school prices. |
| Flights | Time and one dated sample fare only. Do not multiply by a guessed number of trips. |
| Healthcare payer | Single, age 27, so the bill uses the same person as the tax rows. This still does not decide which cities stay. |
| Climate | Coldest month, hottest month, annual precipitation, winter daylight, summer humidity. Separate columns. Not a score. |
| Antisemitism | Police anti-Jewish crimes, violent offenses in their own column, plus a second labeled column from a named Jewish organization. Not ordinary crime. Not the terror series. |

Japan is in. Tokyo is the only city in the population note (about 1,000, estimate quality D, mostly expats). On 2026-10-28 the owner asked for a few more Japanese cities. Added because a holiday service exists, not because a population count does: Kobe (Ohel Shelomoh, Jewish Community of Kansai), Osaka (same community; the synagogue is in Kobe), Kyoto (Chabad Kyoto holds the holidays at a Kyoto address). No separate Yokohama service. Do not add Nagoya, Fukuoka, Sapporo, or Hiroshima without one.

## What this search collects

The new topics are **added on top of** the v1 research. They do not replace it. A move-search city keeps every v1 domain that city already has, and new cities get the same domains. Schools are not one of those topics.

| Already in v1, still in this search | Added 2026-10-28 |
|--------------------------------------|------------------|
| Tax stack A / B / D / E at $180k | Flights: block time, stops, one dated economy round-trip fare to TLV |
| Grocery, restaurant, and clothes tills | Healthcare a single 27-year-old resident actually pays |
| Rent, 1BR per m², city patch | Climate: coldest month, hottest month, precipitation, winter daylight, summer humidity |
| Cars, same model, new and used | Antisemitic attacks: police series with violence split out, plus a labeled Jewish-organization column |
| Ordinary crime plus terror/war, city and patch | |
| Road deaths, tech hours, transit / car / nature | |

| Not a reason to cut a place | Not collected |
|----------------------------|---------------|
| Visa difficulty | Schools, for now |
| No local tech employer | Kosher shops and a Shabbat-walkable area |
| | A second tax method |

The implementation plan was kept outside this repository, in the owner's private notes.

v1 cities already on `compare.html` keep their finished tax and price cells. Finish their open v1 gaps (till, rent, crime, used cars) and add the four new topics. Cities that were never on that board get the full v1 row and the four new topics. Empty stays empty. Schools stay uncollected.

## Working list after the locks

Reuse v1 cities when they are already on the board. Do not recollect their tax or prices for this search. New names below are candidates only.

**United States** (2024 community counts; see the canvas for the figures). New York and its suburbs, New Jersey (Northern NJ, MetroWest, Middlesex/Monmouth, Lakewood), Los Angeles, Chicago, San Francisco Bay, Washington, Boston, Philadelphia, South Florida, Atlanta, San Diego, Phoenix, Baltimore, Denver, Cleveland, Detroit, Las Vegas, Dallas, Seattle, St. Louis, Portland OR, Orlando, Houston, Pittsburgh, Minneapolis, Albany, Austin, Hartford, Charlotte, Cincinnati, Tampa, Sarasota, Sacramento, Jacksonville, Tucson, Milwaukee, Columbus, Fairfield County and Stamford, New Haven, Springfield, Worcester, Rhode Island, San Antonio, Salt Lake City, Portland ME.

Already on the v1 board: Palo Alto, Mountain View, San Jose, Seattle, Manhattan, Brooklyn, Boston/Cambridge, Austin, San Diego, Denver, Washington, Pittsburgh, Portland, Miami, Philadelphia, Dallas.

**Canada** (2021 census, 1,000+). Toronto, Montreal, Vancouver, Ottawa–Gatineau, Winnipeg, Calgary, Edmonton, Hamilton, Victoria, London ON, Halifax, Barrie, Kitchener–Waterloo–Cambridge, St. Catharines–Niagara, Oshawa, Kingston.

**Europe, large communities.** UK (London, Manchester, Leeds, Glasgow, Gateshead, Liverpool, Birmingham, Brighton, Bournemouth), France (Paris, Marseille, Lyon, Strasbourg, Toulouse, Nice, Bordeaux, Grenoble, Montpellier, Lille, Nancy, Metz), Germany (Berlin, Munich, Frankfurt, Düsseldorf, Cologne, Hamburg, Stuttgart, Hanover), Netherlands (Amsterdam, Rotterdam, The Hague), Belgium (Antwerp, Brussels), Italy (Rome, Milan, Florence, Turin, Venice, Livorno), Switzerland (Zurich, Geneva, Basel, Lausanne), Sweden (Stockholm, Gothenburg, Malmö), Spain (Madrid, Barcelona, Málaga/Marbella, Valencia), Austria (Vienna), Hungary (Budapest).

**Europe, smaller room — accepted.** Warsaw, Kraków, Wrocław, Bucharest, Copenhagen, Riga, Athens, Thessaloniki, Lisbon, Porto, Prague, Bratislava, Dublin, Vilnius, Sofia, Tallinn, Zagreb, Belgrade, Helsinki, Oslo, Chișinău.

**Small seats kept by name.** Luxembourg, Monaco, Gibraltar.

**Japan.** Tokyo, Kobe, Osaka, Kyoto.

Tbilisi is off. It was in the Caucasus option the owner did not take.

Russia, Ukraine, Belarus, and Iran stay in the population source and off the planning list.

## What v1 already measured, when a city is on both lists

State take A, forced savings B, VAT-in-the-basket D, renter housing levy E, at $180k single. Baskets for food, restaurants, and clothes are locked. Crime, rent, and cars were in scope and not finished. Do not rebuild those from scratch for a city that already has a snapshot.

## Next collection pass

The method questions were answered in `docs/methods/`, and flights, healthcare, climate, and antisemitism have been collected since. Open work is on the site's Coverage page. Schools stay uncollected. Do not invent a number to keep a row full.

St. Louis and Malmö are named above and are not rows. They are not added without the owner asking.
