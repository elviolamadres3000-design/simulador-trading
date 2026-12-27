"""¿Hoy abre la bolsa de Nueva York? Escribe abierto=true/false en $GITHUB_OUTPUT.

Las corridas programadas se saltan feriados y fines de semana; las lanzadas a mano siempre corren.
"""
import datetime as dt
import os
from zoneinfo import ZoneInfo

import exchange_calendars as xcals

hoy = dt.datetime.now(ZoneInfo("America/New_York")).date().isoformat()
abierto = xcals.get_calendar("XNYS").is_session(hoy)
evento = os.environ.get("EVENTO", "schedule")
if evento != "schedule" or os.environ.get("SIEMPRE") == "1":
    abierto = True
print(f"{hoy}: {'mercado abierto' if abierto else 'mercado cerrado, no se actualiza nada'} (evento: {evento})")
with open(os.environ.get("GITHUB_OUTPUT", os.devnull), "a") as f:
    f.write(f"abierto={'true' if abierto else 'false'}\n")
