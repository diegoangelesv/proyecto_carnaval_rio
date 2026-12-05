"""Construye las tablas externas del proyecto Carnaval Río.

Salidas (CSV, separador ';', UTF-8):
  paises_equivalencias.csv   nombre del CSV del Ministério do Turismo -> ISO3
  paises_atributos.csv       continente, capital, coordenadas, distancia a Río, hemisferio
  visas_brasil_por_ano.csv   visa de turista exigido (1/0) por país y año, 2015-2026
  estacion_origen_carnaval.csv  estación del año en la capital de origen el martes de Carnaval
  fechas_carnaval.csv        fecha del martes de Carnaval por año
"""
import csv, math, gettext, unicodedata, datetime as dt
from pathlib import Path
import pycountry, geonamescache
from countryinfo import CountryInfo
from dateutil.easter import easter

OUT = Path("data/external")
OUT.mkdir(exist_ok=True)
ANOS = list(range(2015, 2027))
RIO = (-22.9068, -43.1729)  # Centro de Río de Janeiro

def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return " ".join(s.replace("-", " ").replace(",", " ").split())

pt = gettext.translation("iso3166-1", pycountry.LOCALES_DIR, languages=["pt_BR"])
es = gettext.translation("iso3166-1", pycountry.LOCALES_DIR, languages=["es"])

# ---------- 1. Nombres de país (CSV del Ministério do Turismo, 2026) ----------
NOMBRES_CSV = """Afeganistão;África do Sul;Albânia;Alemanha;Andorra;Angola;Antígua e Barbuda;Antilhas Holandesas;
Arábia Saudita;Argélia;Argentina;Armênia;Austrália;Áustria;Azerbaijão;Bahamas;Bangladesh;Barbados;Barein;Bélgica;
Belize;Benin;Bielorússia;Bolívia;Bósnia-Herzegovina;Botsuana;Bulgária;Burkina Faso;Burundi;Butão;Cabo Verde;
Camarões;Camboja;Canadá;Casaquistão;Catar;Chile;China;China, Hong Kong;China, Macao;Chipre;Cingapura;Colômbia;
Comores;Congo;Costa do Marfim;Costa Rica;Croácia;Cuba;Dinamarca;Dominica;Egito;El Salvador;Emirados Árabes Unidos;
Equador;Eritréia;Eslováquia;Eslovênia;Espanha;Estados Unidos;Estônia;Etiópia;Fiji;Filipinas;Finlândia;França;
Gabão;Gâmbia;Gana;Geórgia;Granada;Grécia;Guatemala;Guiana;Guiné;Guiné Equatorial;Guiné-Bissau;Haiti;Holanda;
Honduras;Hungria;Iêmen;Índia;Indonésia;Irã;Iraque;Irlanda;Islândia;Israel;Itália;Jamaica;Japão;Jordânia;Kuwait;
Laos;Lesoto;Letônia;Líbano;Líbia;Liechtenstein;Lituânia;Luxemburgo;Macedônia;Madagascar;Malásia;Malauí;Mali;
Malta;Marrocos;Maurício;Mauritânia;Mianma;México;Moçambique;Moldávia;Mongólia;Mônaco;Montenegro;Namíbia;Nepal;
Nicarágua;Níger;Nigéria;Noruega;Nova Zelândia;Omã;Palestina;Panamá;Papua Nova Guiné;Paquistão;
Países não especificados;Paraguai;Peru;Polônia;Porto Rico;Portugal;Quênia;Quirguistão;Reino Unido;
República Centro Africana;República da Coreia;República Democrática do Congo;República do Kosovo;
República Dominicana;República Tcheca;Romênia;Ruanda;Rússia;San Marino;Santa Lúcia;São Cristóvão e Nevis;
São Tome e Príncipe;São Vicente e Granadinas;Senegal;Serra Leoa;Sérvia;Síria;Somália;Sri Lanka;Sudão;Suécia;
Suíça;Suriname;Tadjiquistão;Tailândia;Taiwan;Tanzânia;Togo;Trinidad e Tobago;Tunísia;Turcomenistão;Turquia;
Ucrânia;Uganda;Uruguai;Uzbequistão;Vanuatu;Vaticano;Venezuela;Vietnã;Zâmbia;Zimbábue"""
NOMBRES_CSV = [n.strip() for n in NOMBRES_CSV.replace("\n", "").split(";")]

