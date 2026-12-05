# Vélib' Paris bike-sharing system dataset (2023-2024, hourly)

Clean, preprocessed hourly stock data for the ~1,500 stations of the Vélib' Métropole
bike-sharing system in Paris, covering the full 2023-2024 period (~200 MB, NetCDF / xarray).
Variables are stored as uint8 for compact storage.

**Use cases:** bike-sharing demand forecasting, spatio-temporal prediction, urban mobility analysis.

<p align="center">
  <img src="viz/velib_june_comparison.webp" alt="Vélib' stocks: mechanical bikes, e-bikes and docks in June" width="700">
</p>

The data file is attached to the [GitHub release](https://github.com/adecacqueray/velib/releases) and fetched by `load_data.py`.

⚠️ The dataset is not publicly released yet, pending confirmation from Smovengo. It will be available very soon.

```python
# ==== install ======
# Notebook command; in a terminal, drop the "%"
%pip install xarray netcdf4

# ==== load =========
# downloads data/velibstocks_20232024.nc on first call
from load_data import load
data = load()

# ==== overview =====
data  # nice pandas-like display
# print(data)  # overview as a string
```

To only download the file, run `python load_data.py`, or:

```bash
curl -L -o data/velibstocks_20232024.nc https://github.com/adecacqueray/velib/releases/download/v1.0/velibstocks_20232024.nc
```

Included, at an hourly frequency:
- stocks: electric and mechanical bikes, station operational status
- flows: bikes in and out per hour
- weather and holiday covariates for Paris over the 2023-2024 period
- spatial covariates (latitude, longitude, altitude)

<p align="center">
  <img src="viz/features.png" alt="Features" width="500">
</p>

## Glossary

- `vm` / `vae`: mechanical / electric bikes (*vélo mécanique* / *vélo à assistance électrique*)
- `disp`: available; `indisp`: unavailable bikes (maintenance, battery etc.)
- `docks`: free docking points; `cap`: effective capacity (`vm_disp + vae_disp + indisp + docks == cap`)
- `operative`: whether the station is operational
- `flux_plus` / `flux_minus`: bikes returned to / taken from the station between `t` and `t + 1h`
- `feries`: school holidays (`vacances`) and public holidays (`is_ferie`)
- `meteo_h`: Météo-France hourly weather (`TX` max temp °C, `U` humidity %, `DRR1` rain duration min, `FXI` max gust m/s, `GLO` solar radiation J/cm², `INS` sunshine min, `PSTAT` pressure hPa)

## License and credits

Unofficial dataset, preprocessed as part of a Smovengo–Inria research collaboration.
Not endorsed by Smovengo, Vélib' Métropole or Météo-France; provided as is, without warranty.

Released under the [Licence Ouverte / Open Licence 2.0 (Etalab)](https://www.etalab.gouv.fr/licence-ouverte-open-licence/).
Sources for the raw data:
- Vélib' data: © Smovengo / Syndicat Autolib' Vélib' Métropole
- Weather data: © Météo-France