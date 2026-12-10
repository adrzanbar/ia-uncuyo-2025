#!/usr/bin/env python3
"""
Download demand inputs: Censo 2022 radios and population for Capital
(Mendoza), and the monthly waste tonnage series of the City of Mendoza.

Outputs (in ../../data/):
  censo2022_radios_capital.geojson   radio polygons, EPSG:4326
  censo2022_poblacion_capital.csv    cod_indec, population per radio
  borbollon_mensual.csv              month, tonnes
  demand_sources.json                source URLs, retrieval time, counts
"""

import csv
import io
import json
import urllib.parse
import urllib.request
import zipfile
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

DATA_DIR = Path(__file__).parent.parent.parent / "data"
DATA_DIR.mkdir(exist_ok=True)

WFS_URL = "https://geonode.indec.gob.ar/geoserver/wfs"
CENSO_ZIP_URL = ("https://infra.datos.gob.ar/catalog/indec/dataset/48/"
                 "distribution/48.13/download/50-mendoza-2022.zip")
BORBOLLON_CSV_URL = (
    "https://datos.ciudaddemendoza.gob.ar/dataset/"
    "84e148ba-74b2-4699-8fea-aa609366503d/resource/"
    "fddef513-0e7c-4344-bd8e-473a28cd61e3/download/total-residuos-2025.csv")

PROVINCE_CODE = "50"      # Mendoza
DEPARTMENT_CODE = "007"   # Capital, within the province


def fetch_radios():
    """Radio polygons of Capital from the INDEC GeoNode WFS service."""
    params = {
        "service": "WFS", "version": "1.1.0", "request": "GetFeature",
        "typeName": "geonode:radios_censales2",
        "outputFormat": "application/json", "srsName": "EPSG:4326",
        "CQL_FILTER": "jur='Mendoza' AND dpto='Capital'",
    }
    url = WFS_URL + "?" + urllib.parse.urlencode(params)
    with urllib.request.urlopen(url, timeout=180) as response:
        collection = json.load(response)
    features = collection["features"]
    for f in features:
        p = f["properties"]
        p.pop("fid", None)
        p.pop("id", None)
        p.pop("sag", None)
    out = DATA_DIR / "censo2022_radios_capital.geojson"
    with open(out, "w") as fh:
        json.dump(collection, fh)
    codes = sorted(f["properties"]["cod_indec"] for f in features)
    print(f"Radios: {len(features)} -> {out}")
    return codes, url


def _download(url, timeout=180):
    request = urllib.request.Request(
        url, headers={"User-Agent": "Mozilla/5.0 (demand estimation)"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read()


def fetch_population():
    """
    Population per radio: persons counted in the Censo 2022 Mendoza base,
    variable PERSONA_P02 (sex, a partition of all persons), department 007.
    """
    payload = _download(CENSO_ZIP_URL, timeout=180)
    population = defaultdict(int)
    with zipfile.ZipFile(io.BytesIO(payload)) as archive:
        with archive.open("50-mendoza-2022-persona.csv") as fh:
            reader = csv.DictReader(
                (line.decode("utf-8-sig") for line in fh))
            for row in reader:
                if row["cod_dep"] != DEPARTMENT_CODE:
                    continue
                if row["cod_variable"] != "PERSONA_P02":
                    continue
                code = (PROVINCE_CODE + DEPARTMENT_CODE
                        + row["fraccion"].zfill(2) + row["radio"].zfill(2))
                population[code] += int(float(row["cantidad"]))
    out = DATA_DIR / "censo2022_poblacion_capital.csv"
    with open(out, "w", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(["cod_indec", "population"])
        for code in sorted(population):
            writer.writerow([code, population[code]])
    print(f"Population: {len(population)} radios, "
          f"{sum(population.values())} persons -> {out}")
    return dict(population)


def fetch_borbollon():
    """Monthly total waste tonnage, City of Mendoza open data (CKAN)."""
    text = _download(BORBOLLON_CSV_URL, timeout=120).decode("utf-8-sig")
    rows = []
    for row in csv.DictReader(io.StringIO(text)):
        month = row["AñoMes"][:7]
        tonnes = float(row["Total Residuos Tn"].strip().replace(",", "."))
        rows.append((month, tonnes))
    out = DATA_DIR / "borbollon_mensual.csv"
    with open(out, "w", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(["month", "tonnes"])
        writer.writerows(rows)
    print(f"Borbollón: {len(rows)} months {rows[0][0]}..{rows[-1][0]} -> {out}")
    return rows


def main():
    radio_codes, wfs_url = fetch_radios()
    population = fetch_population()
    series = fetch_borbollon()

    missing_population = [c for c in radio_codes if c not in population]
    extra_population = [c for c in population if c not in radio_codes]
    metadata = {
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
        "radios": {
            "source": "INDEC GeoNode, layer geonode:radios_censales2 (WFS)",
            "url": wfs_url,
            "department": "Mendoza, Capital (cod 50007)",
            "n_radios": len(radio_codes),
        },
        "population": {
            "source": "INDEC, Censo 2022 base redistributed by datos.gob.ar "
                      "(50-mendoza-2022.zip), variable PERSONA_P02",
            "url": CENSO_ZIP_URL,
            "n_radios": len(population),
            "total": sum(population.values()),
            "radio_codes_without_population": missing_population,
            "population_codes_without_radio": extra_population,
        },
        "borbollon_series": {
            "source": "Municipalidad de la Ciudad de Mendoza, Portal de "
                      "Datos Abiertos, dataset Residuos, resource "
                      "'Total Residuos 2025' (monthly tonnes)",
            "url": BORBOLLON_CSV_URL,
            "n_months": len(series),
            "from": series[0][0],
            "to": series[-1][0],
        },
    }
    out = DATA_DIR / "demand_sources.json"
    with open(out, "w") as fh:
        json.dump(metadata, fh, indent=2, ensure_ascii=False)
    print(f"Metadata -> {out}")
    print(json.dumps(metadata, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
