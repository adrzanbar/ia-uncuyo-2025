#!/usr/bin/env python3
"""
Emission model: two-regime linear fuel-consumption rate (FCR) in load.

Regimes are set by arc speed against a threshold: collection
(stop-and-go service) at or below it, circulation above it. Within a
regime the fuel rate per kilometre is linear in transported load.

Calibration (see code/README.md, "Emissions"): COPERT Tier 3 energy
consumption for rigid 14-20 t diesel trucks (Euro V, SCR, flat slope),
from the EMEP/EEA Guidebook Appendix 4 factor set, evaluated at the
representative regime speeds; load spread from the COPERT load
reduction factors; CO2 from the guidebook diesel carbon factor.
"""

from enum import Enum

Q_KG = 7000.0  # assumed compactor capacity (project hypothesis)

# Regime speeds (km/h): collection stop-and-go vs representative
# circulation speed on this instance (median implied speed ~35 km/h).
COLLECTION_SPEED_KMH = 6.0
CIRCULATION_SPEED_KMH = 35.0
SPEED_THRESHOLD_KMH = 10.0  # v*: at or below -> collection regime

# COPERT Tier 3 energy-consumption function (MJ/km), rigid 14-20 t
# diesel, Euro V SCR, slope 0, half load:
#   EC(V) = (a*V^2 + b*V + c + d/V) * (1 - RF(load))
EC_COEFFS = (0.002685, -0.328497, 15.80972, 57.703836)
EC_MIN_SPEED_KMH = 5.0
EC_MAX_SPEED_KMH = 75.0
# Load reduction factors (1 - RF) at load fractions 0, 0.5, 1, same row set.
LOAD_FACTORS = ((0.0, 1.0 - 0.130869), (0.5, 1.0), (1.0, 1.0 + 0.133197))

DIESEL_MJ_PER_KG = 42.7       # from guidebook Tier 2 FC/EC table pairs
DIESEL_KG_PER_LITRE = 0.835   # diesel density assumption (EN 590 range)
CO2_KG_PER_KG_DIESEL = 3.180  # guidebook Tier 1 diesel carbon factor
CO2_KG_PER_LITRE = CO2_KG_PER_KG_DIESEL * DIESEL_KG_PER_LITRE


class Regime(Enum):
    COLLECTION = "collection"
    CIRCULATION = "circulation"


def _load_factor(load_fraction):
    points = LOAD_FACTORS
    if load_fraction <= points[1][0]:
        x0, y0 = points[0]
        x1, y1 = points[1]
    else:
        x0, y0 = points[1]
        x1, y1 = points[2]
    return y0 + (y1 - y0) * (load_fraction - x0) / (x1 - x0)


def energy_mj_per_km(speed_kmh, load_kg):
    """COPERT Tier 3 energy consumption (MJ/km) at a speed and load."""
    if not (EC_MIN_SPEED_KMH <= speed_kmh <= EC_MAX_SPEED_KMH):
        raise ValueError(
            f"speed {speed_kmh} outside COPERT function range "
            f"{EC_MIN_SPEED_KMH}..{EC_MAX_SPEED_KMH} km/h")
    if not (0.0 <= load_kg <= Q_KG):
        raise ValueError(f"load {load_kg} outside 0..{Q_KG:.0f} kg")
    a, b, c, d = EC_COEFFS
    base = a * speed_kmh ** 2 + b * speed_kmh + c + d / speed_kmh
    return base * _load_factor(load_kg / Q_KG)


def regime_speed(regime):
    return COLLECTION_SPEED_KMH if regime is Regime.COLLECTION else CIRCULATION_SPEED_KMH


def fcr_l_per_km(load_kg, regime):
    """Fuel consumption rate (L/km), linear in load within the regime."""
    energy = energy_mj_per_km(regime_speed(regime), load_kg)
    return energy / DIESEL_MJ_PER_KG / DIESEL_KG_PER_LITRE


def regime_for_speed(speed_kmh):
    return Regime.COLLECTION if speed_kmh <= SPEED_THRESHOLD_KMH else Regime.CIRCULATION


def fuel_l(distance_km, load_kg, regime):
    return distance_km * fcr_l_per_km(load_kg, regime)


def co2_kg(distance_km, load_kg, regime):
    return fuel_l(distance_km, load_kg, regime) * CO2_KG_PER_LITRE


def co2_kg_at_speed(distance_km, load_kg, speed_kmh):
    return co2_kg(distance_km, load_kg, regime_for_speed(speed_kmh))


