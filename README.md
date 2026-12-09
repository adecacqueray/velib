# Vélib' Paris bike-sharing system dataset (2023-2024, hourly)

Clean, preprocessed hourly stock data for the ~1,500 stations of the Vélib' Métropole
bike-sharing system in Paris, covering the full 2023-2024 period.
Stocks and flows are stored as uint8 for compact storage (~100 MB, NetCDF / xarray).

**Use cases:** bike-sharing demand forecasting, spatio-temporal prediction, urban mobility analysis.

<p align="center">
  <img src="viz/velib_june_comparison.webp" alt="Vélib' stocks: mechanical bikes, e-bikes and docks in June" width="700">
</p>

The data file is attached to the [GitHub release](https://github.com/adecacqueray/velib/releases). Run the following command from a terminal to download it:

```bash
curl -L -o velib_20232024.nc https://github.com/adecacqueray/velib/releases/download/v1.0/velib_20232024.nc
```

⚠️ The dataset is not publicly released yet, pending confirmation from Smovengo. It will be available very soon.

Install:

```bash
pip install xarray netcdf4
```

Quick start:

```python
import xarray as xr

data = xr.open_dataset("velib_20232024.nc")
print(data)

# Paris geometry (Seine banks & arrondissements), stored in the "city" group
city = xr.open_dataset("velib_20232024.nc", group="city")
print(city)
```

Interactive visualisation (requires numpy, matplotlib):

```bash
python3 -m draw_animated_map
```

Included, at an hourly frequency:
- stocks: mechanical and electric bikes, unavailable bikes, free docks
- flows: bikes in and out per hour
- station operational status
- weather and holiday covariates for Paris over the 2023-2024 period
- station covariates (capacity, latitude, longitude, altitude, arrondissement, Seine bank)

<p align="center">
  <img src="viz/features.png" alt="Features" width="500">
</p>

## Station order, grid layout

The station order is not arbitrary: the 1,554 entries of the `station` dimension follow a
**37 × 42 grid layout** (row-major) which is spatially coherent so that neighbours in the
grid are close in space. Any `(station, ...)` array can be reshaped into an image-like tensor,
ready for heatmaps, machine learning etc. :

```python
X = data["stocks"].values             # (station, time, stock)
Ximage = X.reshape(37, 42, *X.shape[1:])  # (37, 42, time, stock)
```

## Geography, city group

The file also holds a `city` group with Paris geometry, to draw maps of Paris:
```python
import xarray as xr
city = xr.open_dataset("velib_20232024.nc", group="city")
```
- `seine` `(seine_bank, seine_node, lonlat)`: left and right banks of the Seine, as polylines
- `arrondissements` `(arrondissement, arrondissement_node, lonlat)`: boundaries of the 20 arrondissements, as polygons

## Glossary

- `stocks` `(station, time, stock)`:
  - `mechanical` / `electric`: available mechanical bikes / e-bikes
  - `unavailable`: bikes docked but not available (maintenance, battery, etc.)
  - `free_docks`: free docking points
  - the four stocks add up to the effective capacity of the station at time `t`
- `flows` `(station, time, flow)`: `arrivals` / `departures`, bikes returned to / taken from the station between `t` and `t + 1h`
- `is_operational` `(station, time)`: whether the station is operational
- `station_features` `(station, station_feature)`: `capacity`, `latitude`, `longitude`, `altitude`, `arrondissement`, `seine_bank`, `is_padding`
- `time_features` `(time, time_feature)`:
  - `school_holiday`, `public_holiday`: 1 if the hour falls in a school holiday / on a public holiday
  - Météo-France hourly weather: `TX` max temp °C, `U` humidity %, `HUN` time of the minimum humidity (hhmm), `DRR1` rain duration min, `FXI` max gust m/s, `GLO` solar radiation J/cm², `INS` sunshine min, `PSTAT` pressure hPa

## License and credits

Unofficial dataset, preprocessed as part of a Smovengo–Inria research collaboration.
Not endorsed by Smovengo, Vélib' Métropole or Météo-France; provided as is, without warranty.

Released under the [Licence Ouverte / Open Licence 2.0 (Etalab)](https://www.etalab.gouv.fr/licence-ouverte-open-licence/).
Sources for the raw data:
- Vélib' data: © Smovengo / Syndicat Autolib' Vélib' Métropole
- Weather data: © Météo-France
