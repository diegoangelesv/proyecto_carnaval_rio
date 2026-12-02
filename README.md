# proyecto_carnaval_rio

Proyecto integrador de **Fundamentos de Análisis y Preprocesamiento de Datos** (Máster en Big Data & Business Intelligence).

**Tema:** turismo internacional en Río de Janeiro durante el Carnaval: análisis de las llegadas por país de origen y vía de acceso en el mes de Carnaval de varios años.

---

## Índice

1. [Estructura del repositorio](#1-estructura-del-repositorio)
2. [Configuración inicial (solo la primera vez)](#2-configuración-inicial-solo-la-primera-vez)
3. [Rutina de trabajo diaria](#3-rutina-de-trabajo-diaria)
4. [Reglas del equipo](#4-reglas-del-equipo)
5. [Fuentes de datos](#5-fuentes-de-datos)
6. [Reparto de tareas](#6-reparto-de-tareas)
7. [Problemas frecuentes](#7-problemas-frecuentes)

---

## 1. Estructura del repositorio

```
proyecto_carnaval_rio/
├── data/
│   ├── raw/          # CSV originales descargados. NO se modifican nunca.
│   ├── external/     # Datos complementarios (PIB, clima, atributos por país...)
│   └── processed/    # Bases limpias generadas por los notebooks
├── notebooks/        # Un notebook por fase del proyecto
├── src/              # Funciones de Python reutilizables (.py)
├── reports/
│   └── figures/      # Gráficos exportados para el informe y la presentación
├── requirements.txt  # Lista de librerías (con versiones) del proyecto
└── README.md         # Este archivo
```

---

## 2. Configuración inicial (solo la primera vez)

### 2.1 Requisitos previos

| Herramienta | Cómo comprobarla (en la terminal) | Si no la tienes |
|---|---|---|
| Cuenta de GitHub | — | Crearla en [github.com](https://github.com) |
| Git | `git --version` | **Mac:** ejecutar `xcode-select --install`. **Windows:** descargar desde [git-scm.com](https://git-scm.com) |
| Python 3.11 o superior | Mac: `python3 --version` · Windows: `python --version` | Descargar desde [python.org](https://www.python.org/downloads/). **Windows:** marcar la casilla *"Add Python to PATH"* al instalar |
| VS Code | — | Descargar desde [code.visualstudio.com](https://code.visualstudio.com) |
| Extensiones de VS Code | Pestaña *Extensions* (icono de cuadrados) | Instalar **Python** y **Jupyter** (ambas de Microsoft) |

### 2.2 Aceptar la invitación

Revisa tu correo y acepta la invitación a `diegoangelesv/proyecto_carnaval_rio`. Sin ese paso no podrás clonar ni subir cambios.

### 2.3 Decirle a Git quién eres

En la terminal de VS Code (*Terminal → New Terminal*), con **el mismo correo de tu cuenta de GitHub**:

```bash
git config --global user.name "Tu Nombre"
git config --global user.email "tu_correo_de_github@ejemplo.com"
```

> Si el correo no coincide con el de GitHub, tus commits no aparecerán como tuyos.

### 2.4 Clonar el repositorio

1. En VS Code: **Cmd + Shift + P** (Mac) o **Ctrl + Shift + P** (Windows).
2. Escribe **`Git: Clone`** y pulsa Enter.
3. Pega esta URL:
   ```
   https://github.com/diegoangelesv/proyecto_carnaval_rio.git
   ```
4. Elige la carpeta donde guardarlo (por ejemplo, *Documentos/Master*).
5. Si te pide iniciar sesión en GitHub, acepta y pulsa **Authorize** en el navegador.
6. Cuando pregunte *"Would you like to open the cloned repository?"*, pulsa **Open**.
7. Si aparece la franja **Restricted Mode**, pulsa **Manage → Trust**.

### 2.5 Crear tu entorno virtual

El entorno **no está en GitHub**: cada uno crea el suyo con la misma lista de librerías (`requirements.txt`). En la terminal de VS Code, dentro de la carpeta del proyecto:

**Mac**
```bash
python3 -m venv .venv --prompt carnaval_rio
source .venv/bin/activate
pip install -r requirements.txt
```

**Windows**
```bash
python -m venv .venv --prompt carnaval_rio
.venv\Scripts\activate
pip install -r requirements.txt
```

✅ Funcionó si al principio de la línea de la terminal aparece **`(carnaval_rio)`**.

> **Windows:** si al activar aparece un error de *"execution policy"*, ejecuta una vez
> `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, responde `S` (o `Y`) y vuelve a activar.

### 2.6 Conectar los notebooks al entorno

Al abrir cualquier archivo `.ipynb`, pulsa **Select Kernel** (arriba a la derecha) → **Python Environments** → elige **`.venv`**.

### 2.7 Comprobación final

```bash
git status
```

Debe decir `nothing to commit, working tree clean` y **no** debe aparecer `.venv`.

---

## 3. Rutina de trabajo diaria

```bash
# 1. Activar el entorno (si no ves "(carnaval_rio)" en la terminal)
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 2. ANTES de empezar: bajar los cambios de los demás
git pull

# 3. ... trabajar en tu notebook ...

# 4. AL TERMINAR: guardar y subir tus cambios
git add .
git commit -m "Describe brevemente lo que hiciste"
git push
```

**Buenos mensajes de commit:** `"Limpieza de nulos en notebook 02"`, `"Añadir CSV de 2024"`.
**Malos mensajes:** `"cambios"`, `"asdf"`, `"final final v2"`.

---

## 4. Reglas del equipo

1. **Nunca abrir ni guardar los CSV de `data/raw/` con Excel.** Excel rompe los acentos y el separador `;`. Para mirarlos, usar pandas o la vista previa de VS Code.
2. **Los archivos de `data/raw/` no se modifican.** Toda limpieza se hace en Python y se guarda en `data/processed/`.
3. **Cada persona trabaja en su propio notebook.** Dos personas editando el mismo `.ipynb` a la vez generan conflictos difíciles de resolver.
4. **Siempre `git pull` antes de empezar.**
5. **Si instalas una librería nueva**, actualiza la lista y avisa al equipo:
   ```bash
   pip install nombre_libreria
   pip freeze > requirements.txt
   git add requirements.txt
   git commit -m "Añadir nombre_libreria"
   git push
   ```
   Los demás, después de `git pull`, ejecutan `pip install -r requirements.txt`.
6. **No subir la carpeta `.venv`** (el `.gitignore` ya lo evita; si `git status` la muestra, avisar).

---

## 5. Fuentes de datos

| Archivo | Fuente | Enlace | Fecha de descarga | Descargado por |
|---|---|---|---|---|
| `base_chegadas_2026_acum_08_agosto.csv` | Ministério do Turismo — Chegadas de Turistas Internacionais | [dados.turismo.gov.br](https://dados.turismo.gov.br/dataset/chegada-de-turistas-internacionais) | | |
| *(CSV de otros años)* | Ministério do Turismo | ídem | | |
| PIB per cápita y población | Banco Mundial (WDI) | [data.worldbank.org](https://data.worldbank.org) | | |
| Lluvia y temperatura en Río | Sistema Alerta Rio / INMET | [sistema-alerta-rio.com.br](https://www.sistema-alerta-rio.com.br) | | |
| Ocupación hotelera en Carnaval | HotéisRIO (prensa) | — | | |

**Estructura del CSV de llegadas** (separador `;`):
`Via_de_acesso ; UF ; nome_pais_correto ; mes ; ano ; Chegadas`
— el mes viene como texto en portugués ("Fevereiro") y solo aparecen combinaciones con llegadas > 0.

---

## 6. Reparto de tareas

| Fase | Notebook | Responsable | Estado |
|---|---|---|---|
| Descarga de datos y documentación de fuentes | — | | ⬜ |
| Carga, unificación y calidad del dato | `01_carga_calidad.ipynb` | | ⬜ |
| Limpieza y feature engineering | `02_limpieza_features.ipynb` | | ⬜ |
| EDA univariante | `03_eda_univariante.ipynb` | | ⬜ |
| EDA bivariante y multivariante | `04_eda_bivariante.ipynb` | | ⬜ |
| Contraste de hipótesis | `05_hipotesis.ipynb` | | ⬜ |
| Informe técnico (PDF) | — | | ⬜ |
| Presentación (8 diapositivas) | — | | ⬜ |

Estados: ⬜ pendiente · 🟨 en curso · ✅ terminado

---

## 7. Problemas frecuentes

| Problema | Solución |
|---|---|
| `python3: command not found` (Mac) | Instalar Python desde python.org o ejecutar `xcode-select --install` |
| `python` no se reconoce (Windows) | Reinstalar Python marcando *"Add Python to PATH"* |
| No aparece `(carnaval_rio)` en la terminal | Activar el entorno (ver sección 3) |
| `ModuleNotFoundError: No module named 'pandas'` | El notebook no usa el entorno: **Select Kernel → `.venv`** |
| `git push` rechazado (*"rejected… fetch first"*) | Alguien subió cambios antes: ejecutar `git pull` y después `git push` |
| Conflicto al hacer `git pull` en un notebook | No tocar nada y avisar al equipo antes de seguir |
| `.venv` aparece en `git status` | No hacer commit; avisar para revisar el `.gitignore` |
