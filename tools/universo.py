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
# Russell 3000 / 2000 desde los holdings oficiales de iShares (IWV / IWM)
ISHARES = {
    "r3000": "https://www.ishares.com/us/products/239714/ishares-russell-3000-etf/1467271812596.ajax?fileType=csv&fileName=IWV_holdings&dataType=fund",
    "r2000": "https://www.ishares.com/us/products/239710/ishares-russell-2000-etf/1467271812596.ajax?fileType=csv&fileName=IWM_holdings&dataType=fund",
}
for indice, url in ISHARES.items():
    try:
        txt = requests.get(url, headers=H, timeout=60).text
        ini = txt.index("Ticker,")
        t = pd.read_csv(io.StringIO(txt[ini:]), on_bad_lines="skip")
        t = t[(t.get("Asset Class") == "Equity") & t["Ticker"].astype(str).str.match(r"^[A-Z][A-Z0-9.]{0,5}$")]
        for _, r in t.iterrows():
            filas.append({"ticker": str(r["Ticker"]).strip().replace(".", "-"), "indice": indice,
                          "sector": r.get("Sector", "")})
        print(indice, len(t))
    except Exception as e:  # noqa: BLE001
        print(f"Aviso: no pude leer {indice}: {e}")
# Todas las acciones de EE.UU. (screener de Nasdaq): small caps con capitalización >= US$300M y precio >= US$5
try:
    js = requests.get("https://api.nasdaq.com/api/screener/stocks?tableonly=true&limit=25&offset=0&download=true",
                      headers={**H, "Accept": "application/json"}, timeout=60).json()
    t = pd.DataFrame(js["data"]["rows"])
    t["cap"] = pd.to_numeric(t["marketCap"], errors="coerce")
    t["px"] = pd.to_numeric(t["lastsale"].astype(str).str.replace("$", "", regex=False), errors="coerce")
    t = t[(t["cap"] >= 3e8) & (t["px"] >= 5) & t["symbol"].astype(str).str.match(r"^[A-Z]{1,5}$")]
    for _, r in t.iterrows():
        filas.append({"ticker": r["symbol"], "indice": "usa_cap300m", "sector": r.get("sector", "")})
    print("usa_cap300m", len(t))
except Exception as e:  # noqa: BLE001
    print(f"Aviso: no pude leer el screener de Nasdaq: {e}")
df = pd.DataFrame(filas)
df = df.groupby("ticker", as_index=False).agg({"indice": lambda s: "+".join(sorted(set(s))), "sector": "first"})
print(df["indice"].str.split("+").explode().value_counts(), len(df))
df.to_csv("data/universo_amplio.csv", index=False)
