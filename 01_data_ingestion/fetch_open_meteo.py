"""Fetch hourly historical Hàng Xanh weather from Open-Meteo."""
from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

import pandas as pd
import requests

URL = "https://archive-api.open-meteo.com/v1/archive"
LATITUDE, LONGITUDE = 10.8012, 106.7114
TIMEZONE = "Asia/Ho_Chi_Minh"
DEFAULT_START = date(2026, 8, 16)
DEFAULT_END = date(2026, 11, 13)
VARS = ["precipitation", "temperature_2m", "relative_humidity_2m", "wind_speed_10m"]


def fetch(start: date, end: date) -> pd.DataFrame:
    params = {
        "latitude": LATITUDE, "longitude": LONGITUDE,
        "hourly": ",".join(VARS), "timezone": TIMEZONE,
        "start_date": start.isoformat(), "end_date": end.isoformat(),
    }
    response = requests.get(URL, params=params, timeout=60)
    response.raise_for_status()
    payload = response.json()
    if "hourly" not in payload:
        raise ValueError(f"Unexpected Open-Meteo response: {payload}")
    df = pd.DataFrame(payload["hourly"]).rename(columns={"time": "timestamp"})
    # API returns local wall time when a timezone is requested. Attach the
    # offset using the payload timezone so exported ISO-8601 timestamps remain unambiguous.
    tz = payload.get("timezone", TIMEZONE)
    df["timestamp"] = pd.to_datetime(df["timestamp"]).dt.tz_localize(tz)
    df["timezone"] = tz
    df["latitude"] = payload.get("latitude")
    df["longitude"] = payload.get("longitude")
    df["requested_latitude"] = LATITUDE
    df["requested_longitude"] = LONGITUDE
    return df


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    # Fixed 90-day reference window matching data_sources.md for reproducibility.
    parser.add_argument("--start", type=date.fromisoformat, default=DEFAULT_START)
    parser.add_argument("--end", type=date.fromisoformat, default=DEFAULT_END)
    parser.add_argument("--output", type=Path, default=Path(__file__).with_name("open_meteo_hcm_sample.csv"))
    args = parser.parse_args()
    if args.start > args.end:
        parser.error("--start must be on or before --end")
    df = fetch(args.start, args.end)
    expected_rows = ((args.end - args.start).days + 1) * 24
    if len(df) != expected_rows:
        print(f"Warning: expected {expected_rows} hourly rows, received {len(df)}")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(args.output, index=False, encoding="utf-8-sig")
    print(f"Saved {len(df)} hourly rows to {args.output}")
    daily_rain = df.assign(date=df["timestamp"].dt.date).groupby("date")["precipitation"].sum(min_count=1)
    missing_days = int(daily_rain.isna().sum())
    print(
        f"Period: {df['timestamp'].min()} -> {df['timestamp'].max()} | "
        f"rain hours: {(df['precipitation'] > 0).sum()} | "
        f"wet/dry/missing days: {(daily_rain > 0).sum()}/{(daily_rain == 0).sum()}/{missing_days} | "
        f"max hourly/daily precipitation: {df['precipitation'].max():.1f}/{daily_rain.max():.1f} mm"
    )
    print(df.head(3).to_string(index=False))


if __name__ == "__main__":
    main()
