"""Descarga el clima de Río de Janeiro en la temporada de Carnaval (2015-2026).

Fuente: Open-Meteo Historical Weather API (reanálisis ERA5 / ERA5-Land del
Copernicus Climate Change Service, ECMWF). Gratuita y sin clave.
https://open-meteo.com/en/docs/historical-weather-api

Uso (con el entorno del proyecto activado, desde la carpeta del repositorio):
    python src/descargar_clima_rio.py

Salida: data/external/clima_rio_carnaval.csv (separador ';')
"""
import json
import urllib.request
from datetime import date, timedelta
from pathlib import Path

import pandas as pd
from dateutil.easter import easter

LAT, LON = -22.9068, -43.1729          # Centro de Río de Janeiro
ANOS = range(2015, 2027)
SALIDA = Path("data/external/clima_rio_carnaval.csv")

URL = ("https://archive-api.open-meteo.com/v1/archive"
       f"?latitude={LAT}&longitude={LON}"
       "&start_date={inicio}&end_date={fin}"
       "&daily=temperature_2m_mean,temperature_2m_max,precipitation_sum"
       "&timezone=America%2FSao_Paulo")


def descargar(inicio: date, fin: date) -> pd.DataFrame:
    """Datos diarios entre dos fechas (incluidas)."""
    with urllib.request.urlopen(URL.format(inicio=inicio, fin=fin), timeout=60) as r:
        datos = json.load(r)["daily"]
    df = pd.DataFrame(datos)
    df["time"] = pd.to_datetime(df["time"])
    return df


def resumen(df: pd.DataFrame, desde: date, hasta: date, sufijo: str) -> dict:
    """Temperatura media, máxima media, lluvia total y días con lluvia (>= 1 mm)."""
    t = df[(df["time"] >= pd.Timestamp(desde)) & (df["time"] <= pd.Timestamp(hasta))]
    return {
        f"temp_media_{sufijo}_c": round(t["temperature_2m_mean"].mean(), 1),
        f"temp_max_media_{sufijo}_c": round(t["temperature_2m_max"].mean(), 1),
        f"lluvia_total_{sufijo}_mm": round(t["precipitation_sum"].sum(), 1),
        f"dias_lluvia_{sufijo}": int((t["precipitation_sum"] >= 1).sum()),
        f"dias_con_dato_{sufijo}": int(t["precipitation_sum"].notna().sum()),
    }


def main():
    filas = []
    for ano in ANOS:
        martes = easter(ano) - timedelta(days=47)          # martes de Carnaval
        sabado, miercoles = martes - timedelta(days=3), martes + timedelta(days=1)
        df = descargar(date(ano, 2, 1), date(ano, 3, 31))
        fila = {"ano": ano, "martes_carnaval": martes.isoformat()}
        fila.update(resumen(df, date(ano, 2, 1), date(ano, 2, 28 + (ano % 4 == 0)), "feb"))
        fila.update(resumen(df, date(ano, 3, 1), date(ano, 3, 31), "mar"))
        fila.update(resumen(df, sabado, miercoles, "semana_carnaval"))
        filas.append(fila)
        print(f"{ano}: listo")
    out = pd.DataFrame(filas)
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(SALIDA, sep=";", index=False)
    print(f"\nGuardado en {SALIDA}")
    print(out[["ano", "temp_media_feb_c", "lluvia_total_feb_mm",
               "lluvia_total_semana_carnaval_mm"]].to_string(index=False))


if __name__ == "__main__":
    main()
