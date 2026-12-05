"""Download (if needed) and load the Velib stock dataset.

Usage:
    python load_data.py            # just download the data
    from load_data import load     # in Python / a notebook
    data = load()
"""
import hashlib
import sys
import urllib.request
from pathlib import Path

REPO = "adecacqueray/velib"
TAG = "v1.0"
FILENAME = "velibstocks_20232024.nc"
URL = f"https://github.com/{REPO}/releases/download/{TAG}/{FILENAME}"
SHA256 = "dad2929769943cf4a6743eb554d0f0773d33b77ef90c45dbf81adb81c1918f6d"
DEST = Path(__file__).resolve().parent / "data" / FILENAME


def _sha256(path, chunk=1 << 20):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while block := f.read(chunk):
            h.update(block)
    return h.hexdigest()


def _progress(count, block, total):
    if total > 0:
        pct = min(100.0, count * block * 100 / total)
        print(f"\r  {pct:5.1f} %", end="", flush=True)


def download(dest=DEST, force=False):
    """Download the dataset to `dest` (skipped if already there and valid)."""
    dest = Path(dest)
    if dest.exists() and not force:
        if _sha256(dest) == SHA256:
            print(f"Already downloaded: {dest}")
            return dest
        print("Existing file is corrupted, downloading again.")
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(".part")
    print(f"Downloading {URL} (~220 MB)")
    urllib.request.urlretrieve(URL, tmp, _progress)
    print()
    if _sha256(tmp) != SHA256:
        tmp.unlink()
        sys.exit("Error: SHA-256 checksum mismatch, download corrupted.")
    tmp.replace(dest)
    print(f"Saved to {dest}")
    return dest


def load(dest=DEST):
    """Download if needed, then open the dataset with xarray."""
    import xarray as xr

    return xr.open_dataset(download(dest))


if __name__ == "__main__":
    download()
