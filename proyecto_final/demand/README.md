# Demand estimation

Estimates waste generation per task from Censo 2022 population by census
radio and the monthly tonnage recorded for the city, and calibrates the
total to that tonnage. Inputs come from `../data/` (task and node tables
from the network module); outputs land in `../data/`.

## Run

```bash
pip install -r ../requirements.txt
python3 fetch_inputs.py      # radios, population, tonnage series
python3 allocate_demand.py   # allocation and calibration
```

Run both from this directory.

## Definitions

- **Census radio**: the smallest enumeration unit of Censo 2022, coded
  with nine digits (province, department, fraction, radio). The 210
  radios of the Capital department tile the department.
- **Radio demand**: radio population multiplied by a per-capita
  generation rate in kg/day.
- **Task demand**: the share of a radio's demand corresponding to the
  street length of the task inside that radio. Within a radio, homes are
  taken as evenly spread along street frontage, so length is the share
  weights; density differences come from the radios' populations. A task
  crossing a radio boundary contributes its length in each radio it
  touches; the pieces add up to the task's demand. Street pieces outside
  every radio take the demand rate of the nearest radio.
- **Daily target**: mean daily tonnage over the reference period
  (January 2023 – December 2024, 731 days) from the monthly series.
- **Calibration**: one scale factor applied to all task demands so the
  total equals the daily target. The implied per-capita rate before
  scaling and the scale factor are recorded in the metadata.

## Sources

Recorded with retrieval time and counts in `../data/demand_sources.json`:

| Input | Source |
|---|---|
| Radio polygons | INDEC GeoNode, layer `geonode:radios_censales2` (WFS), filtered to Mendoza / Capital |
| Population per radio | INDEC, Censo 2022 bases distributed by datos.gob.ar (`50-mendoza-2022.zip`), variable `PERSONA_P02` summed per radio |
| Monthly tonnage | Municipalidad de la Ciudad de Mendoza open data portal, CKAN dataset `residuos`, resource "Total Residuos 2025" |

## Output files (`../data/`)

| File | Contents |
|---|---|
| `censo2022_radios_capital.geojson` | 210 radio polygons of Capital, EPSG:4326, with `cod_indec` |
| `censo2022_poblacion_capital.csv` | `cod_indec, population` per radio |
| `borbollon_mensual.csv` | `month, tonnes` monthly series as published |
| `demand_sources.json` | Source URLs, retrieval time, counts, code-set differences |
| `tasks_demand.csv` | `task_id, kg, radio_id` — demand per task and its principal radio |
| `demand_allocation.json` | Reference period and target, total population, implied per-capita rate, calibration factor and final total, allocation counts |

One radio (500071611) has no enumerated population; its 3 tasks carry
`kg = 0.0`. One radio with 1,137 residents (500071002) contains no
filtered street piece; its share is redistributed by the calibration
factor. Both facts are recorded in `demand_allocation.json`.
