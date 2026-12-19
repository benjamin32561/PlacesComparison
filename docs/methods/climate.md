# Climate

Each row names the station. The source is the national meteorological service or a WMO normal.

Fields:

- `coldest_month_c`
- `hottest_month_c`
- `precip_mm_year`
- `winter_solstice_daylight_hours` for that latitude, from a published astronomical table
- `summer_humidity`: the mean relative humidity of the hottest month, only if that office publishes it

If the station file has no humidity figure, the humidity cell is a gap. Do not substitute a heat index from another publisher.

ERA5 reanalysis, through the Open-Meteo archive, is an accepted temperature, precipitation, and humidity source when a national or WMO station normal is not the file in hand. The cell names the dataset, the coordinates, and the 1991–2020 period. It is not labeled as a weather-station normal.

No storm, flood, or earthquake column. No score.