# Nombres que no coinciden con la traducción estándar pt_BR de ISO 3166
MANUAL = {
    "antilhas holandesas": "ANT", "barein": "BHR", "bahrein": "BHR", "bareine": "BHR",
    "bielorussia": "BLR", "belarus": "BLR", "bosnia herzegovina": "BIH", "bosnia": "BIH",
    "camaroes": "CMR", "cameroun": "CMR", "casaquistao": "KAZ", "cazaquistao": "KAZ",
    "china hong kong": "HKG", "hong kong": "HKG", "china macao": "MAC", "macau": "MAC",
    "cingapura": "SGP", "singapura": "SGP", "congo": "COG", "congo republica do": "COG",
    "republica democratica do congo": "COD", "congo republica democratica do": "COD",
    "congo republica democratica (ex zaire)": "COD", "costa do marfim": "CIV",
    "emirados arabes unidos": "ARE", "emirados arabes": "ARE", "eritreia": "ERI",
    "eslovaquia": "SVK", "estados unidos": "USA", "fiji": "FJI", "fiji ilhas": "FJI",
    "guine bissau": "GNB", "holanda": "NLD", "paises baixos": "NLD", "paises baixos / holanda": "NLD",
    "iemen": "YEM", "ira": "IRN", "laos": "LAO", "macedonia": "MKD", "macedonia / fyrom": "MKD",
    "malaui": "MWI", "malawi": "MWI", "mianma": "MMR", "myanmar": "MMR", "myanmar / birmania": "MMR",
    "moldavia": "MDA", "moldova": "MDA", "palestina": "PSE", "porto rico": "PRI",
    "reino unido": "GBR", "gra bretanha / uk": "GBR", "republica centro africana": "CAF",
    "republica centro africana": "CAF", "rep. centro africana": "CAF", "republica da coreia": "KOR",
    "coreia do sul": "KOR", "coreia do norte": "PRK", "republica do kosovo": "XKX", "kosovo": "XKX",
    "republica tcheca": "CZE", "rep. tcheca": "CZE", "russia": "RUS", "sao tome e principe": "STP",
    "s. tome e principe": "STP", "siria": "SYR", "tadjiquistao": "TJK", "tajiquistao": "TJK",
    "taiwan": "TWN", "tanzania": "TZA", "turcomenistao": "TKM", "vaticano": "VAT", "venezuela": "VEN",
    "vietna": "VNM", "bolivia": "BOL", "ira": "IRN", "suazilandia": "SWZ", "kuwait": "KWT", "kuaite": "KWT",
    "mauricio": "MUS", "mauricio ilhas": "MUS", "sao marinho": "SMR", "s. cristovao e nevis": "KNA",
    "s. vicente e granadinas": "VCT", "timor leste": "TLS", "djibuti": "DJI", "seychelles ilhas": "SYC",
    "seicheles": "SYC", "rep. dominicana": "DOM", "guine bissau": "GNB", "maldivas ilhas": "MDV",
    "kiribati ilhas": "KIR", "tuvalu ilhas": "TUV", "samoa ocidental": "WSM", "cook ilhas": "COK",
    "marianas ilhas": "MNP", "marshall ilhas": "MHL", "salomao ilhas": "SLB", "rep. do palau": "PLW",
    "palau": "PLW", "micronesia": "FSM", "ordem soberana e militar de malta": None,
    "ordem s.m. malta": None, "republica arabe saaraui democratica (rasd)": "ESH",
    "rep. arabe saaraui democratica (rasd)": "ESH", "paises nao especificados": None,
    "sudao do sul": "SSD", "comores": "COM", "lesoto": "LSO", "botsuana": "BWA", "quenia": "KEN", "azerbaijao": "AZE", "trinidad e tobago": "TTO",
}

AUTO = {}
for c in pycountry.countries:
    for nombre in {pt.gettext(c.name), c.name, getattr(c, "common_name", c.name)}:
        AUTO.setdefault(norm(nombre), c.alpha_3)
    AUTO.setdefault(norm(pt.gettext(getattr(c, "official_name", c.name))), c.alpha_3)

def a_iso3(nombre):
    k = norm(nombre)
    if k in MANUAL:
        return MANUAL[k]
    return AUTO.get(k)

