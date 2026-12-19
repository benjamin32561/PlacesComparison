# Flights

One economy round trip, one adult, to Tel Aviv. The cell stores the date of the fare. One search date covers a whole batch. That date is a midweek day outside a Jewish holiday week and outside a local holiday week.

Fields:

- `origin_airport`
- `dest_airport`, always TLV
- `block_time_minutes` of the shortest published itinerary
- `stops`
- `fare_usd`
- `fare_date`
- `carrier`
- `source`

Block time only. No door-to-door guess. If the only published itinerary has a stop, store that stop count. Do not drop the city.

A published schedule duration and a published from-price may be stored as an estimate. The cell says `estimate` and names the page and the date it was read. It is not a held ticket.

If several airports serve the city, store the one with the shortest published block time and name it.

**Connections built from schedules (the owner, 2026-12-17).** Flight-search pages block automated reads, so a city with no nonstop and no readable published itinerary gets its shortest connection built from published schedules. The build has three parts:
- the fastest published nonstop from the city's airport to a hub;
- the hub's published nonstop to TLV;
- the hub's published minimum connecting time, which is added between the two.

Try every hub that has a published nonstop to TLV, and keep the shortest total. The cell carries `"estimate": true` and `"estimate_kind": "constructed_itinerary"`, names both flights, their block times, the hub and the connecting time, and sets `stops` to 1. A published itinerary found in an airline timetable or an Internet Archive capture always wins over a built one.

A suburb uses the parent city's airport and the cell says so, unless that suburb has its own airport.

Tel Aviv, Ramat Gan, and Herzliya are the destination. Their flight cells are the gap `destination`. No fare. No zero minutes.

No trips-per-year field.
