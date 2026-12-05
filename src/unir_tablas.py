"""Une las llegadas a Río (febrero y marzo) con todas las tablas externas.

Pensado para copiarse por bloques en el notebook 02_limpieza_features.ipynb.
Desde un notebook, cambiar BASE por Path("..").

Salida: data/processed/base_rio_carnaval.csv (una fila por país, año y mes).
"""
import unicodedata
from pathlib import Path

import pandas as pd

BASE = Path(".")
RAW, EXT, PROC = BASE / "data/raw", BASE / "data/external", BASE / "data/processed"


def sin_acentos(texto: str) -> str:
    return unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode().lower().strip()


# ---------- 1. Cargar y unificar los CSV de llegadas (dos formatos distintos) ----------
RENOMBRAR = {
    # Formato 2025-2026 (6 columnas)
    "Via_de_acesso": "via", "UF": "uf", "nome_pais_correto": "pais",
    "mes": "mes_nombre", "Chegadas": "chegadas",
    # Formato 2022-2024 (12 columnas)
    "País": "pais", "Via": "via", "Mês": "mes_nombre",
}
COLUMNAS = ["via", "uf", "pais", "mes_nombre", "ano", "chegadas"]

partes = []
for archivo in sorted(RAW.glob("*.csv")):
    d = pd.read_csv(archivo, sep=";", encoding="latin1").rename(columns=RENOMBRAR)
    partes.append(d[COLUMNAS])
llegadas = pd.concat(partes, ignore_index=True)

# ---------- 2. Limpiar categorías inconsistentes entre años ----------
for col in ["via", "uf", "pais", "mes_nombre"]:
    llegadas[col] = llegadas[col].str.strip()
llegadas["via"] = llegadas["via"].replace({"Aéreo": "Aérea", "Marítimo": "Marítima"})  # 2023
MESES = {"janeiro": 1, "fevereiro": 2, "marco": 3, "abril": 4, "maio": 5, "junho": 6, "julho": 7,
         "agosto": 8, "setembro": 9, "outubro": 10, "novembro": 11, "dezembro": 12}
llegadas["mes"] = llegadas["mes_nombre"].map(lambda m: MESES[sin_acentos(m)])  # "março", "Marco", "Março"

# ---------- 3. Filtrar Río de Janeiro, febrero y marzo ----------
rio = llegadas[(llegadas["uf"] == "Rio de Janeiro") & (llegadas["mes"].isin([2, 3]))].copy()

# ---------- 4. Armonizar países entre años ----------
# 2022-2024 solo detallan ~90 países (el resto va en "Outros países..."); 2025-2026 detallan ~200.
# Para comparar años, se conservan los países detallados en TODOS los años y el resto se agrupa.
comunes = set.intersection(*[set(g["pais"]) for _, g in rio.groupby("ano")])
comunes = {p for p in comunes if not p.startswith("Outros")}
rio["pais"] = rio["pais"].where(rio["pais"].isin(comunes), "Outros países")

# ---------- 5. Sumar filas con la misma clave (distintos puntos de entrada) ----------
base = rio.groupby(["pais", "ano", "mes"], as_index=False)["chegadas"].sum()

# ---------- 6. Unir las tablas externas ----------
equiv = pd.read_csv(EXT / "paises_equivalencias.csv", sep=";")
base = base.merge(equiv[["nome_pais_correto", "iso3"]], left_on="pais",
                  right_on="nome_pais_correto", how="left").drop(columns="nome_pais_correto")

atributos = pd.read_csv(EXT / "paises_atributos.csv", sep=";")
idioma = pd.read_csv(EXT / "paises_idioma.csv", sep=";")
visas = pd.read_csv(EXT / "visas_brasil_por_ano.csv", sep=";")
estacion = pd.read_csv(EXT / "estacion_origen_carnaval.csv", sep=";")
fechas = pd.read_csv(EXT / "fechas_carnaval.csv", sep=";")

base = (base
        .merge(atributos[["iso3", "continente", "region", "distancia_rio_km",
                          "hemisferio", "zona_climatica"]], on="iso3", how="left")
        .merge(idioma[["iso3", "idioma_grupo", "idioma_iberico"]], on="iso3", how="left")
        .merge(visas[["iso3", "ano", "visa_requerido"]], on=["iso3", "ano"], how="left")
        .merge(estacion[["iso3", "ano", "estacion_astronomica", "estacion_meteorologica"]],
               on=["iso3", "ano"], how="left")
        .merge(fechas[["ano", "martes_carnaval", "mes_martes"]], on="ano", how="left"))

# Tablas generadas por los scripts (se unen solo si ya existen)
if (EXT / "banco_mundial_por_ano.csv").exists():
    bm = pd.read_csv(EXT / "banco_mundial_por_ano.csv", sep=";")
    base = base.merge(bm[["iso3", "ano_carnaval", "pib_pc_usd", "pib_pc_ppa_usd", "poblacion"]],
                      left_on=["iso3", "ano"], right_on=["iso3", "ano_carnaval"], how="left"
                      ).drop(columns="ano_carnaval")
if (EXT / "clasificacion_ingresos.csv").exists():
    ingresos = pd.read_csv(EXT / "clasificacion_ingresos.csv", sep=";")
    base = base.merge(ingresos[["iso3", "clasificacion_ingresos", "clasificacion_orden"]],
                      on="iso3", how="left")
if (EXT / "clima_rio_carnaval.csv").exists():
    clima = pd.read_csv(EXT / "clima_rio_carnaval.csv", sep=";")
    base = base.merge(clima.drop(columns="martes_carnaval"), on="ano", how="left")

# ---------- 7. Marcar el mes de Carnaval (las dos definiciones) ----------
base["es_mes_carnaval"] = (base["mes"] == base["mes_martes"]).astype(int)

# ---------- 8. Guardar ----------
PROC.mkdir(parents=True, exist_ok=True)
base.to_csv(PROC / "base_rio_carnaval.csv", sep=";", index=False)
print(base.shape)
print(base.isna().sum())
