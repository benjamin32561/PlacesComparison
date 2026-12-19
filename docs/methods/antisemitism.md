# Antisemitism

Two columns. They are never added together.

Police:

- `police_incidents`
- `police_violent`, only when the official table splits violent offenses out
- `police_geo`: `city` or `country`
- `police_source`

The count is the official police or statistical-office hate-crime series for anti-Jewish bias, latest full year. Use a city table when one is published. Otherwise use the country table and set `police_geo` to `country`.

Organization:

- `org_name`
- `org_incidents`
- `org_source`

One named Jewish organization's count for the same year, if they publish one. This column does not replace the police column.

A rate per 100,000 Jews is stored only when the denominator is a DellaPergola country core, a Sheskin US community count, or a Brym Canadian census metro, and the geography matches the count. Do not allocate a national count down to a city.

Israel baseline rows are a gap: an anti-Jewish hate-crime series is not the same object inside Israel. Do not store zero.

Ordinary crime and terror stay in the crime file.
