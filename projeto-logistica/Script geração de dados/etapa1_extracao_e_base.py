from pathlib import Path
import numpy as np
import pandas as pd
import requests

BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

CITIES = [
    {"city": "São Paulo", "state": "SP", "lat": -23.5505, "lon": -46.6333},
    {"city": "Campinas", "state": "SP", "lat": -22.9099, "lon": -47.0626},
    {"city": "Curitiba", "state": "PR", "lat": -25.4284, "lon": -49.2733},
    {"city": "Belo Horizonte", "state": "MG", "lat": -19.9167, "lon": -43.9345},
]

CARRIERS = ["LogRapida", "ExpressSul", "CargaForte", "MotoFlash"]
STATUS_VARIANTS = [
    "entregue",
    "Entregue ",
    "ENTREGUE",
    "atrasado",
    "em rota",
    "cancelado",
]

START_DATE = "2026-08-01"
END_DATE = "2026-11-30"
N_ORDERS = 4000


def fetch_weather_open_meteo(cities: list[dict], start_date: str, end_date: str) -> pd.DataFrame:
    url = "https://archive-api.open-meteo.com/v1/archive"
    records = []

    for item in cities:
        params = {
            "latitude": item["lat"],
            "longitude": item["lon"],
            "start_date": start_date,
            "end_date": end_date,
            "daily": "precipitation_sum,temperature_2m_max,wind_speed_10m_max",
            "timezone": "America/Sao_Paulo",
        }
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        payload = response.json()

        daily = payload.get("daily", {})
        dates = daily.get("time", [])
        precip = daily.get("precipitation_sum", [])
        temp_max = daily.get("temperature_2m_max", [])
        wind_max = daily.get("wind_speed_10m_max", [])

        for i, dt in enumerate(dates):
            records.append(
                {
                    "city": item["city"],
                    "state": item["state"],
                    "weather_date": dt,
                    "precipitation_mm": precip[i] if i < len(precip) else None,
                    "temp_max_c": temp_max[i] if i < len(temp_max) else None,
                    "wind_speed_10m_max": wind_max[i] if i < len(wind_max) else None,
                }
            )

    return pd.DataFrame(records)


def generate_dirty_shipments(n_orders: int, start_date: str, end_date: str) -> pd.DataFrame:
    rng = np.random.default_rng(42)

    date_range = pd.date_range(start=start_date, end=end_date, freq="D")
    order_dates = rng.choice(date_range, size=n_orders)
    lead_times = rng.integers(2, 9, size=n_orders)
    promised_dates = pd.to_datetime(order_dates) + pd.to_timedelta(lead_times, unit="D")

    cities_chosen = rng.choice(CITIES, size=n_orders)
    city_names = [c["city"] for c in cities_chosen]
    state_names = [c["state"] for c in cities_chosen]
    carriers = rng.choice(CARRIERS, size=n_orders, p=[0.32, 0.28, 0.22, 0.18])

    order_values = np.round(rng.lognormal(mean=5.2, sigma=0.65, size=n_orders), 2)
    base_freight = 12.0 + (order_values * rng.uniform(0.03, 0.14, size=n_orders))
    shipping_costs = np.round(base_freight, 2)

    delay_offsets = rng.choice(
        [-1, 0, 0, 1, 2, 4, 7],
        size=n_orders,
        p=[0.10, 0.35, 0.20, 0.14, 0.10, 0.07, 0.04],
    )
    actual_dates = promised_dates + pd.to_timedelta(delay_offsets, unit="D")
    raw_status = rng.choice(
        STATUS_VARIANTS,
        size=n_orders,
        p=[0.40, 0.15, 0.15, 0.15, 0.10, 0.05],
    )

    df = pd.DataFrame(
        {
            "order_id": [f"ORD-{100000 + i}" for i in range(n_orders)],
            "order_date": pd.to_datetime(order_dates).strftime("%Y-%m-%d"),
            "promised_delivery_date": promised_dates.strftime("%Y-%m-%d"),
            "actual_delivery_date": actual_dates.strftime("%Y-%m-%d"),
            "city": city_names,
            "state": state_names,
            "carrier_name": carriers,
            "shipping_cost": shipping_costs,
            "order_value": order_values,
            "delivery_status": raw_status,
        }
    )

    open_mask = df["delivery_status"].str.strip().str.lower().isin(["em rota", "cancelado"])
    df.loc[open_mask, "actual_delivery_date"] = None

    duplicates = df.sample(n=45, random_state=42)
    df = pd.concat([df, duplicates], ignore_index=True)

    null_freight_idx = df.sample(n=35, random_state=7).index
    df.loc[null_freight_idx, "shipping_cost"] = None

    bad_date_idx = df.dropna(subset=["actual_delivery_date"]).sample(n=25, random_state=19).index
    df.loc[bad_date_idx, "actual_delivery_date"] = "2026-07-01"

    return df.sample(frac=1.0, random_state=42).reset_index(drop=True)


def main() -> None:
    print("Gerando base bruta de pedidos...")
    df_shipments = generate_dirty_shipments(N_ORDERS, START_DATE, END_DATE)
    shipments_path = RAW_DIR / "shipments_raw.csv"
    df_shipments.to_csv(shipments_path, index=False)
    print(f"Salvo em {shipments_path} ({len(df_shipments)} linhas).")

    print("Consultando API Open-Meteo...")
    df_weather = fetch_weather_open_meteo(CITIES, START_DATE, END_DATE)
    weather_path = RAW_DIR / "weather_raw.csv"
    df_weather.to_csv(weather_path, index=False)
    print(f"Salvo em {weather_path} ({len(df_weather)} linhas).")


if __name__ == "__main__":
    main()