EXTRA = {  # territorios sin entrada estándar en pycountry / geonames
    "ANT": ("Antillas Neerlandesas", "América", "Willemstad", 12.1084, -68.9335),
    "XKX": ("Kosovo", "Europa", "Pristina", 42.6629, 21.1655),
}
CONT = {"EU": "Europa", "AS": "Asia", "AF": "África", "NA": "América", "SA": "América",
        "OC": "Oceanía", "AN": "Antártida"}
SUBCONT = {"NA": "América del Norte y Central", "SA": "América del Sur"}

gc = geonamescache.GeonamesCache()
paises_gc = {c["iso3"]: c for c in gc.get_countries().values()}
ciudades = list(gc.get_cities().values())

def capital_coords(iso3):
    if iso3 in EXTRA:
        _, _, cap, la, lo = EXTRA[iso3]
        return cap, la, lo, "manual"
    info = paises_gc.get(iso3)
    if not info:
        return None, None, None, None
    cap, cc = info["capital"], info["iso"]
    cand = [c for c in ciudades if c["countrycode"] == cc and
            (norm(c["name"]) == norm(cap) or norm(cap) in [norm(a) for a in c["alternatenames"]])]
    if cand:
        c = max(cand, key=lambda x: x["population"])
        return cap, c["latitude"], c["longitude"], "geonames"
    try:
        la, lo = CountryInfo(info["name"]).capital_latlng()
        return cap, la, lo, "countryinfo"
    except Exception:
        return cap, None, None, None

def haversine(a, b):
    R = 6371.0
    la1, lo1, la2, lo2 = map(math.radians, (*a, *b))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * R * math.asin(math.sqrt(h))

NOMBRE_ES = {"BOL":"Bolivia","IRN":"Irán","LAO":"Laos","MDA":"Moldavia","PSE":"Palestina","RUS":"Rusia",
    "SYR":"Siria","TZA":"Tanzania","VEN":"Venezuela","KOR":"Corea del Sur","COD":"República Democrática del Congo",
    "VAT":"Vaticano","MMR":"Myanmar","DZA":"Argelia","BFA":"Burkina Faso","TUN":"Túnez","SUR":"Surinam",
    "CIV":"Costa de Marfil","NER":"Níger","COM":"Comoras","TWN":"Taiwán","CZE":"República Checa",
    "SAU":"Arabia Saudita","BGD":"Bangladés","FJI":"Fiyi","MKD":"Macedonia del Norte"}

def nombre_es(iso3):
    if iso3 in NOMBRE_ES:
        return NOMBRE_ES[iso3]
    if iso3 in EXTRA:
        return EXTRA[iso3][0]
    c = pycountry.countries.get(alpha_3=iso3)
    return es.gettext(c.name) if c else iso3

# ---------- equivalencias ----------
equiv = []
for n in NOMBRES_CSV:
    iso = a_iso3(n)
    equiv.append({"nome_pais_correto": n, "iso3": iso or "",
                  "nombre_es": nombre_es(iso) if iso else "",
                  "nota": "" if iso else "Sin país asignable (categoría residual)"})

# ---------- atributos ----------
atributos = {}
for iso in sorted({e["iso3"] for e in equiv if e["iso3"]}):
    cap, la, lo, fuente = capital_coords(iso)
    if iso in EXTRA:
        cont = EXTRA[iso][1]; sub = "América del Norte y Central" if cont == "América" else cont
    else:
        cc = paises_gc[iso]["continentcode"]
        cont, sub = CONT[cc], SUBCONT.get(cc, CONT[cc])
    if iso == "PRI": sub = "América del Norte y Central"
    dist = round(haversine(RIO, (la, lo))) if la is not None else ""
    hemis = ("Norte" if la >= 0 else "Sur") if la is not None else ""
    if la is None: zona = ""
    elif abs(la) < 23.44: zona = "Tropical"
    elif abs(la) < 66.56: zona = "Templada"
    else: zona = "Polar"
    atributos[iso] = {"iso3": iso, "nombre_es": nombre_es(iso), "continente": cont, "region": sub,
                      "capital": cap or "", "lat_capital": round(la, 4) if la is not None else "",
                      "lon_capital": round(lo, 4) if lo is not None else "",
                      "distancia_rio_km": dist, "hemisferio": hemis, "zona_climatica": zona,
                      "fuente_coordenadas": fuente or ""}

