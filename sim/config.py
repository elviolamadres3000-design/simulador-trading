"""Configuración general del simulador."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
STATE_DIR = ROOT / "state"
REPORTS_DIR = ROOT / "reports"
PARAMS_FILE = ROOT / "params.json"

CAPITAL_INICIAL = 100_000.0     # US$ por estrategia (temporada 2 desde el 28-dic-2026; la 1 fue con 10k)
COSTO_TRANSACCION = 0.0005      # 5 bps por lado si no hay volumen; con volumen, según liquidez (engine.TRAMOS_COSTO)
HISTORIA_AÑOS = 11               # años de precios para backtest
BENCHMARK = "SPY"

# S&P 100 (composición aproximada a 2026; sesgo de supervivencia: usa la lista actual)
UNIVERSO = """
AAPL ABBV ABT ACN ADBE AIG AMD AMGN AMT AMZN AVGO AXP BA BAC BK BKNG BLK BMY BRK-B C
CAT CHTR CL CMCSA COF COP COST CRM CSCO CVS CVX DE DHR DIS DUK EMR F FDX GD GE
GILD GM GOOGL GS HD HON IBM INTC INTU ISRG JNJ JPM KHC KO LIN LLY LMT LOW MA MCD
MDLZ MDT MET META MMM MO MRK MS MSFT NEE NFLX NKE NOW NVDA ORCL PEP PFE PG PLTR PM
PYPL QCOM RTX SBUX SCHW SO SPG T TGT TMO TMUS TSLA TXN UBER UNH UNP UPS USB V VZ
WFC WMT XOM
""".split()

# Universo amplio para Minervini (S&P 500 + 400 + 600), lo arma tools/universo.py
_AMPLIO = DATA_DIR / "universo_amplio.csv"
UNIVERSO_AMPLIO = (sorted(set(__import__("pandas").read_csv(_AMPLIO)["ticker"].dropna()) | set(UNIVERSO))
                   if _AMPLIO.exists() else list(UNIVERSO))

# Parámetros por defecto (el optimizador los sobrescribe en params.json)
PARAMS_DEFAULT = {
    "minervini": {"rs_min": 90, "estrechez": 0.08, "prof_max": 0.35, "precio_min": 10, "liquidez_min": 5e6,
                  "eps_min": 0.20, "fund_min": 2, "vol_ruptura": 1.2, "max_persecucion": 0.05,
                  "stop_loss": 0.07, "objetivo": 0.0, "salida_ma": 50, "dias_sin_avance": 15,
                  "regimen": "sma200", "max_posiciones": 4,
                  "trailing": 0.0, "fund_modo": "pit", "venta_parcial": 0.20, "progresivo": True, "caja_spy": True},
    "fundamental": {"top_n": 15, "peso_value": 0.5, "rebalanceo_dias": 21,
                    "max_sector": 1.0, "pesos_vol": 0.0, "banda": 0.0, "universo": 100, "vol_objetivo": 0.0},
    "claude": {"lookback_mom": 252, "skip_mom": 21, "lookback_vol": 63, "top_n": 15,
               "peso_mom": 0.5, "peso_lowvol": 0.25, "peso_calidad": 0.25,
               "filtro_regimen": True, "sma_regimen": 200, "rebalanceo_dias": 21,
               "max_sector": 1.0, "pesos_vol": 0.0, "banda": 0.0, "universo": 100, "vol_objetivo": 0.0},
    "hqdb": {"max_posiciones": 10, "universo": 50, "moat_min": 70, "caida_min": 0.20, "caja_spy": False},
    "canasta": {"universo": 50},
    "qqq": {},
    "benchmark": {},
}
