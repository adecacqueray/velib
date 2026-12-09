"""Animated map of Vélib stocks. Each grid quad is split into 4 quarters and each
station writes its value into its adjacent quarters.
  abs: density (value / km²), the station's value is split evenly over its quarters
  rel: value / station capacity (1 = 100%), copied as is into its quarters
Stations without a position (padding, NaN) are not drawn, nor are the quarters touching them.
Navigation: mouse wheel to zoom, toolbar pan (key p) to move, h to reset the view,
play button or space bar to run the time."""

DATA_PATH = "velib_20232024.nc"
# one of ds.stock or ds.flow: mechanical, ...
VAR_NAME = "mechanical"
GRID = (37, 42)               # stations are stored in this grid order (row-major)
PLOT_VALUES = ("abs", "rel")  # panels, left to right
START, STOP = 0, 10_000
QUANTILES = (0.0, 0.9)        # colorbar bounds
ZOOM = 0.01                   # initial view: stations lon/lat quantiles (ZOOM, 1 - ZOOM)
INTERVAL = 250                # ms between two frames when playing
CMAP = "viridis"

import numpy as np
import xarray as xr
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button

ds = xr.open_dataset(DATA_PATH)
city = xr.open_dataset(DATA_PATH, group="city")
R, C = GRID
T = slice(START, STOP + 1)
feat = ds["station_features"]

# grid vertices (R, C), NaN where there is no position
lonlat = feat.sel(station_feature=["longitude", "latitude"]).values
lonlat[feat.sel(station_feature="is_padding").values == 1] = np.nan
lon, lat = lonlat.T.reshape(2, R, C)
lat0 = np.nanmean(lat)

# station values (R*C, T), NaN when not operational
if VAR_NAME in ds.stock:
    raw = ds["stocks"].sel(stock=VAR_NAME).values[:, T].astype(float)
else:
    raw = ds["flows"].sel(flow=VAR_NAME).values[:, T].astype(float)

raw[~ds["is_operational"].values[:, T]] = np.nan
cap = feat.sel(station_feature="capacity").values
cap = np.where(cap > 0, cap, np.nan)

# refined grid (2R-1, 2C-1): vertices, edge midpoints, quad centers
def refine(A):
    F = np.empty((2 * R - 1, 2 * C - 1))
    F[::2, ::2] = A
    F[1::2, ::2] = (A[:-1] + A[1:]) / 2
    F[::2, 1::2] = (A[:, :-1] + A[:, 1:]) / 2
    F[1::2, 1::2] = (A[:-1, :-1] + A[1:, :-1] + A[:-1, 1:] + A[1:, 1:]) / 4
    return F

lon2, lat2 = refine(lon), refine(lat)

# quarter areas (km², from the diagonals); NaN if zero or touching a missing vertex
x, y = lon2 * 111.32 * np.cos(np.deg2rad(lat0)), lat2 * 110.57
area = 0.5 * np.abs((x[1:, 1:] - x[:-1, :-1]) * (y[:-1, 1:] - y[1:, :-1])
                    - (y[1:, 1:] - y[:-1, :-1]) * (x[:-1, 1:] - x[1:, :-1]))
area[~(area > 0)] = np.nan

# quarter (a, b) belongs to station ((a+1)//2, (b+1)//2), which has
# deg quarters (4 inside, 2 on an edge, 1 in a corner)
deg = np.ones((R, C))
deg[1:-1, :] *= 2
deg[:, 1:-1] *= 2
ia = (np.arange(2 * R - 2) + 1) // 2
ja = (np.arange(2 * C - 2) + 1) // 2
quarters = lambda v: v.reshape(R, C, -1)[ia][:, ja]

fields = {"abs": quarters(raw / deg.ravel()[:, None]) / area[..., None],
          "rel": quarters(raw / cap[:, None])}
for D in fields.values():
    D[np.isnan(area)] = np.nan
labels = {"abs": f"absolute: {VAR_NAME} / km²", "rel": f"relative: {VAR_NAME} / capacity"}

# pcolormesh needs finite coordinates: missing vertices are moved anywhere, their quarters are masked
lon2, lat2 = (np.where(np.isnan(A), np.nanmean(A), A) for A in (lon2, lat2))

# figure (shared axes: panning / zooming one panel moves the others)
fig, axes = plt.subplots(1, len(PLOT_VALUES), figsize=(7 * len(PLOT_VALUES), 7),
                         squeeze=False, sharex=True, sharey=True)
plt.subplots_adjust(bottom=0.12)
meshes = []
for ax, kind in zip(axes[0], PLOT_VALUES):
    D = fields[kind]
    vmin, vmax = np.nanquantile(D, QUANTILES) if kind == "abs" else (0, 1)
    mesh = ax.pcolormesh(lon2, lat2, np.ma.masked_invalid(D[..., 0]), cmap=CMAP, vmin=vmin, vmax=vmax)
    for bank in city["seine"].values:
        ax.plot(*bank.T, color="#9ecbff", lw=1)
    for poly in city["arrondissements"].values:
        ax.plot(*np.vstack([poly, poly[:1]]).T, color="white", lw=0.5, alpha=0.6)
    ax.set_aspect(1 / np.cos(np.deg2rad(lat0)))
    ax.set_facecolor(plt.get_cmap(CMAP)(0.0))
    ax.set_xticks([]); ax.set_yticks([])
    ax.set_title(labels[kind])
    meshes.append((mesh, D))

# initial view: stations quantiles
q = (ZOOM, 1 - ZOOM)
axes[0, 0].set_xlim(np.nanquantile(lon, q)); axes[0, 0].set_ylim(np.nanquantile(lat, q))

slider = Slider(fig.add_axes([0.15, 0.04, 0.6, 0.03]), "time", START, STOP, valinit=START, valstep=1)
play = Button(fig.add_axes([0.8, 0.03, 0.08, 0.05]), "play")

def update(t):
    for mesh, D in meshes:
        mesh.set_array(np.ma.masked_invalid(D[..., int(t) - START]).ravel())
    fig.suptitle(np.datetime_as_string(ds["time"].values[int(t)], unit="h"))
    fig.canvas.draw_idle()

# mouse wheel zoom, centered on the cursor
def on_scroll(event):
    ax = event.inaxes
    if ax not in axes[0]:
        return
    s = 0.8 if event.button == "up" else 1.25
    x, y = event.xdata, event.ydata
    (x0, x1), (y0, y1) = ax.get_xlim(), ax.get_ylim()
    ax.set_xlim(x - (x - x0) * s, x + (x1 - x) * s)
    ax.set_ylim(y - (y - y0) * s, y + (y1 - y) * s)
    fig.canvas.draw_idle()

# play / pause: a timer moves the time slider, looping at the end
timer = fig.canvas.new_timer(interval=INTERVAL)
timer.add_callback(lambda: slider.set_val(slider.val + 1 if slider.val < STOP else START))

def toggle(_=None):
    if play.label.get_text() == "play":
        timer.start(); play.label.set_text("pause")
    else:
        timer.stop(); play.label.set_text("play")
    fig.canvas.draw_idle()

slider.on_changed(update)
play.on_clicked(toggle)
fig.canvas.mpl_connect("scroll_event", on_scroll)
fig.canvas.mpl_connect("key_press_event", lambda e: e.key == " " and toggle())
update(START)
plt.show()