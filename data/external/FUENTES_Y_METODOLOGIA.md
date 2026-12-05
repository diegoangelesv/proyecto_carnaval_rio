# Fuentes y metodología de las tablas externas

Proyecto Carnaval Río · carpeta `data/external/` · preparado el 3 de diciembre de 2026.

Todas las tablas usan separador `;` y codificación UTF-8. La columna de unión entre tablas es **`iso3`** (código ISO 3166-1 alfa-3 del país) y, cuando la tabla es por año, **`iso3` + `ano`**.

| Archivo | Una fila por… | Filas | Se une por |
|---|---|---|---|
| `paises_equivalencias.csv` | nombre de país del CSV de llegadas (2022–2026) | 209 | `nome_pais_correto` → `iso3` |
| `paises_atributos.csv` | país | 202 | `iso3` |
| `distancia` (columna de `paises_atributos.csv`) | país | — | `iso3` |
| `visas_brasil_por_ano.csv` | país y año (2015–2026) | 2.424 | `iso3` + `ano` |
| `estacion_origen_carnaval.csv` | país y año (2015–2026) | 2.424 | `iso3` + `ano` |
| `fechas_carnaval.csv` | año | 12 | `ano` |
| `clima_rio_carnaval.csv` (se genera con el script) | año | 12 | `ano` |
| `paises_idioma.csv` | país | 202 | `iso3` |
| `banco_mundial_por_ano.csv` (se genera con el script) | país y año del dato (2014–2025) | ~2.600 | `iso3` + `ano_carnaval` |
| `clasificacion_ingresos.csv` (se genera con el script) | país | ~217 | `iso3` |

---

## 1. Equivalencias de países (`paises_equivalencias.csv`)

**Para qué sirve:** el CSV del Ministério do Turismo nombra los países en portugués (`Alemanha`, `República da Coreia`) y las demás fuentes usan códigos ISO3. Esta tabla traduce cada nombre a su código para poder hacer los `merge`.