def leg_emissions(distance_km, load_before_kg, load_gained_kg, regime):
    """
    Emissions of one leg. Load increases linearly along a service leg,
    so its mean load is before + gained/2; travel legs gain nothing.
    Returns (fuel_litres, co2_kg, load_after_kg).
    """
    mean_load = load_before_kg + load_gained_kg / 2.0
    litres = fuel_l(distance_km, mean_load, regime)
    return litres, litres * CO2_KG_PER_LITRE, load_before_kg + load_gained_kg


def trip_emissions(legs):
    """
    Total emissions of a trip.

    legs: iterable of (distance_km, load_before_kg, load_gained_kg, regime).
    Returns (fuel_litres, co2_kg, final_load_kg).
    """
    total_fuel = 0.0
    final_load = 0.0
    for distance_km, load_before, gained, regime in legs:
        litres, _co2, final_load = leg_emissions(
            distance_km, load_before, gained, regime)
        total_fuel += litres
    return total_fuel, total_fuel * CO2_KG_PER_LITRE, final_load


def empty_full_table():
    """Empty/full FCR per regime (L/km), derived from the calibration."""
    table = {}
    for regime in Regime:
        table[regime] = (fcr_l_per_km(0.0, regime), fcr_l_per_km(Q_KG, regime))
    return table


def run_tests():
    checks = []

    def check(name, condition):
        checks.append((name, bool(condition)))
        print(f"  {'✓' if condition else '✗'} {name}")
        assert condition, name

    print("Monotonicity in load (each regime):")
    for regime in Regime:
        rates = [fcr_l_per_km(load, regime) for load in (0, 1750, 3500, 5250, Q_KG)]
        check(f"{regime.value}: FCR strictly increases with load",
              all(b > a for a, b in zip(rates, rates[1:])))

    print("Regime ordering at equal load:")
    for load in (0.0, Q_KG):
        check(f"load {load:.0f}: collection FCR > circulation FCR",
              fcr_l_per_km(load, Regime.COLLECTION) > fcr_l_per_km(load, Regime.CIRCULATION))

    print("Speed threshold:")
    check("10 km/h or below is collection",
          regime_for_speed(10.0) is Regime.COLLECTION)
    check("above 10 km/h is circulation",
          regime_for_speed(10.1) is Regime.CIRCULATION)

    print("Loaded return costs more than empty return:")
    empty_leg = co2_kg(10.0, 0.0, Regime.CIRCULATION)
    loaded_leg = co2_kg(10.0, Q_KG, Regime.CIRCULATION)
    check("return leg at full load > at empty load", loaded_leg > empty_leg)

    print("Service-leg midpoint integration:")
    litres, _co2, after = leg_emissions(1.0, 1000.0, 2000.0, Regime.COLLECTION)
    check("mean load is before + gained/2",
          abs(litres - fcr_l_per_km(2000.0, Regime.COLLECTION)) < 1e-12)
    check("load after leg is before + gained", after == 3000.0)

    print("Validity ranges:")
    for bad_call, name in [
            (lambda: energy_mj_per_km(2.0, 0.0), "speed below COPERT range rejected"),
            (lambda: energy_mj_per_km(90.0, 0.0), "speed above COPERT range rejected"),
            (lambda: fcr_l_per_km(Q_KG + 1, Regime.COLLECTION), "load above Q rejected")]:
        try:
            bad_call()
            raised = False
        except ValueError:
            raised = True
        check(name, raised)

    print(f"\nAll {len(checks)} checks passed.")


def print_parameter_table():
    print("Derived FCR coefficients (L/km), COPERT Euro V rigid 14-20 t:")
    print(f"  diesel: {DIESEL_MJ_PER_KG} MJ/kg, {DIESEL_KG_PER_LITRE} kg/L, "
          f"{CO2_KG_PER_LITRE:.3f} kg CO2/L")
    for regime, (empty, full) in empty_full_table().items():
        speed = regime_speed(regime)
        print(f"  {regime.value:>12s} @ {speed:.0f} km/h: "
              f"empty {empty:.3f}  half {fcr_l_per_km(Q_KG/2, regime):.3f}  "
              f"full {full:.3f} L/km  (EC half {energy_mj_per_km(speed, Q_KG/2):.2f} MJ/km)")


if __name__ == "__main__":
    print_parameter_table()
    print()
    run_tests()
