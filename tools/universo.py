"""Arma data/universo_amplio.csv (S&P 500 + S&P 400 + S&P 600 + Nasdaq-100) desde Wikipedia."""
import io
import sys

import pandas as pd
import requests

FUENTES = {
    "sp500": ("https://en.wikipedia.org/wiki/List_of_S%26P_500_companies", "Symbol", "GICS Sector"),
    "sp400": ("https://en.wikipedia.org/wiki/List_of_S%26P_400_companies", "Symbol", "GICS Sector"),
    "sp600": ("https://en.wikipedia.org/wiki/List_of_S%26P_600_companies", "Symbol", "GICS Sector"),
    "ndx": ("https://en.wikipedia.org/wiki/Nasdaq-100", "Ticker", "GICS Sector"),
}
H = {"User-Agent": "Mozilla/5.0 (simulador-trading)"}
filas = []
for indice, (url, col, sec) in FUENTES.items():
    html = requests.get(url, headers=H, timeout=60).text
    for t in pd.read_html(io.StringIO(html)):
        c = next((x for x in (col, "Symbol", "Ticker") if x in t.columns), None)
        if c and len(t) > 90:
            for _, r in t.iterrows():
                filas.append({"ticker": str(r[c]).strip().replace(".", "-"), "indice": indice,
                              "sector": r.get(sec, r.get("GICS Sector", ""))})
            break
    else:
        if indice != "ndx":
            sys.exit(f"No encontré la tabla de {indice}")
        print("Aviso: no encontré la tabla del Nasdaq-100; sigo con el S&P 1500")
df = pd.DataFrame(filas)
df = df.groupby("ticker", as_index=False).agg({"indice": lambda s: "+".join(sorted(set(s))), "sector": "first"})
print(df["indice"].str.split("+").explode().value_counts(), len(df))
df.to_csv("data/universo_amplio.csv", index=False)
