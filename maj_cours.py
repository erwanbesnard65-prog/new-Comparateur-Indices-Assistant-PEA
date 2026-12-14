"""Télécharge les cours réels (Yahoo Finance) et écrit data.json, en points hebdomadaires."""
import json
import os
from datetime import datetime, timezone

import yfinance as yf

SYMBOLS = {
    "DCAM": "DCAM.PA",
    "PSP5": "PSP5.PA",
    "PUST": "PUST.PA",
    "ETZ": "ETZ.PA",
    "PAEEM": "PAEEM.PA",
    "SP500": "^GSPC",
    "NDX": "^NDX",
    "GOLD": "GC=F",
    "SILVER": "SI=F",
    "EURUSD": "EURUSD=X",
}


def weekly(closes):
    """Garde la dernière clôture de chaque semaine."""
    weeks = {}
    for date, value in closes.items():
        if value == value and value > 0:  # écarte les valeurs vides
            weeks[tuple(date.isocalendar())[:2]] = [date.strftime("%Y-%m-%d"), round(float(value), 4)]
    return list(weeks.values())


def main():
    try:
        with open("data.json", encoding="utf-8") as f:
            old = json.load(f)
    except (OSError, ValueError):
        old = {"series": {}}

    series, errors = {}, []
    for key, symbol in SYMBOLS.items():
        try:
            history = yf.Ticker(symbol).history(start="2000-01-01", auto_adjust=False)
            points = weekly(history["Close"])
            if not points:
                raise ValueError("aucune donnée")
            series[key] = points
        except Exception as error:  # un symbole en échec ne bloque pas les autres
            print(f"{key} ({symbol}) : {error}")
            errors.append(key)
            if key in old["series"]:
                series[key] = old["series"][key]

    if len(errors) == len(SYMBOLS):
        raise SystemExit("Aucun cours téléchargé : data.json laissé tel quel.")

    result = {"updated": datetime.now(timezone.utc).isoformat(), "errors": errors, "series": series}
    with open("data.json.tmp", "w", encoding="utf-8") as f:
        json.dump(result, f, separators=(",", ":"))
    os.replace("data.json.tmp", "data.json")


if __name__ == "__main__":
    main()