**Fuente de los nombres:** columnas de país de los CSV de llegadas de 2022 a 2026 del portal de datos abiertos del Ministério do Turismo ([dados.turismo.gov.br](https://dados.turismo.gov.br/dataset/chegada-de-turistas-internacionais)): `País` en 2022–2024 y `nome_pais_correto` en 2025–2026.

**Metodología:**
1. Cada nombre se compara con la traducción oficial al portugués de Brasil de la norma ISO 3166-1, incluida en la librería de Python `pycountry` (catálogo iso-codes de Debian).
2. Los nombres que no coinciden con la traducción estándar se asignaron a mano (por ejemplo, `Holanda` → `NLD`, `China, Hong Kong` → `HKG`, `Mianma` → `MMR`, `República do Kosovo` → `XKX`).
3. `Antilhas Holandesas` (territorio disuelto en 2010) recibe el código histórico `ANT`; `Guiana Francesa` (`GUF`) y `Curaçao` (`CUW`) siguen, para el visado, el régimen de Francia y Países Bajos. `Países não especificados` y las categorías `Outros países…` quedan sin código porque agrupan varios países.

**Comprobación:** con los cinco CSV de 2022–2026 del repositorio, todos los nombres de país tienen equivalencia salvo las categorías residuales. Si se añaden años anteriores, revisar con `indicator=True` los nombres que queden sin `iso3`.

---

## 2. Atributos de cada país y distancia a Río (`paises_atributos.csv`)

| Columna | Qué es | Fuente / método |
|---|---|---|
| `continente`, `region` | Continente; América se divide en *del Sur* y *del Norte y Central* | Código de continente de GeoNames (librería `geonamescache`) |
| `capital`, `lat_capital`, `lon_capital` | Capital y sus coordenadas | GeoNames (`geonamescache`); Kosovo y Antillas Neerlandesas, coordenadas de Pristina y Willemstad |
| `distancia_rio_km` | Distancia en línea recta de la capital al centro de Río (−22,9068; −43,1729) | **Fórmula del haversine** (distancia sobre la esfera terrestre, radio 6.371 km) |
| `hemisferio` | Norte o Sur según la latitud de la capital | Signo de `lat_capital` |
| `zona_climatica` | Tropical (\|latitud\| < 23,44°), Templada o Polar | Trópicos de Cáncer y Capricornio |

**Fórmula de la distancia (haversine):**

d = 2 · R · arcsin( √[ sin²(Δφ/2) + cos φ₁ · cos φ₂ · sin²(Δλ/2) ] )

donde φ son las latitudes, λ las longitudes (en radianes) y R = 6.371 km.

**Limitaciones:**
- Es la distancia **en línea recta entre capitales**, no la distancia de vuelo real ni la de la ciudad de donde sale cada turista. En países grandes (Estados Unidos, Rusia, China) la diferencia puede ser de miles de kilómetros.
- El hemisferio se toma de la capital. Para países que cruzan el ecuador (por ejemplo, Ecuador o Indonesia) la etiqueta es aproximada.

---

## 3. Visado de turista exigido por Brasil, por país y año (`visas_brasil_por_ano.csv`)

**Variable:** `visa_requerido` = **1** si Brasil exigía visado de turista (*visto de visita*, VIVIS) a los portadores de pasaporte común de ese país **el martes de Carnaval de ese año**; **0** si estaban exentos; vacío si no se pudo verificar.

**Fuentes oficiales:** el *Quadro Geral de Regime de Vistos para a Entrada de Estrangeiros no Brasil* (QGRV) del Ministerio de Relaciones Exteriores (Itamaraty), en cuatro versiones, y los decretos de cada cambio:

| Documento | Fecha | Enlace |
|---|---|---|
| QGRV | 02/08/2018 | [international.ufes.br](https://international.ufes.br/sites/internacional.ufes.br/files/field/anexo/qgrv-simples-port-ago02.pdf) |
| QGRV | 14/01/2020 | [gov.br/pf](https://www.gov.br/pf/pt-br/assuntos/imigracao/prorrogar-estada-no-brasil/qgrv-simples-port-140120.pdf) |
| QGRV | 04/06/2024 | [gabcmt.eb.mil.br](https://www2.gabcmt.eb.mil.br/a1/images/artigos/Coletanea%201/QGRV_simples_Atualizado%20em%20%204%20JUN%2024.pdf) |
| QGRV | 08/04/2025 | [cop30.br](https://cop30.br/pt-br/servicos-da-cop30/visto/2025-04_quadrogeral-regime-de-vistos_pt.pdf/@@download/file) |
| Decreto 9.731/2019 (exención a EE. UU., Canadá, Australia y Japón, vigente desde el 17/06/2019) | 16/03/2019 | [legis.senado.leg.br](https://legis.senado.leg.br/norma/30856501/publicacao/30856512) |
| Fin de la exención para EE. UU., Canadá y Australia (10/04/2025) | 10/04/2025 | [Agência Brasil](https://agenciabrasil.ebc.com.br/geral/noticia/2025-04/brasil-comeca-exigir-visto-para-eua-canada-e-australia-nesta-quinta) |
| Acuerdo Brasil–Catar (exención publicada el 14/01/2020) | 14/01/2020 | [Agência Brasil](https://agenciabrasil.ebc.com.br/en/internacional/noticia/2020-01/brazil-qatar-no-longer-require-visa-each-other) |
| Acuerdo Brasil–República Dominicana (en vigor el 22/05/2021), Decreto 10.796/2021 | 16/09/2021 | [planalto.gov.br](https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/decreto/d10796.htm) |
| Acuerdo Brasil–Moldavia (en vigor el 13/03/2022), Decreto 11.128/2022 | 08/07/2022 | [planalto.gov.br](https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2022/decreto/D11128.htm) |
| Exención recíproca Brasil–China (desde el 11/05/2026) | 11/05/2026 | [Correio Braziliense](https://www.correiobraziliense.com.br/brasil/2026/05/7416931-brasil-e-china-iniciam-isencao-reciproca-de-vistos.html) |

**Metodología:**
1. **Base:** la columna VIVIS de la tabla de 2018. Código 1 = visado exigido; códigos 16, 17 y 18 (Kosovo, Sáhara Occidental y Taiwán: territorios sin relaciones diplomáticas plenas) también exigen visado. El resto de códigos son exenciones de 30, 60 o 90 días.
2. **Fecha de referencia:** el martes de Carnaval de cada año (tabla `fechas_carnaval.csv`). Un cambio cuenta para un año solo si estaba en vigor ese día.
3. **Cambios aplicados en 2015–2026**, identificados comparando las cuatro tablas QGRV y confirmados con los decretos:

| País | 2015–2019 | 2020–2025 | 2026 |
|---|---|---|---|
| Estados Unidos, Canadá, Australia (y Puerto Rico, que usa pasaporte de EE. UU.) | Exigido | Exento (17/06/2019–09/04/2025) | Exigido |
| Japón | Exigido | Exento (unilateral desde 2019; recíproco desde 30/09/2023) | Exento |
| Catar | Exigido | Exento desde 14/01/2020 | Exento |
| República Dominicana | Exigido | Exento desde el Carnaval de 2022 | Exento |
| Moldavia | Exigido | Exento desde el Carnaval de 2023 | Exento |
| Botsuana, Santa Lucía | Exigido hasta 2020 | **Sin verificar en 2021–2024**; exento en 2025 | Exento |
| China | Exigido | Exigido | Exigido (la exención empezó en mayo de 2026, después del Carnaval) |

4. Antillas Neerlandesas sigue el régimen de Países Bajos (pasaporte neerlandés).

**Limitaciones:**
- Para 2015–2017 se usa la tabla de 2018: no se encontró una tabla oficial anterior. Durante los Juegos Olímpicos de 2016 hubo una exención temporal para EE. UU., Canadá, Australia y Japón, pero solo entre junio y septiembre de 2016, fuera del Carnaval.
- Botsuana y Santa Lucía figuran como exigidos en la tabla de enero de 2020 y exentos en la de junio de 2024, pero no se encontró la fecha exacta del cambio. Para 2021–2024 el valor queda vacío. Ambos países tienen muy pocas llegadas a Río y no afectan al análisis.
- Se registra solo el visado de turista para pasaporte común, no los regímenes de pasaportes diplomáticos u oficiales.

---

## 4. Estación del año en el país de origen (`estacion_origen_carnaval.csv`)

**Variable:** estación del año en la capital del país de origen el martes de Carnaval de cada año.

**Metodología:**
1. **Fecha:** martes de Carnaval del año = domingo de Pascua − 47 días (calendario gregoriano; función `easter` de la librería `python-dateutil`).
2. **Hemisferio y zona:** según la latitud de la capital (`paises_atributos.csv`).
3. Se dan **dos definiciones**:
   - `estacion_astronomica`: por equinoccios y solsticios. Entre el 21 de diciembre y el 20 de marzo, invierno en el hemisferio norte y verano en el sur.
   - `estacion_meteorologica`: por meses completos (convención de la Organización Meteorológica Mundial): diciembre–febrero = invierno en el norte / verano en el sur; marzo–mayo = primavera en el norte / otoño en el sur.
4. Los países de **zona tropical** (\|latitud\| < 23,44°) reciben "Tropical (sin estación térmica marcada)", porque en ellos la diferencia de temperatura entre estaciones es pequeña.

**Para tener en cuenta en el análisis:**
- Como el Carnaval siempre cae entre el 3 de febrero y el 9 de marzo, la estación astronómica **no cambia entre años**: es en la práctica un atributo fijo del país.
- La definición meteorológica sí cambia en los años en que el martes de Carnaval cae en marzo (2017 no; 2019, 2022 y 2025 sí): ahí el norte pasa a "primavera" y el sur a "otoño". Conviene elegir una definición y justificarla en el informe.

---

## 5. Fechas de Carnaval (`fechas_carnaval.csv`)

Martes de Carnaval, sábado de inicio y miércoles de ceniza de 2015 a 2026, calculados como Pascua − 47 días (`python-dateutil`). Notas: el Carnaval de 2021 se canceló por la pandemia y en 2022 los desfiles de Río se aplazaron al 20–23 de abril.

---

## 6. Clima de Río en la temporada de Carnaval (`clima_rio_carnaval.csv`)

Esta tabla **no se entrega hecha**: se genera ejecutando el script `descargar_clima_rio.py` en un ordenador con internet, para que la descarga sea reproducible y quede registrada en el repositorio.

```bash
python src/descargar_clima_rio.py
```

**Fuente:** [Open-Meteo Historical Weather API](https://open-meteo.com/en/docs/historical-weather-api), que sirve el **reanálisis ERA5 / ERA5-Land** del Copernicus Climate Change Service (ECMWF). Es gratuita y no requiere clave.

**Punto:** centro de Río de Janeiro (−22,9068; −43,1729). Zona horaria America/Sao_Paulo.

**Variables por año** (para febrero, marzo y la semana de Carnaval, de sábado a miércoles de ceniza):

| Columna | Definición |
|---|---|
| `temp_media_*_c` | Media de la temperatura media diaria a 2 m (°C) |
| `temp_max_media_*_c` | Media de la temperatura máxima diaria (°C) |
| `lluvia_total_*_mm` | Suma de la precipitación diaria (mm) |
| `dias_lluvia_*` | Días con precipitación ≥ 1 mm (umbral estándar de "día de lluvia") |
| `dias_con_dato_*` | Días con dato, para comprobar que el periodo está completo |

**Limitaciones:**
- Un reanálisis es un modelo calibrado con observaciones, no la medición de una estación. En Río la lluvia es muy local: el valor del reanálisis puede diferir del de un pluviómetro concreto. Para validar, se puede comparar con la estación automática del INMET **A652 – Rio de Janeiro (Forte de Copacabana)** en el [BDMEP del INMET](https://bdmep.inmet.gov.br/) o con los informes mensuales del [Sistema Alerta Rio](https://www.sistema-alerta-rio.com.br).
- Solo hay **un valor por año**: sirve como contexto descriptivo, no para correlaciones (n = 5 en el análisis principal).

---

## 7. Idioma principal del país (`paises_idioma.csv`)

| Columna | Qué es |
|---|---|
| `idioma_principal` | Primera lengua de la lista de idiomas del país en GeoNames |
| `idioma_grupo` | Español, Portugués, Inglés, Francés, Alemán, Italiano, Árabe, Chino u Otro |
| `idioma_iberico` | 1 si el idioma principal es español o portugués (cercanía lingüística con Brasil) |

**Fuente:** campo `languages` de la base de países de [GeoNames](https://www.geonames.org/countries/) (librería `geonamescache`). GeoNames ordena los idiomas de cada país empezando por el oficial o el más hablado; se toma el primero.

**Ajuste manual:** Puerto Rico figura con inglés en primer lugar, pero se asigna español por ser la lengua mayoritaria.

**Limitaciones:** en países plurilingües se queda un solo idioma (Bélgica → neerlandés; Suiza → alemán; Canadá → inglés; India → inglés). Para el análisis conviene usar `idioma_grupo` o `idioma_iberico` en lugar del idioma exacto, que tiene demasiadas categorías.

---

## 8. PIB per cápita, población y clasificación por ingresos (Banco Mundial)

Estas tablas **se generan con un script** (`descargar_banco_mundial.py`) que consulta la [API de World Development Indicators](https://datahelpdesk.worldbank.org/knowledgebase/articles/889392) del Banco Mundial, gratuita y sin clave:

```bash
python src/descargar_banco_mundial.py
```

**`banco_mundial_por_ano.csv`** (país × año, 2014–2025):

| Columna | Indicador WDI | Definición |
|---|---|---|
| `pib_pc_usd` | NY.GDP.PCAP.CD | PIB per cápita en dólares estadounidenses corrientes |
| `pib_pc_ppa_usd` | NY.GDP.PCAP.PP.CD | PIB per cápita en paridad de poder adquisitivo (dólares internacionales corrientes) |
| `poblacion` | SP.POP.TOTL | Población total a mitad de año |
| `ano_carnaval` | — | `ano_dato` + 1 |

**Decisión metodológica: se usa el dato del año anterior al Carnaval.** El Carnaval es en febrero o marzo, y el viaje se decide con la situación económica del año previo; además, el PIB de un año no se conoce hasta meses después. Por eso el PIB de 2024 se une con el Carnaval de 2025 mediante la columna `ano_carnaval`.

**¿Qué PIB usar?** `pib_pc_ppa_usd` es más adecuado para comparar el poder adquisitivo entre países, porque corrige las diferencias de precios. `pib_pc_usd` es más fácil de explicar. Recomendación: PPA para el análisis y mencionar el otro en el informe.

**Para qué sirve la población:** para calcular **llegadas por millón de habitantes** (`chegadas / poblacion × 1.000.000`) y comparar países de distinto tamaño.

**`clasificacion_ingresos.csv`** (país): grupo de ingresos del Banco Mundial (alto, medio-alto, medio-bajo, bajo), con `clasificacion_orden` de 1 (bajo) a 4 (alto) para usarla como variable ordinal.

**Limitaciones:**
- La clasificación por ingresos se basa en el **INB per cápita (método Atlas)**, no en el PIB per cápita.
- El script descarga la **clasificación vigente**, no la de cada año. La mayoría de los países no cambia de grupo en pocos años; si se necesita año a año, el Banco Mundial publica el histórico en el archivo *OGHIST* de su página [World Bank Country and Lending Groups](https://datahelpdesk.worldbank.org/knowledgebase/articles/906519).
- Taiwán y las Antillas Neerlandesas no tienen datos en el Banco Mundial. Venezuela figura sin clasificación desde 2021 por falta de datos oficiales.
- El último año puede no estar publicado aún para algunos países; el script deja esos valores vacíos.

---

## Reproducibilidad

Las tablas 1 a 5 y la 7 se generaron con el script `build_tablas.py` (Python 3, librerías `pycountry`, `geonamescache`, `countryinfo` y `python-dateutil`). Las tablas 6 y 8 se generan con `descargar_clima_rio.py` y `descargar_banco_mundial.py`, que solo necesitan las librerías del `requirements.txt` del proyecto. Todos los scripts están en la carpeta `src/` del repositorio.
