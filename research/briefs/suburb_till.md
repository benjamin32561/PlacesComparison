# Suburb baskets (2026-12-17) — read BRIEF_cells.md, BRIEF_till.md, BRIEF_restaurants.md, BRIEF_till_wave3.md first

Project (READ ONLY): the PlacesComparison folder (the repository root). Protocol: docs/methods/basket-prices.md (read the rules dated
2026-12-10 and 2026-12-17 at the end). Rows: suburb rows (places.json kind != "city") in data/domains/till.json; every line
is now "not_collected". Replace EVERY line of your rows with a sourced value or a null with a named gap (one sentence: what
was looked for, where, why nothing). Write research/patches/{TASK}/{place_id}.json as you go (one per suburb), plus REPORT.md.
SKIP the six clothes lines (nike_af1, adidas_samba, zara_jeans, zara_tee, hm_jeans, uniqlo_tee): another agent does those.

Rules (the owner):
- The shop/venue must be INSIDE the suburb's own boundary (municipality / CDP / locality). Name it with its address.
  Never the parent city's price. If the suburb has no supermarket / McDonald's / Starbucks / pizzeria / bar / restaurant,
  the line is a named gap saying so ("no supermarket inside Savyon; checked <source>").
- Groceries: the in-suburb branch's own price (webshop with that store selected), OR a chain with ONE national price list
  (Tesco, Sainsbury's, Shufersal online, Migros, Coop, Albert Heijn, Lidl, ALDI, Mercadona...) if that chain has a branch
  inside the suburb (name the branch). Own-brand standard grade, locked size (scale per kg/litre), list price not promo,
  no organic. Cucumbers per piece: piece/0.35 with assumed_weight_kg. No official averages for suburbs.
- Big Mac / cappuccino: the in-suburb McDonald's / Starbucks (delivery-app menu OK, price_kind delivery_app); cappuccino
  fallback = named national café chain or McCafé inside the suburb. Pizza / dinner / beer: a venue inside the suburb,
  same method as the cities (dinner = 2 x median main + water, or no water on the menu).
- Currency of the country; as_of 2026-12-17; read_for = the suburb id; citation named_store; product + note.
Speed matters: work fast, a suburb at a time, don't polish. Never kill browser windows or other processes.
Final message: numbered findings, short.
