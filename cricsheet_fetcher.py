"""
CricSheet Data Fetcher
Downloads IPL ball-by-ball data from cricsheet.org and caches it locally.
Auto-refreshes every 12 hours.
"""

import os
import io
import time
import zipfile
import glob
import pandas as pd
import requests
import streamlit as st

DATA_DIR = os.path.join(os.path.dirname(__file__), "cricsheet_data")
DELIVERIES_CSV = os.path.join(DATA_DIR, "all_ipl_deliveries.csv")
MATCH_INFO_CSV = os.path.join(DATA_DIR, "all_ipl_match_info.csv")
TIMESTAMP_FILE = os.path.join(DATA_DIR, ".last_fetch")
CRICSHEET_URL = "https://cricsheet.org/downloads/ipl_male_csv2.zip"
CACHE_TTL_SECONDS = 12 * 60 * 60  # 12 hours


def _needs_refresh() -> bool:
    """Check if cached data is stale or missing."""
    if not os.path.exists(DELIVERIES_CSV) or not os.path.exists(MATCH_INFO_CSV):
        return True
    if not os.path.exists(TIMESTAMP_FILE):
        return True
    try:
        with open(TIMESTAMP_FILE, "r") as f:
            last_ts = float(f.read().strip())
        return (time.time() - last_ts) > CACHE_TTL_SECONDS
    except (ValueError, OSError):
        return True


def _download_and_extract():
    """Download CricSheet IPL zip and extract CSVs."""
    os.makedirs(DATA_DIR, exist_ok=True)
    extract_dir = os.path.join(DATA_DIR, "raw")
    os.makedirs(extract_dir, exist_ok=True)

    resp = requests.get(CRICSHEET_URL, timeout=120)
    resp.raise_for_status()

    with zipfile.ZipFile(io.BytesIO(resp.content), "r") as zf:
        zf.extractall(extract_dir)

    # ── Deliveries (ball-by-ball) ──────────────────────────────────────────
    delivery_files = glob.glob(os.path.join(extract_dir, "[0-9]*.csv"))
    delivery_files = [f for f in delivery_files if "_info" not in os.path.basename(f)]

    frames = []
    for fp in delivery_files:
        try:
            df = pd.read_csv(fp, low_memory=False)
            frames.append(df)
        except Exception:
            continue

    if not frames:
        raise RuntimeError("No delivery files found in CricSheet zip")

    deliveries = pd.concat(frames, ignore_index=True)
    deliveries = deliveries[deliveries["innings"].isin([1, 2])]
    deliveries.to_csv(DELIVERIES_CSV, index=False)

    # ── Match info files ───────────────────────────────────────────────────
    info_files = glob.glob(os.path.join(extract_dir, "*_info.csv"))
    info_rows = []
    for fp in info_files:
        match_id = os.path.basename(fp).replace("_info.csv", "")
        try:
            with open(fp, "r", encoding="utf-8") as fh:
                for line in fh:
                    parts = line.strip().split(",", 3)
                    if len(parts) >= 3 and parts[0] == "info":
                        info_rows.append({
                            "match_id": match_id,
                            "field": parts[1],
                            "value": parts[2] if len(parts) == 3 else ",".join(parts[2:]),
                        })
        except Exception:
            continue

    match_info = pd.DataFrame(info_rows)
    match_info.to_csv(MATCH_INFO_CSV, index=False)

    # Timestamp
    with open(TIMESTAMP_FILE, "w") as f:
        f.write(str(time.time()))


@st.cache_data(ttl=CACHE_TTL_SECONDS, show_spinner="Fetching latest IPL data from CricSheet...")
def load_deliveries() -> pd.DataFrame:
    """Return the full deliveries DataFrame, downloading if stale."""
    if _needs_refresh():
        _download_and_extract()
    df = pd.read_csv(DELIVERIES_CSV, low_memory=False)
    df["start_date"] = pd.to_datetime(df["start_date"], errors="coerce")
    df["year"] = df["start_date"].dt.year.astype("Int64")
    return df


@st.cache_data(ttl=CACHE_TTL_SECONDS, show_spinner="Loading match metadata...")
def load_match_info() -> pd.DataFrame:
    """Return the match info DataFrame, downloading if stale."""
    if _needs_refresh():
        _download_and_extract()
    return pd.read_csv(MATCH_INFO_CSV, low_memory=False)