# ---------- fechas de Carnaval ----------
fechas = []
for a in ANOS:
    martes = easter(a) - dt.timedelta(days=47)
    nota = ""
    if a == 2021: nota = "Carnaval cancelado por la pandemia de COVID-19"
    if a == 2022: nota = "Desfiles de Río aplazados a abril (20-23 abr 2022) por la pandemia"
    fechas.append({"ano": a, "martes_carnaval": martes.isoformat(), "mes_martes": martes.month,
                   "sabado_inicio": (martes - dt.timedelta(days=3)).isoformat(),
                   "miercoles_ceniza": (martes + dt.timedelta(days=1)).isoformat(), "nota": nota})
FECHA = {f["ano"]: dt.date.fromisoformat(f["martes_carnaval"]) for f in fechas}

# ---------- estación en la capital de origen ----------
def estacion_astro(d, hemis):
    md = (d.month, d.day)
    norte = ("Invierno" if md < (3, 20) else "Primavera")
    if hemis == "Norte": return norte
    return {"Invierno": "Verano", "Primavera": "Otoño"}[norte]

def estacion_meteo(d, hemis):
    norte = {12: "Invierno", 1: "Invierno", 2: "Invierno", 3: "Primavera", 4: "Primavera"}[d.month]
    if hemis == "Norte": return norte
    return {"Invierno": "Verano", "Primavera": "Otoño"}[norte]

estaciones = []
for iso, at in atributos.items():
    for a in ANOS:
        d = FECHA[a]
        h = at["hemisferio"]
        estaciones.append({"iso3": iso, "nombre_es": at["nombre_es"], "ano": a,
                           "martes_carnaval": d.isoformat(), "hemisferio": h,
                           "zona_climatica": at["zona_climatica"],
                           "estacion_astronomica": (estacion_astro(d, h) if at["zona_climatica"] != "Tropical"
                                                    else "Tropical (sin estación térmica marcada)"),
                           "estacion_meteorologica": (estacion_meteo(d, h) if at["zona_climatica"] != "Tropical"
                                                      else "Tropical (sin estación térmica marcada)")})

