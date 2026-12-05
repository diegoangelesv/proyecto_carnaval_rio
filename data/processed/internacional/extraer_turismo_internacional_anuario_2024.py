from pathlib import Path
import pandas as pd

archivo_excel = Path("../data/raw/Anuário do Turismo Carioca 2024 – dados extraídos.xlsx")
carpeta_salida = Path("../data/processed/internacional")
carpeta_salida.mkdir(parents=True, exist_ok=True)

hojas_objetivo = {
    "G01 Panorama": "panorama_2023_2024.csv",
    "G02 Intern. por mês": "internacional_mensual_2024.csv",
    "T01 Intern. por origem": "internacional_origen_mensual_2024.csv",
    "T02 Intern. comparação": "internacional_origen_comparacion_2023_2024.csv",
    "T03 Intern. permanência": "internacional_permanencia_2024.csv",
    "T10 Atrativos internac.": "atractivos_internacional_mensual_2024.csv",
    "T13 Ocupação hoteleira": "ocupacion_hotelera_region_2024.csv",
}

for hoja, nombre_csv in hojas_objetivo.items():
    df = pd.read_excel(archivo_excel, sheet_name=hoja, skiprows=5)
    
    # Limpiar espacios en nombres de columnas
    df.columns = [str(c).strip() for c in df.columns]
    
    # Eliminar filas de totales o promedios agregados
    for col in ["Segmento", "Mês", "Origem", "Permanência", "Região"]:
        if col in df.columns:
            df = df[~df[col].astype(str).str.upper().isin(["TOTAL", "MÉDIA"])]
    
    # Guardar archivo limpio sin tocar el original
    ruta_csv = carpeta_salida / nombre_csv
    df.to_csv(ruta_csv, index=False, encoding="utf-8")
    print(f"Exportado: {ruta_csv} ({df.shape[0]} filas, {df.shape[1]} columnas)")