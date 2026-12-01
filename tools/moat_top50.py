"""Métricas del MOAT cuantitativo (plantilla) para las 50 empresas más grandes del mundo, con estados anuales de Yahoo.
Salida: reports/moat_top50.csv"""
import time

import numpy as np
import pandas as pd
import yfinance as yf

TOP50 = [  # companiesmarketcap.com, 2026-12-01 (rank, nombre, ticker Yahoo, país)
    (1, "Apple", "AAPL", "EE.UU."), (2, "NVIDIA", "NVDA", "EE.UU."), (3, "Microsoft", "MSFT", "EE.UU."),
    (4, "Alphabet", "GOOGL", "EE.UU."), (5, "Amazon", "AMZN", "EE.UU."), (6, "TSMC", "TSM", "Taiwán"),
    (7, "SpaceX", "SPCX", "EE.UU."), (8, "Saudi Aramco", "2222.SR", "Arabia Saudita"), (9, "Tesla", "TSLA", "EE.UU."),
    (10, "Meta Platforms", "META", "EE.UU."), (11, "Broadcom", "AVGO", "EE.UU."), (12, "Anthropic", "ANT", "EE.UU."),
    (13, "Eli Lilly", "LLY", "EE.UU."), (14, "Berkshire Hathaway", "BRK-B", "EE.UU."), (15, "Walmart", "WMT", "EE.UU."),
    (16, "Samsung", "005930.KS", "Corea del Sur"), (17, "JPMorgan Chase", "JPM", "EE.UU."), (18, "Visa", "V", "EE.UU."),
    (19, "Micron", "MU", "EE.UU."), (20, "AMD", "AMD", "EE.UU."), (21, "SK Hynix", "000660.KS", "Corea del Sur"),
    (22, "Exxon Mobil", "XOM", "EE.UU."), (23, "Johnson & Johnson", "JNJ", "EE.UU."), (24, "Mastercard", "MA", "EE.UU."),
    (25, "AbbVie", "ABBV", "EE.UU."), (26, "ASML", "ASML", "Países Bajos"),
    (27, "China Construction Bank", "601939.SS", "China"), (28, "Costco", "COST", "EE.UU."),
    (29, "CXMT", "688825.SS", "China"), (30, "Chevron", "CVX", "EE.UU."), (31, "Coca-Cola", "KO", "EE.UU."),
    (32, "Tencent", "0700.HK", "China"), (33, "Palantir", "PLTR", "EE.UU."),
    (34, "Agricultural Bank of China", "601288.SS", "China"), (35, "Procter & Gamble", "PG", "EE.UU."),
    (36, "Roche", "ROG.SW", "Suiza"), (37, "Cisco", "CSCO", "EE.UU."), (38, "ICBC", "1398.HK", "China"),
    (39, "Home Depot", "HD", "EE.UU."), (40, "Merck", "MRK", "EE.UU."), (41, "Bank of China", "601988.SS", "China"),
    (42, "Oracle", "ORCL", "EE.UU."), (43, "GE Aerospace", "GE", "EE.UU."), (44, "Bank of America", "BAC", "EE.UU."),
    (45, "Palo Alto Networks", "PANW", "EE.UU."), (46, "UnitedHealth", "UNH", "EE.UU."), (47, "Intel", "INTC", "EE.UU."),
    (48, "Philip Morris", "PM", "EE.UU."), (49, "Novartis", "NVS", "Suiza"), (50, "AstraZeneca", "AZN", "Reino Unido"),
]
BANCOS = {"JPM", "BAC", "601939.SS", "601288.SS", "1398.HK", "601988.SS", "BRK-B"}


def fila(df, *nombres):
    for n in nombres:
        if df is not None and n in df.index:
            return df.loc[n].sort_index()     # columnas = fechas de cierre fiscal
    return pd.Series(dtype=float)


def resiliencia_meses(px: pd.Series) -> float:
    """Meses que tardó en volver a su máximo previo tras su última caída >= 20% ya recuperada (0 si no tuvo)."""
    px = px.dropna()
    if len(px) < 60:
        return np.nan
    pico, t_pico, en_caida, ult = px.iloc[0], px.index[0], False, 0.0
    for t, v in px.items():
        if v >= pico:
            if en_caida:
                ult = (t - t_pico).days / 30.4
                en_caida = False
            pico, t_pico = v, t
        elif v <= 0.8 * pico:
            en_caida = True
    return ult


filas = []
for rank, nombre, tk, pais in TOP50:
    r = {"rank": rank, "empresa": nombre, "ticker": tk, "pais": pais, "banco": tk in BANCOS}
    try:
        t = yf.Ticker(tk)
        inc, bal, cf = t.income_stmt, t.balance_sheet, t.cashflow
        ni = fila(inc, "Net Income", "Net Income Common Stockholders")
        rev = fila(inc, "Total Revenue", "Operating Revenue")
        eq = fila(bal, "Stockholders Equity", "Common Stock Equity")
        ltd = fila(bal, "Long Term Debt", "Long Term Debt And Capital Lease Obligation")
        fcf = fila(cf, "Free Cash Flow")
        sh = fila(bal, "Ordinary Shares Number", "Share Issued")
        n = min(3, len(ni.dropna()))
        roe = (ni / eq).dropna().iloc[-3:]
        mg = (ni / rev).dropna().iloc[-3:]
        r["anios_datos"] = int(len(ni.dropna()))
        r["roe_prom"] = roe.mean() if len(roe) else np.nan
        r["roe_min"] = roe.min() if len(roe) else np.nan
        r["margen_prom"] = mg.mean() if len(mg) else np.nan
        r["margen_desv_pp"] = mg.std(ddof=0) * 100 if len(mg) >= 2 else np.nan
        rv = rev.dropna()
        r["anios_ventas_suben"] = int((rv.diff().iloc[-3:] > 0).sum()) if len(rv) >= 2 else np.nan
        f3, n3 = fcf.dropna().iloc[-3:].sum(), ni.dropna().iloc[-3:].sum()
        r["fcf_utilidad"] = f3 / n3 if n3 > 0 and len(fcf.dropna()) else np.nan
        r["deuda_patrimonio"] = (ltd.dropna().iloc[-1] / eq.dropna().iloc[-1]
                                 if len(ltd.dropna()) and len(eq.dropna()) else (0.0 if len(eq.dropna()) else np.nan))
        s = sh.dropna()
        r["crec_acciones"] = ((s.iloc[-1] / s.iloc[0]) ** (1 / max(1, len(s) - 1)) - 1) if len(s) >= 2 else np.nan
        px = t.history(period="10y", interval="1wk", auto_adjust=True)["Close"]
        r["meses_recuperacion"] = resiliencia_meses(px)
        r["historia_anios"] = round(len(px) / 52, 1)
        info = t.info or {}
        r["moneda"] = info.get("financialCurrency")
        r["per"] = info.get("trailingPE")
    except Exception as e:  # noqa: BLE001
        r["error"] = str(e)[:120]
    print(tk, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items() if k not in ("empresa",)}, flush=True)
    filas.append(r)
    time.sleep(1.5)
pd.DataFrame(filas).to_csv("reports/moat_top50.csv", index=False, float_format="%.4f")
