"""Descarga PIB per cápita, población y clasificación por ingresos del Banco Mundial.

Fuente: API de World Development Indicators (WDI) del Banco Mundial. Gratuita y sin clave.
https://datahelpdesk.worldbank.org/knowledgebase/articles/889392

Uso (con el entorno del proyecto activado, desde la carpeta del repositorio):
    python src/descargar_banco_mundial.py

Salidas (separador ';'):
    data/external/banco_mundial_por_ano.csv     iso3 x año: PIB per cápita y población
    data/external/clasificacion_ingresos.csv    iso3: grupo de ingresos actual
"""
import json
import urllib.request
from pathlib import Path

import pandas as pd

ANO_INICIO, ANO_FIN = 2014, 2025       # datos del año anterior a cada Carnaval 2015-2026
SALIDA = Path("data/external")
INDICADORES = {
    "NY.GDP.PCAP.CD": "pib_pc_usd",          # PIB per cápita, US$ corrientes
    "NY.GDP.PCAP.PP.CD": "pib_pc_ppa_usd",   # PIB per cápita, PPA, $ internacionales corrientes
    "SP.POP.TOTL": "poblacion",              # Población total
}
GRUPOS = {"HIC": "Ingreso alto", "UMC": "Ingreso medio-alto",
          "LMC": "Ingreso medio-bajo", "LIC": "Ingreso bajo"}
ORDEN = {"Ingreso bajo": 1, "Ingreso medio-bajo": 2, "Ingreso medio-alto": 3, "Ingreso alto": 4}


def api(url: str):
    with urllib.request.urlopen(url, timeout=120) as r:
        return json.load(r)


def descargar_indicador(codigo: str) -> pd.DataFrame:
    url = (f"https://api.worldbank.org/v2/country/all/indicator/{codigo}"
           f"?date={ANO_INICIO}:{ANO_FIN}&format=json&per_page=20000")
    meta, filas = api(url)
    return pd.DataFrame({
        "iso3": [f["countryiso3code"] for f in filas],
        "ano_dato": [int(f["date"]) for f in filas],
        INDICADORES[codigo]: [f["value"] for f in filas],
    })


def descargar_paises() -> pd.DataFrame:
    meta, filas = api("https://api.worldbank.org/v2/country?format=json&per_page=400")
    filas = [f for f in filas if f["region"]["value"] != "Aggregates"]   # quita regiones y grupos
    df = pd.DataFrame({
        "iso3": [f["id"] for f in filas],
        "nombre_bm": [f["name"] for f in filas],
        "codigo_ingresos": [f["incomeLevel"]["id"] for f in filas],
    })
    df["clasificacion_ingresos"] = df["codigo_ingresos"].map(GRUPOS)
    df["clasificacion_orden"] = df["clasificacion_ingresos"].map(ORDEN)
    return df


def main():
    SALIDA.mkdir(parents=True, exist_ok=True)
    paises = descargar_paises()
    datos = None
    for codigo in INDICADORES:
        df = descargar_indicador(codigo)
        datos = df if datos is None else datos.merge(df, on=["iso3", "ano_dato"], how="outer")
        print(f"{codigo}: {df.iloc[:, 2].notna().sum()} valores")
    datos = datos[datos["iso3"].isin(paises["iso3"])]                # solo países, no agregados
    datos["ano_carnaval"] = datos["ano_dato"] + 1                    # dato del año anterior al Carnaval
    datos = datos.sort_values(["iso3", "ano_dato"])
    datos.to_csv(SALIDA / "banco_mundial_por_ano.csv", sep=";", index=False)
    paises.to_csv(SALIDA / "clasificacion_ingresos.csv", sep=";", index=False)
    print(f"\nGuardado: {len(datos)} filas en banco_mundial_por_ano.csv, "
          f"{len(paises)} países en clasificacion_ingresos.csv")
    print(datos.isna().sum())


if __name__ == "__main__":
    main()