# ---------- visas ----------
# VIVIS de las tablas oficiales del Itamaraty (QGRV). Códigos: "1" = visado exigido.
Q2018 = """Afeganistão|1;África do Sul|8;Albânia|8;Alemanha|8;Andorra|8;Angola|1;Antígua e Barbuda|8;Arábia Saudita|1;
Argélia|1;Argentina|8;Armênia|8;Austrália|1;Áustria|8;Azerbaijão|1;Bahamas|8;Bangladesh|1;Barbados|8;Bareine|1;
Belarus|8;Bélgica|8;Belize|8;Benin|1;Bolívia|8;Bósnia|8;Botsuana|1;Brunei|1;Bulgária|8;Burkina Faso|1;Burundi|1;
Butão|1;Cabo Verde|1;Camarões|1;Camboja|1;Canadá|1;Catar|1;Cazaquistão|2;Chade|1;Chile|8;China|1;Chipre|8;
Colômbia|8;Comores|1;Congo, República do|1;Congo, República Democrática (ex-Zaire)|1;Cook, Ilhas|1;Coréia do Norte|1;
Coréia do Sul|8;Costa do Marfim|1;Costa Rica|8;Croácia|8;Cuba|1;Dinamarca|8;Djibuti|1;Dominica|8;Egito|1;
El Salvador|8;Emirados Árabes|8;Equador|8;Eritréia|1;Eslováquia|8;Eslovênia|8;Espanha|8;Estados Unidos|1;Estônia|8;
Etiópia|1;Fiji, Ilhas|8;Filipinas|8;Finlândia|8;França|8;Gabão|1;Gâmbia|1;Gana|1;Geórgia|8;Grã-Bretanha / UK|8;
Granada|8;Grécia|8;Guatemala|8;Guiana|8;Guiné|1;Guiné Bissau|1;Guiné Equatorial|1;Haiti|1;Honduras|8;Hong Kong|8;
Hungria|8;Iêmen|1;Índia|1;Indonésia|2;Irã|1;Iraque|1;Irlanda|8;Islândia|8;Israel|8;Itália|8;Jamaica|8;Japão|1;
Jordânia|1;Kiribati, Ilhas|1;Kosovo|16;Kuaite|1;Laos|1;Lesoto|1;Letônia|8;Líbano|1;Libéria|1;Líbia|1;
Liechtenstein|8;Lituânia|8;Luxemburgo|8;Macau|8;Macedônia / FYROM|8;Madagascar|1;Malásia|8;Malaui|1;
Maldivas, Ilhas|1;Mali|1;Malta|8;Marianas, Ilhas|1;Marrocos|8;Marshall, Ilhas|1;Maurício, Ilhas|1;Mauritânia|1;
México|8;Micronésia|1;Moçambique|1;Moldova|1;Mônaco|8;Mongólia|8;Montenegro|8;Myanmar / Birmânia|1;Namíbia|8;
Nauru|1;Nepal|1;Nicarágua|8;Níger|1;Nigéria|1;Noruega|8;Nova Zelândia|8;Omã|1;Países Baixos / Holanda|8;
Palestina|1;Panamá|8;Papua Nova Guiné|1;Paquistão|1;Paraguai|8;Peru|8;Polônia|8;Portugal|8;Quênia|1;Quirguistão|1;
Rep. Árabe Saaraui Democrática (RASD)|17;Rep. Centro Africana|1;Rep. Dominicana|1;Rep. do Palau|1;Rep. Tcheca|8;
Romênia|8;Ruanda|1;Rússia|8;Salomão, Ilhas|1;Samoa Ocidental|1;Santa Lúcia|1;S. Cristóvão e Nevis|8;São Marinho|8;
S. Tomé e Príncipe|1;S. Vicente e Granadinas|8;Senegal|1;Serra Leoa|1;Sérvia|8;Seychelles, Ilhas|8;Singapura|2;
Síria|1;Somália|1;Sri Lanka|1;Suazilândia|1;Sudão|1;Sudão do Sul|1;Suécia|8;Suíça|8;Suriname|8;Tadjiquistão|1;
Tailândia|8;Taiwan|18;Tanzânia|1;Timor Leste|1;Togo|1;Tonga|1;Trinidad e Tobago|8;Tunísia|8;Turcomenistão|1;
Turquia|8;Tuvalu, Ilhas|1;Ucrânia|8;Uganda|1;Uruguai|8;Uzbequistão|1;Vanuatu|1;Vaticano|8;Venezuela|7;Vietnã|1;
Zâmbia|1;Zimbábue|1"""
REQUIERE_2018 = {"1", "16", "17", "18"}  # 16-18: visado concedido (sin relaciones diplomáticas)

base = {}
sin_mapeo = []
for item in Q2018.replace("\n", "").split(";"):
    n, cod = item.rsplit("|", 1)
    iso = a_iso3(n.strip())
    if iso is None:
        sin_mapeo.append(n); continue
    base[iso] = 1 if cod in REQUIERE_2018 else 0
# Territorios sin fila propia: siguen el pasaporte de su Estado
base["PRI"] = base["USA"]; base["ANT"] = base["NLD"]

def visa(iso, a):
    """Devuelve (visa_requerido, nota) para el martes de Carnaval del año a."""
    d = FECHA[a]
    v = base.get(iso)
    nota = ""
    if iso in ("USA", "CAN", "AUS", "PRI"):
        if dt.date(2019, 6, 17) <= d < dt.date(2025, 4, 10):
            return 0, "Exento por el Decreto 9.731/2019 (vigente 17/06/2019-09/04/2025)"
        return 1, ("Visado exigido de nuevo desde el 10/04/2025 (Decreto 11.515/2023)" if d >= dt.date(2025, 4, 10)
                   else "Visado exigido (antes del Decreto 9.731/2019)")
    if iso == "JPN":
        if d >= dt.date(2019, 6, 17):
            return 0, "Exento: Decreto 9.731/2019 y, desde el 30/09/2023, acuerdo recíproco"
        return 1, "Visado exigido (antes del Decreto 9.731/2019)"
    if iso == "QAT":
        return (0, "Exento por acuerdo bilateral publicado el 14/01/2020") if d >= dt.date(2020, 1, 14) \
            else (1, "Visado exigido (acuerdo de exención vigente desde el 14/01/2020)")
    if iso == "DOM":
        return (0, "Exento: acuerdo en vigor desde el 22/05/2021 (Decreto 10.796/2021)") if d >= dt.date(2021, 5, 22) \
            else (1, "Visado exigido (acuerdo en vigor desde el 22/05/2021)")
    if iso == "MDA":
        return (0, "Exento: acuerdo en vigor desde el 13/03/2022 (Decreto 11.128/2022)") if d >= dt.date(2022, 3, 13) \
            else (1, "Visado exigido (acuerdo en vigor desde el 13/03/2022)")
    if iso in ("BWA", "LCA"):
        if a <= 2020:
            return 1, "Visado exigido según las tablas QGRV de 2018 y 14/01/2020"
        if a >= 2025:
            return 0, "Exento según las tablas QGRV de 04/06/2024 y 08/04/2025"
        return "", "Por verificar: exento antes del 04/06/2024, fecha exacta del cambio no encontrada"
    if iso == "CHN":
        return 1, "Visado exigido (la exención recíproca rige desde el 11/05/2026, después del Carnaval)"
    if v is None:
        return "", "País sin fila en las tablas QGRV consultadas"
    return v, nota

visas = []
for iso, at in atributos.items():
    for a in ANOS:
        v, nota = visa(iso, a)
        visas.append({"iso3": iso, "nombre_es": at["nombre_es"], "ano": a,
                      "martes_carnaval": FECHA[a].isoformat(), "visa_requerido": v, "nota": nota})

# ---------- escribir ----------
def escribir(nombre, filas):
    with open(OUT / nombre, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0].keys()), delimiter=";")
        w.writeheader(); w.writerows(filas)
    print(f"{nombre}: {len(filas)} filas")

escribir("paises_equivalencias.csv", equiv)
escribir("paises_atributos.csv", list(atributos.values()))
escribir("fechas_carnaval.csv", fechas)
escribir("estacion_origen_carnaval.csv", estaciones)
escribir("visas_brasil_por_ano.csv", visas)
print("Sin ISO3 en el CSV:", [e["nome_pais_correto"] for e in equiv if not e["iso3"]])
print("Sin ISO3 en QGRV 2018:", sin_mapeo)
print("Sin coordenadas:", [i for i, a in atributos.items() if a["lat_capital"] == ""])
print("Sin visa (2018 base):", [i for i in atributos if i not in base])

# ---------- idioma ----------
IDIOMA = {"es": "Español", "pt": "Portugués", "en": "Inglés", "fr": "Francés", "de": "Alemán",
          "it": "Italiano", "ar": "Árabe", "zh": "Chino", "cmn": "Chino", "nl": "Neerlandés",
          "ru": "Ruso", "ja": "Japonés", "ko": "Coreano", "he": "Hebreo", "tr": "Turco", "pl": "Polaco",
          "ro": "Rumano", "el": "Griego", "sv": "Sueco", "da": "Danés", "no": "Noruego", "fi": "Finés",
          "hu": "Húngaro", "cs": "Checo", "sk": "Eslovaco", "uk": "Ucraniano", "fa": "Persa",
          "hi": "Hindi", "id": "Indonesio", "ms": "Malayo", "th": "Tailandés", "vi": "Vietnamita",
          "tl": "Filipino", "ht": "Criollo haitiano", "sw": "Suajili", "zu": "Zulú", "la": "Latín",
          "ca": "Catalán"}
GRUPO = {"Español", "Portugués", "Inglés", "Francés", "Alemán", "Italiano", "Árabe", "Chino"}
IDIOMA_MANUAL = {"PRI": "es"}  # Puerto Rico: el español es la lengua mayoritaria
idiomas = []
for iso, at in atributos.items():
    codigo = IDIOMA_MANUAL.get(iso)
    if not codigo:
        if iso in EXTRA:
            codigo = {"ANT": "nl", "XKX": "sq"}[iso]
        else:
            codigo = paises_gc[iso]["languages"].split(",")[0].split("-")[0]
    nombre = IDIOMA.get(codigo, f"Otro ({codigo})")
    idiomas.append({"iso3": iso, "nombre_es": at["nombre_es"], "codigo_idioma": codigo,
                    "idioma_principal": nombre,
                    "idioma_grupo": nombre if nombre in GRUPO else "Otro",
                    "idioma_iberico": int(nombre in ("Español", "Portugués"))})
escribir("paises_idioma.csv", idiomas)
