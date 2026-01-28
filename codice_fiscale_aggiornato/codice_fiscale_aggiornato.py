# import csv
# from pathlib import Path
# import reflex as rx
# import unicodedata
# import re

# CSV_PATH = Path(__file__).parent / "Elenco-comuni-italiani.csv"

# COMUNI = {}
# with CSV_PATH.open(newline="", encoding="cp1252") as f:
#     reader = csv.DictReader(f, delimiter=";") 
#     for row in reader:
#         comune  = row["Denominazione in italiano"].strip()
#         codice = row["Codice Catastale del comune"].strip()
#         if comune and codice:
#             COMUNI[comune] = codice

# DEFAULT_COMUNE = sorted(COMUNI.keys())[0] if COMUNI else ""
# COMUNI_ITEMS = sorted(COMUNI.keys())




# EVEN_MAPPING = {
#     **{str(i): i for i in range(10)},
#     **dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ", range(26)))
# }

# ODD_MAPPING = {
#     **{str(i): v for i, v in zip(range(10), [1,0,5,7,9,13,15,17,19,21])},
#     **dict(zip(
#         "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
#         [1,0,5,7,9,13,15,17,19,21,2,4,18,20,11,3,6,8,12,14,16,10,22,25,24,23]
#     ))
# }

# MONTH_LETTER = ["A", "B", "C", "D", "E", "H", "L", "M", "P", "R", "S", "T"]
# CHECK_CHARS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

# def normalize_name(s):
#     s = s.upper()
#     s = re.sub(r"[ '\-\.]", "", s)
#     s = unicodedata.normalize('NFKD', s)
#     s = s.replace("Ç", "C")
#     return s

# def get_consonants(s):
#     return "".join(ch for ch in s if ch.isalpha() and ch not in "AEIOU")

# def get_vowels(s):
#     return "".join(ch for ch in s if ch in "AEIOU")

# def generic_tax_code(name, surname, day, month, year, gender, birth_place_code):
#     name_code = encode_name(name)
#     surname_code = encode_surname(surname)
#     day_code = get_code_from_day(day, gender)
#     month_code = get_code_from_month(month)
#     year_code = get_code_from_year(year)
#     first15 = surname_code + name_code + year_code + month_code + day_code + birth_place_code
#     code_control = get_code_control(first15)
#     result = first15 + code_control
#     return result

# def encode_name(name):

#     n = normalize_name(name)
#     cons = get_consonants(n)
#     if len(cons) >= 4:
#         code = cons[0] + cons[2] + cons[3]
#     else:
#         vow = get_vowels(n)
#         code = (cons + vow)[:3]
#     return code

# def encode_surname(surname):
#     s = normalize_name(surname)
#     cons = get_consonants(s)
#     vow = get_vowels(s)
#     code = (cons + vow)[:3]
#     return code

# def get_code_from_day(day, gender):
#     result = day + (40 if gender == "F" else 0)
#     return str(result)

# def get_code_from_month(month):
#     return MONTH_LETTER[month-1]

# def get_code_from_year(year):
#     result = str(year)[-2:]
#     return result

# def get_code_control(first15):
#     total = 0
#     for idx, ch in enumerate(first15):
#         if idx % 2 == 0:
#             total += ODD_MAPPING[ch]
#         else:
#             total += EVEN_MAPPING[ch]
#     return CHECK_CHARS[total % 26]

# #########################
# # EASY FRONT END (con date picker)
# #########################

# class State(rx.State):
#     name: str = "Giada"
#     surname: str = "Caponio"
#     birthdate: str = "2002-02-02"      # unico campo per la data, data picker 
#     gender: str = "F"
#     birthplace: str = COMUNI.get(DEFAULT_COMUNE, "")
#     comune_nome: str = DEFAULT_COMUNE
#     comune_query: str = ""

#     result: str = ""
#     error: str = ""

#     # quando scelgo un comune, aggiorno anche il codice catastale
#     def set_comune(self, comune_selezionato):
#         self.comune_nome = comune_selezionato
#         self.birthplace = COMUNI.get(comune_selezionato, "")
    
#     @rx.var
#     def comuni_filtrati(self) -> list[str]:
#         q = (self.comune_query or "").lower()
#         if not q:
#             return COMUNI_ITEMS[:200]
#         return [c for c in COMUNI_ITEMS if q in c.lower()][:200]
    
#     def generate(self):
#         self.error = ""
#         self.result = ""
#         try:
#             #  scompone la stringa "YYYY-MM-DD" in numeri
#             y_str, m_str, d_str = self.birthdate.split("-")
#             y = int(y_str)
#             m = int(m_str)
#             d = int(d_str)

#             g = (self.gender or "").upper().strip()[:1]
#             bp = (self.birthplace or "").upper().strip()
#             self.result = generic_tax_code(self.name, self.surname, d, m, y, g, bp)
#         except Exception as e:
#             self.error = f"Errore: {e}"

# def index():
#     return rx.vstack(
#         rx.text("Codice Fiscale (easy version con date picker)"),
#         rx.text("Nome"),
#         rx.input(value=State.name, on_change=State.set_name, placeholder="Giada"),
#         rx.text("Cognome"),
#         rx.input(value=State.surname, on_change=State.set_surname, placeholder="Caponio"),

#         # new data selector
#         rx.text("Data di nascita"),
#         rx.input(
#             value=State.birthdate,
#             on_change=State.set_birthdate,
#             type="date"
#         ),

#         rx.text("Genere (M/F)"),
#         rx.input(value=State.gender, on_change=State.set_gender, placeholder="F"),
       
#         rx.text("Comune di nascita"),
#         rx.input( 
#           value=State.comune_query,
#           on_change=State.set_comune_query,
#           placeholder="Cerca comune (es. Roma)",
#           ),
        
#         rx.select(
#         items=State.comuni_filtrati,                   # usa la lista filtrata
#         value=State.comune_nome,
#         on_change=lambda v: State.set_comune(v),       # evento corretto
#         placeholder="Seleziona il comune",
#         ),

#         rx.button("Genera", on_click=State.generate),
#         rx.cond(State.error != "", rx.text(State.error)),
#         rx.cond(State.result != "", rx.text(f"Risultato: {State.result}")),
#         spacing="2",
#         padding="20px",
#         width="420px",
#     )

# app = rx.App()
# app.add_page(index, title="CF base")


#import csv
from pathlib import Path
import reflex as rx
import unicodedata
import re
import pandas as pd

# =========================
# CSV → strutture a cascata
# # =========================
# CSV_PATH = Path(__file__).parent / "Elenco-comuni-italiani.csv"

# # Costruisco 3 livelli: Regione -> Provincia -> Comuni
# # Colonne usate:
# # - "Denominazione Regione"
# # - "Sigla automobilistica"                           (es. BA, MI, RM)
# # - "Denominazione dell'Unità territoriale sovracomunale \n(valida a fini statistici)" (nome provincia)
# # - "Denominazione in italiano"                       (nome comune)
# # - "Codice Catastale del comune"                     (codice per CF)

# REGIONI = []
# PROVINCE_BY_REGION = {}     # Regione -> [sigle provincia]
# PROV_LABEL = {}                   # sigla -> "Bari (BA)"
# COMUNI_BY_PROV = {}         # sigla -> [comuni]
# COD_CATASTO_BY_PROV_COMUNE = {}  # (sigla, comune) -> codice

# with CSV_PATH.open(newline="", encoding="cp1252") as f:
#     reader = csv.DictReader(f, delimiter=";")
#     for row in reader:
#         regione  = row["Denominazione Regione"].strip()
#         prov_sig = row["Sigla automobilistica"].strip()
#         prov_nom = row["Denominazione dell'Unità territoriale sovracomunale \n(valida a fini statistici)"].strip()
#         comune   = row["Denominazione in italiano"].strip()
#         codice   = row["Codice Catastale del comune"].strip()

#         if not (regione and prov_sig and comune and codice):
#             continue

#         # regioni
#         if regione not in REGIONI:
#             REGIONI.append(regione)

#         # province per regione (uso set per evitare duplicati, poi ordino)
#         PROVINCE_BY_REGION.setdefault(regione, set()).add(prov_sig)

#         # etichetta leggibile "Bari (BA)"
#         if prov_sig not in PROV_LABEL:
#             label = prov_nom if prov_nom else prov_sig
#             PROV_LABEL[prov_sig] = f"{label} ({prov_sig})"

#         # comuni per provincia (uso set, poi ordino)
#         COMUNI_BY_PROV.setdefault(prov_sig, set()).add(comune)

#         # mappa (provincia, comune) -> codice catastale
#         COD_CATASTO_BY_PROV_COMUNE[(prov_sig, comune)] = codice

# # ordino liste per i menu
# REGIONI.sort() # sort region in ordine alfabetico
# # entries
# for r in list(PROVINCE_BY_REGION.keys()):
#     PROVINCE_BY_REGION[r] = sorted(PROVINCE_BY_REGION[r])
# for p in list(COMUNI_BY_PROV.keys()):
#     COMUNI_BY_PROV[p] = sorted(COMUNI_BY_PROV[p])

# # default iniziali (se il csv è presente)
# DEFAULT_REGIONE = REGIONI[0] if REGIONI else ""
# DEFAULT_PROV = PROVINCE_BY_REGION[DEFAULT_REGIONE][0] if DEFAULT_REGIONE else ""
# DEFAULT_COMUNE = COMUNI_BY_PROV[DEFAULT_PROV][0] if DEFAULT_PROV else ""
# DEFAULT_COD = COD_CATASTO_BY_PROV_COMUNE.get((DEFAULT_PROV, DEFAULT_COMUNE), "") if DEFAULT_COMUNE else ""

CSV_PATH = Path(__file__).parent / "Elenco-comuni-italiani.csv"

# ---- LETTURA CSV con pandas
df = pd.read_csv(CSV_PATH, sep=";", encoding="cp1252")

# ---- STRUTTURE

# Regioni (lista ordinata)
REGIONI = sorted(df["Denominazione Regione"].dropna().unique().tolist())

# Regione -> [sigle di provincia]
PROVINCE_BY_REGION = (
    df.groupby("Denominazione Regione")["Sigla automobilistica"]
      .apply(lambda s: sorted(set(s.dropna())))
      .to_dict()
)

# Sigla -> "NomeProvincia (SIGLA)"
_col_prov_name = "Denominazione dell'Unità territoriale sovracomunale \n(valida a fini statistici)"
prov_df = (
    df[[ "Sigla automobilistica", _col_prov_name ]]
      .dropna(subset=["Sigla automobilistica"])
      .drop_duplicates("Sigla automobilistica")
)
PROV_LABEL = {
    row["Sigla automobilistica"]: f"{(row[_col_prov_name] if pd.notna(row[_col_prov_name]) else row['Sigla automobilistica'])} ({row['Sigla automobilistica']})"
    for _, row in prov_df.iterrows()
}

# SiglaProvincia -> [Comuni]
COMUNI_BY_PROV = (
    df.groupby("Sigla automobilistica")["Denominazione in italiano"]
      .apply(lambda s: sorted(set(s.dropna())))
      .to_dict()
)

# (SiglaProvincia, Comune) -> Codice Catastale
tmp = df[["Sigla automobilistica","Denominazione in italiano","Codice Catastale del comune"]].dropna()
COD_CATASTO_BY_PROV_COMUNE = {
    (row["Sigla automobilistica"], row["Denominazione in italiano"]): row["Codice Catastale del comune"]
    for _, row in tmp.iterrows()
}

# ---- DEFAULT iniziali 
DEFAULT_REGIONE = REGIONI[0] if REGIONI else ""
DEFAULT_PROV = PROVINCE_BY_REGION.get(DEFAULT_REGIONE, [""])[0] if DEFAULT_REGIONE else ""
DEFAULT_COMUNE = COMUNI_BY_PROV.get(DEFAULT_PROV, [""])[0] if DEFAULT_PROV else ""
DEFAULT_COD = COD_CATASTO_BY_PROV_COMUNE.get((DEFAULT_PROV, DEFAULT_COMUNE), "") if DEFAULT_COMUNE else ""


# =========================
#  bBACK END
# =========================
EVEN_MAPPING = {
    **{str(i): i for i in range(10)},
    **dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ", range(26)))
}

ODD_MAPPING = {
    **{str(i): v for i, v in zip(range(10), [1,0,5,7,9,13,15,17,19,21])},
    **dict(zip(
        "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
        [1,0,5,7,9,13,15,17,19,21,2,4,18,20,11,3,6,8,12,14,16,10,22,25,24,23]
    ))
}

MONTH_LETTER = ["A", "B", "C", "D", "E", "H", "L", "M", "P", "R", "S", "T"]
CHECK_CHARS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

def normalize_name(s):
    s = s.upper()
    s = re.sub(r"[ '\-\.]", "", s)
    s = unicodedata.normalize('NFKD', s)
    s = s.replace("Ç", "C")
    return s

def get_consonants(s):
    return "".join(ch for ch in s if ch.isalpha() and ch not in "AEIOU")

def get_vowels(s):
    return "".join(ch for ch in s if ch in "AEIOU")

def generic_tax_code(name, surname, day, month, year, gender, birth_place_code):
    name_code = encode_name(name)
    surname_code = encode_surname(surname)
    day_code = get_code_from_day(day, gender)
    month_code = get_code_from_month(month)
    year_code = get_code_from_year(year)
    first15 = surname_code + name_code + year_code + month_code + day_code + birth_place_code
    code_control = get_code_control(first15)
    result = first15 + code_control
    return result

def encode_name(name):
    n = normalize_name(name)
    cons = get_consonants(n)
    if len(cons) >= 4:
        code = cons[0] + cons[2] + cons[3]
    else:
        vow = get_vowels(n)
        code = (cons + vow)[:3]
    return code

def encode_surname(surname):
    s = normalize_name(surname)
    cons = get_consonants(s)
    vow = get_vowels(s)
    code = (cons + vow)[:3]
    return code

def get_code_from_day(day, gender):
    result = day + (40 if gender == "F" else 0)
    return str(result)

def get_code_from_month(month):
    return MONTH_LETTER[month-1]

def get_code_from_year(year):
    result = str(year)[-2:]
    return result

def get_code_control(first15):
    total = 0
    for idx, ch in enumerate(first15):
        if idx % 2 == 0:     # indice pari (0-based) -> posizioni 1,3,5...
            total += ODD_MAPPING[ch]
        else:
            total += EVEN_MAPPING[ch]
    return chr(total % 26 + 65) 

# =========================
# STATO + UI
# =========================
class State(rx.State):
    # dati anagrafici
    name: str = "Giada"
    surname: str = "Caponio"
    birthdate: str = "2002-02-02"     # date picker (YYYY-MM-DD)
    gender: str = "F"

    # selezioni a cascata (pre-popolate dai default)
    regione: str = DEFAULT_REGIONE
    provincia: str = DEFAULT_PROV         # sigla (es. BA)
    comune_nome: str = DEFAULT_COMUNE
    birthplace: str = DEFAULT_COD         # codice catastale

    result: str = ""
    error: str = ""

    # --- azioni per la cascata ---
    def set_regione(self, nuova_regione: str):
        self.regione = nuova_regione
        provs = PROVINCE_BY_REGION.get(nuova_regione, [])
        self.provincia = provs[0] if provs else ""
        comuni = COMUNI_BY_PROV.get(self.provincia, [])
        self.comune_nome = comuni[0] if comuni else ""
        self.birthplace = COD_CATASTO_BY_PROV_COMUNE.get((self.provincia, self.comune_nome), "")

    def set_provincia(self, nuova_provincia: str):
        self.provincia = nuova_provincia
        comuni = COMUNI_BY_PROV.get(nuova_provincia, [])
        self.comune_nome = comuni[0] if comuni else ""
        self.birthplace = COD_CATASTO_BY_PROV_COMUNE.get((self.provincia, self.comune_nome), "")

    def set_comune(self, comune_selezionato: str):
        self.comune_nome = comune_selezionato
        self.birthplace = COD_CATASTO_BY_PROV_COMUNE.get((self.provincia, comune_selezionato), "")

    # liste reattive per la UI
    @rx.var
    def province_options(self) -> list[str]:
        # restituisce solo le sigle ordinate per la regione selezionata
        return PROVINCE_BY_REGION.get(self.regione, [])

    @rx.var
    def province_labels(self) -> list[str]:
        # etichette leggibili "Bari (BA)" nello stesso ordine di province_options
        return [PROV_LABEL[s] for s in self.province_options]

    @rx.var
    def comuni_options(self) -> list[str]:
        # comuni della provincia selezionata
        return COMUNI_BY_PROV.get(self.provincia, [])
    
    @rx.var
    def provincia_label(self) -> str:
    # etichetta leggibile "Bari (BA)" per la provincia selezionata
        return PROV_LABEL.get(self.provincia, self.provincia)

    def generate(self):
        self.error = ""
        self.result = ""
        try:
            y_str, m_str, d_str = self.birthdate.split("-")
            y = int(y_str); m = int(m_str); d = int(d_str)

            g = (self.gender or "").upper().strip()[:1]
            bp = (self.birthplace or "").upper().strip()
            self.result = generic_tax_code(self.name, self.surname, d, m, y, g, bp)
        except Exception as e:
            self.error = f"Errore: {e}"

def index():
    # ----- Header ------------------------------------------------------------
    header = rx.vstack(
        rx.text("Generatore Codice Fiscale", size="5", weight="bold"),
        rx.text("Inserisci i dati nelle sezioni presenti", color="#6b7280", size="2"),
        rx.divider(),
        spacing="2",
        width="100%",
    )

    # ----- Card: Dati anagrafici --------------------------------------------
    dati_card = rx.vstack(
        rx.hstack(
            rx.vstack(
                rx.text("Nome", size="2", weight="medium"),
                rx.input(value=State.name, on_change=State.set_name, placeholder="Giada"),
                spacing="1",
                width="100%",
            ),
            rx.vstack(
                rx.text("Cognome", size="2", weight="medium"),
                rx.input(value=State.surname, on_change=State.set_surname, placeholder="Caponio"),
                spacing="1",
                width="100%",
            ),
            spacing="3",
            width="100%",
        ),
        rx.hstack(
            rx.vstack(
                rx.text("Data di nascita", size="2", weight="medium"),
                rx.input(value=State.birthdate, on_change=State.set_birthdate, type="date"),
                spacing="1",
                width="100%",
            ),
            rx.vstack(
                rx.text("Genere (M/F)", size="2", weight="medium"),
                rx.input(value=State.gender, on_change=State.set_gender, placeholder="F"),
                spacing="1",
                width="100%",
            ),
            spacing="3",
            width="100%",
        ),
        spacing="3",
        style={
            "background": "#ffffff",
            "border": "1px solid #e5e7eb",
            "borderRadius": "10px",
            "padding": "12px",
            "boxShadow": "0 1px 3px rgba(0,0,0,0.1)",
        },
        width="100%",
    )

    # ----- Card: Luogo di nascita -------------------------------------------
    luogo_card = rx.vstack(
        rx.vstack(
            rx.text("Regione", size="2", weight="medium"),
            rx.select(
                items=REGIONI,
                value=State.regione,
                on_change=lambda v: State.set_regione(v),
                placeholder="Seleziona la regione",
            ),
            spacing="1",
        ),
        rx.vstack(
            rx.text("Provincia", size="2", weight="medium"),
            rx.select(
                items=State.province_labels,
                value=State.provincia_label,
                on_change=lambda label: State.set_provincia(label.split("(")[-1][:-1]),
                placeholder="Seleziona la provincia",
            ),
            spacing="1",
        ),
        rx.vstack(
            rx.text("Comune", size="2", weight="medium"),
            rx.select(
                items=State.comuni_options,
                value=State.comune_nome,
                on_change=lambda v: State.set_comune(v),
                placeholder="Seleziona il comune",
            ),
            rx.cond(
                State.birthplace != "",
                rx.text(f"Codice catastale: {State.birthplace}", size="1", color="#6b7280"),
                rx.text("Codice catastale non disponibile", size="1", color="#6b7280"),
            ),
            spacing="1",
        ),
        spacing="3",
        style={
            "background": "#ffffff",
            "border": "1px solid #e5e7eb",
            "borderRadius": "10px",
            "padding": "12px",
            "boxShadow": "0 1px 3px rgba(0,0,0,0.1)",
        },
        width="100%",
    )

    # ----- Azioni ------------------------------------------------------------
    actions = rx.hstack(
        rx.button(
            "Genera",
            on_click=State.generate,
            color_scheme="blue",
            size="3",
            radius="large",
            style={"transition": "transform 0.05s ease"},
            _hover={"transform": "translateY(-1px)"},
        ),
        rx.text("I campi sono obbligatori.", size="1", color="#6b7280"),
        spacing="3",
        align="center",
        width="100%",
    )

    # ----- Messaggi (errore + risultato) ------------------------------------
    messages = rx.vstack(
        rx.cond(
            State.error != "",
            rx.box(
                rx.text("Errore", weight="bold", color="#b91c1c"),
                rx.text(State.error, color="#991b1b"),
                style={
                    "border": "1px solid #fecaca",
                    "background": "#fee2e2",
                    "borderRadius": "10px",
                    "padding": "12px",
                },
                width="100%",
            ),
        ),
        rx.cond(
            State.result != "",
            rx.box(
                rx.text("Codice fiscale generato", weight="bold"),
                rx.box(
                    rx.text(
                        State.result,
                        size="5",
                        weight="bold",
                        style={
                            "letterSpacing": "1px",
                            "fontFamily": "ui-monospace, SFMono-Regular, Menlo, monospace",
                        },
                    ),
                    style={
                        "border": "1px dashed #94a3b8",
                        "background": "#eef2f7",
                        "borderRadius": "10px",
                        "padding": "14px",
                    },
                ),
                width="100%",
                style={
                    "border": "1px solid #e5e7eb",
                    "borderRadius": "10px",
                    "padding": "12px",
                    "background": "#ffffff",
                },
            ),
        ),
        spacing="3",
        width="100%",
    )

    # ----- Contenuto completo dentro il riquadro ----------------------------
    content = rx.vstack(
        header,
        rx.text("Dati anagrafici", weight="bold"),
        dati_card,
        rx.text("Luogo di nascita", weight="bold"),
        luogo_card,
        actions,
        messages,
        spacing="4",
        width="100%",
    )

    # ----- Wrapper ---------------------------------
    return rx.center(
        rx.box(
            content,
            style={
                "background": "#d1f5e0",  
                "padding": "40px",
                "borderRadius": "16px",
                "boxShadow": "0 4px 12px rgba(0,0,0,0.15)",
                "maxWidth": "700px",
                "width": "100%",
            },
        ),
        style={
            "minHeight": "100vh",
            "background": "#f0fdfa",  
            "padding": "40px",
        },
    )
app = rx.App()
app.add_page(index, title="CF base")

# def index():
# return rx.center(
#     rx.box(
#         rx.vstack(
#             # Titolo
#             rx.text("Generatore Codice Fiscale", size="5", weight="bold"),
#             rx.text("Inserisci i dati nelle sezioni presenti", color="#6b7280", size="2"),
#             rx.divider(),

#             # Dati anagrafici
#             rx.text("Dati anagrafici", weight="bold"),
#             rx.vstack(
#                 rx.hstack(
#                     rx.vstack(
#                         rx.text("Nome", size="2", weight="medium"),
#                         rx.input(value=State.name, on_change=State.set_name, placeholder="Giada"),
#                         spacing="1",
#                         width="100%",
#                     ),
#                     rx.vstack(
#                         rx.text("Cognome", size="2", weight="medium"),
#                         rx.input(value=State.surname, on_change=State.set_surname, placeholder="Caponio"),
#                         spacing="1",
#                         width="100%",
#                     ),
#                     spacing="3",
#                     width="100%",
#                 ),
#                 rx.hstack(
#                     rx.vstack(
#                         rx.text("Data di nascita", size="2", weight="medium"),
#                         rx.input(value=State.birthdate, on_change=State.set_birthdate, type="date"),
#                         spacing="1",
#                         width="100%",
#                     ),
#                     rx.vstack(
#                         rx.text("Genere (M/F)", size="2", weight="medium"),
#                         rx.input(value=State.gender, on_change=State.set_gender, placeholder="F"),
#                         spacing="1",
#                         width="100%",
#                     ),
#                     spacing="3",
#                     width="100%",
#                 ),
#                 spacing="3",
#                 style={
#                     "background": "#ffffff",
#                     "border": "1px solid #e5e7eb",
#                     "borderRadius": "10px",
#                     "padding": "12px",
#                     "boxShadow": "0 1px 3px rgba(0,0,0,0.1)",
#                 },
#                 width="100%",
#             ),

#             # Luogo di nascita
#             rx.text("Luogo di nascita", weight="bold"),
#             rx.vstack(
#                 rx.vstack(
#                     rx.text("Regione", size="2", weight="medium"),
#                     rx.select(
#                         items=REGIONI,
#                         value=State.regione,
#                         on_change=lambda v: State.set_regione(v),
#                         placeholder="Seleziona la regione",
#                     ),
#                     spacing="1",
#                 ),
#                 rx.vstack(
#                     rx.text("Provincia", size="2", weight="medium"),
#                     rx.select(
#                         items=State.province_labels,
#                         value=State.provincia_label,
#                         on_change=lambda label: State.set_provincia(label.split("(")[-1][:-1]),
#                         placeholder="Seleziona la provincia",
#                     ),
#                     spacing="1",
#                 ),
#                 rx.vstack(
#                     rx.text("Comune", size="2", weight="medium"),
#                     rx.select(
#                         items=State.comuni_options,
#                         value=State.comune_nome,
#                         on_change=lambda v: State.set_comune(v),
#                         placeholder="Seleziona il comune",
#                     ),
#                     # Codice catastale subito visibile
#                     rx.cond(
#                         State.birthplace != "",
#                         rx.text(f"Codice catastale: {State.birthplace}", size="1", color="#6b7280"),
#                         rx.text("Codice catastale non disponibile", size="1", color="#6b7280"),
#                     ),
#                     spacing="1",
#                 ),
#                 spacing="3",
#                 style={
#                     "background": "#ffffff",
#                     "border": "1px solid #e5e7eb",
#                     "borderRadius": "10px",
#                     "padding": "12px",
#                     "boxShadow": "0 1px 3px rgba(0,0,0,0.1)",
#                 },
#                 width="100%",
#             ),

#             # Azione
#             rx.hstack(
#                 rx.button(
#                     "Genera",
#                     on_click=State.generate,
#                     color_scheme="blue",
#                     size="3",
#                     radius="large",
#                     style={"transition": "transform 0.05s ease"},
#                     _hover={"transform": "translateY(-1px)"},
#                 ),
#                 rx.text("I campi sono obbligatori.", size="1", color="#6b7280"),
#                 spacing="3",
#                 align="center",
#                 width="100%",
#             ),

#             # Messaggi
#             rx.cond(
#                 State.error != "",
#                 rx.box(
#                     rx.text("Errore", weight="bold", color="#b91c1c"),
#                     rx.text(State.error, color="#991b1b"),
#                     style={
#                         "border": "1px solid #fecaca",
#                         "background": "#fee2e2",
#                         "borderRadius": "10px",
#                         "padding": "12px",
#                     },
#                     width="100%",
#                 ),
#             ),
#             rx.cond(
#                 State.result != "",
#                 rx.box(
#                     rx.text("Codice fiscale generato", weight="bold"),
#                     rx.box(
#                         rx.text(
#                             State.result,
#                             size="5",
#                             weight="bold",
#                             style={
#                                 "letterSpacing": "1px",
#                                 "fontFamily": "ui-monospace, SFMono-Regular, Menlo, monospace",
#                             },
#                         ),
#                         style={
#                             "border": "1px dashed #94a3b8",
#                             "background": "#eef2f7",
#                             "borderRadius": "10px",
#                             "padding": "14px",
#                         },
#                     ),
#                     width="100%",
#                     style={
#                         "border": "1px solid #e5e7eb",
#                         "borderRadius": "10px",
#                         "padding": "12px",
#                         "background": "#ffffff",
#                     },
#                 ),
#             ),

#             spacing="4",
#             width="100%",
#         ),
#         # stile del grande riquadro menta
#         style={
#             "background": "#d1f5e0",            # menta pastello
#             "padding": "40px",
#             "borderRadius": "16px",
#             "boxShadow": "0 4px 12px rgba(0,0,0,0.15)",
#             "maxWidth": "700px",
#             "width": "100%",
#         },
#     ),
#     # contenitore pagina (centra + sfondo più chiaro)
#     style={
#         "minHeight": "100vh",
#         "background": "#f0fdfa",               # menta chiarissimo
#         "padding": "40px",
#     },
# )

# def index():
#     return rx.center(
#         rx.box(
#             rx.vstack(

#             # Titolo un po' più evidente
#             rx.text("Generatore Codice Fiscale", size="5", weight="bold"),
#             rx.text(
#                 "Inserisci i dati nelle sezioni presenti",
#                 color="#6b7280", size="2"
#             ),

#             rx.divider(),

#         # Dati anagrafici
#         rx.text("Dati anagrafici", weight="bold"),
#         rx.vstack(
#             rx.hstack(
#                 rx.vstack(
#                     rx.text("Nome", size="2", weight="medium"),
#                     rx.input(value=State.name, on_change=State.set_name, placeholder="Giada"),
#                     spacing="1",
#                     width="100%",
#                 ),
#                 rx.vstack(
#                     rx.text("Cognome", size="2", weight="medium"),
#                     rx.input(value=State.surname, on_change=State.set_surname, placeholder="Caponio"),
#                     spacing="1",
#                     width="100%",
#                 ),
#                 spacing="3",
#                 width="100%",
#             ),
#             rx.hstack(
#                 rx.vstack(
#                     rx.text("Data di nascita", size="2", weight="medium"),
#                     rx.input(value=State.birthdate, on_change=State.set_birthdate, type="date"),
#                     spacing="1",
#                     width="100%",
#                 ),
#                 rx.vstack(
#                     rx.text("Genere (M/F)", size="2", weight="medium"),
#                     rx.input(value=State.gender, on_change=State.set_gender, placeholder="F"),
#                     spacing="1",
#                     width="100%",
#                 ),
#                 spacing="3",
#                 width="100%",
#             ),
#             spacing="3",
#             style={"background":"#ffffff",
#                    "border":"1px solid #e5e7eb",
#                    "borderRadius":"10px",
#                    "padding":"12px",
#                    "boxShadow": "0 1px 3px rgba(0,0,0,0.1)"
#                 },
#                 width="100%",

#         ),
        
#         # Luogo di nascita
#         rx.text("Luogo di nascita", weight="bold"),
#         rx.vstack(
#             rx.vstack(
#                 rx.text("Regione", size="2", weight="medium"),
#                 rx.select(
#                     items=REGIONI,
#                     value=State.regione,
#                     on_change=lambda v: State.set_regione(v),
#                     placeholder="Seleziona la regione",
#                 ),
#                 spacing="1",
#             ),
#             rx.vstack(
#                 rx.text("Provincia", size="2", weight="medium"),
#                 rx.select(
#                     items=State.province_labels,
#                     value=State.provincia_label,
#                     on_change=lambda label: State.set_provincia(label.split("(")[-1][:-1]),
#                     placeholder="Seleziona la provincia",
#                 ),
#                 spacing="1",
#             ),
#             rx.vstack(
#                 rx.text("Comune", size="2", weight="medium"),
#                 rx.select(
#                     items=State.comuni_options,
#                     value=State.comune_nome,
#                     on_change=lambda v: State.set_comune(v),
#                     placeholder="Seleziona il comune",
#                 ),
#                 # piccolo aiuto visivo: mostro subito il codice catastale
                
#                 rx.cond(
#                     State.birthplace != "",
#                     rx.text(f"Codice catastale: {State.birthplace}", size="1", color="#6b7280"),
#                     rx.text("Codice catastale non disponibile", size="1", color="#6b7280"),
#                 ),
#             ),
#             spacing="1",
#                 style={"background":"#ffffff",
#                 "border":"1px solid #e5e7eb",
#                 "borderRadius":"10px",
#                 "padding":"12px",
#                 "boxShadow": "0 1px 3px rgba(0,0,0,0.1)"
#                 },
    
#             ),

#         # Azione
#         rx.hstack(
#             rx.button("Genera", 
#                       on_click=State.generate,
#                       color_scheme= "blue",
#                       size= "3",
#                       radius= "large"),
#             rx.text("I campi sono obbligatori.", size="1", color="#6b7280"),
#             spacing="3",
#             align="center",
#         ),

#         # Messaggi
#         rx.cond(
#             State.error != "",
#             rx.box(
#                 rx.text("Errore", weight="bold", color="#b91c1c"),
#                 rx.text(State.error, color="#991b1b"),
#                 style={"border":"1px solid #fecaca","background":"#fee2e2","borderRadius":"10px","padding":"12px"},
#                 width="100%",
#             ),
#         ),
#         rx.cond(
#             State.result != "",
#             rx.box(
#                 rx.text("Codice fiscale generato", weight="bold"),
#                 rx.box(
#                     rx.text(
#                         State.result,
#                         size="5",
#                         weight="bold",
#                         style={"letterSpacing":"1px","fontFamily":"ui-monospace, SFMono-Regular, Menlo, monospace"}
#                     ),
#                     style={"border":"1px dashed #94a3b8","background":"#f8fafc","borderRadius":"10px","padding":"10px"},
#                 ),
#                 width="100%",
#                 style={"border":"1px solid #e5e7eb","borderRadius":"10px","padding":"12px","background":"#ffffff"},
#             ),
#         ),

#         spacing="4",
#         width="600px",
#         style={
#             "background": "#f9fafb",
#             "padding": "30px",
#             "minHeight": "100vh",
#         },

#     )
    



# def index():
#     return rx.vstack(
#         # Titolo un po' più evidente
#         rx.text("Generatore Codice Fiscale", size="5", weight="bold"),
#         rx.text(
#             "Inserisci i dati e seleziona Regione → Provincia → Comune.",
#             color="#6b7280", size="2"
#         ),

#         rx.divider(),

#         # Dati anagraficiweight="bold"
#         rx.text("Dati anagrafici", weight="bold"),
#         rx.vstack(
#             rx.hstack(
#                 rx.vstack(
#                     rx.text("Nome", size="2", weight="medium"),
#                     rx.input(value=State.name, on_change=State.set_name, placeholder="Giada"),
#                     spacing="1",
#                     width="100%",
#                 ),
#                 rx.vstack(
#                     rx.text("Cognome", size="2", weight="medium"),
#                     rx.input(value=State.surname, on_change=State.set_surname, placeholder="Caponio"),
#                     spacing="1",
#                     width="100%",
#                 ),
#                 spacing="3",
#                 width="100%",
#             ),
#             rx.hstack(
#                 rx.vstack(
#                     rx.text("Data di nascita", size="2", weight="medium"),
#                     rx.input(value=State.birthdate, on_change=State.set_birthdate, type="date"),
#                     spacing="1",
#                     width="100%",
#                 ),
#                 rx.vstack(
#                     rx.text("Genere (M/F)", size="2", weight="medium"),
#                     rx.input(value=State.gender, on_change=State.set_gender, placeholder="F"),
#                     spacing="1",
#                     width="100%",
#                 ),
#                 spacing="3",
#                 width="100%",
#             ),
#             spacing="3",
#             style={"background":"#ffffff","border":"1px solid #e5e7eb","borderRadius":"10px","padding":"12px"},
#             width="100%",
#         ),

#         # Luogo di nascita
#         rx.text("Luogo di nascita", weight="bold"),
#         rx.vstack(
#             rx.vstack(
#                 rx.text("Regione", size="2", weight="medium"),
#                 rx.select(
#                     items=REGIONI,
#                     value=State.regione,
#                     on_change=lambda v: State.set_regione(v),
#                     placeholder="Seleziona la regione",
#                 ),
#                 spacing="1",
#             ),
#             rx.vstack(
#                 rx.text("Provincia", size="2", weight="medium"),
#                 rx.select(
#                     items=State.province_labels,
#                     value=State.provincia_label,
#                     on_change=lambda label: State.set_provincia(label.split("(")[-1][:-1]),
#                     placeholder="Seleziona la provincia",
#                 ),
#                 spacing="1",
#             ),
#             rx.vstack(
#                 rx.text("Comune", size="2", weight="medium"),
#                 rx.select(
#                     items=State.comuni_options,
#                     value=State.comune_nome,
#                     on_change=lambda v: State.set_comune(v),
#                     placeholder="Seleziona il comune",
#                 ),
#                 # piccolo aiuto visivo: mostro subito il codice catastale
#                 rx.text(
#                     rx.cond(
#                         State.birthplace != "",
#                         f"Codice catastale: {State.birthplace}",
#                         "Codice catastale non disponibile"
#                     ),
#                     size="1", color="#6b7280"
#                 ),
#                 spacing="1",
#             ),
#             spacing="3",
#             style={"background":"#ffffff","border":"1px solid #e5e7eb","borderRadius":"10px","padding":"12px"},
#             width="100%",
#         ),

#         # Azione
#         rx.hstack(
#             rx.button("Genera", on_click=State.generate),
#             rx.text("I campi sono obbligatori.", size="1", color="#6b7280"),
#             spacing="3",
#             align="center",
#         ),

#         # Messaggi
#         rx.cond(
#             State.error != "",
#             rx.box(
#                 rx.text("Errore", weight="bold", color="#b91c1c"),
#                 rx.text(State.error, color="#991b1b"),
#                 style={"border":"1px solid #fecaca","background":"#fee2e2","borderRadius":"10px","padding":"12px"},
#                 width="100%",
#             ),
#         ),
#         rx.cond(
#             State.result != "",
#             rx.box(
#                 rx.text("Codice fiscale generato", weight="bold"),
#                 rx.box(
#                     rx.text(
#                         State.result,
#                         size="5",
#                         weight="bold",
#                         style={"letterSpacing":"1px","fontFamily":"ui-monospace, SFMono-Regular, Menlo, monospace"}
#                     ),
#                     style={"border":"1px dashed #94a3b8","background":"#f8fafc","borderRadius":"10px","padding":"10px"},
#                 ),
#                 width="100%",
#                 style={"border":"1px solid #e5e7eb","borderRadius":"10px","padding":"12px","background":"#ffffff"},
#             ),
#         ),

#         spacing="4",
#         padding="20px",
#         width="600px",
#     )

# def index():
#     return rx.vstack(
#         rx.text("Generatore Codice Fiscale", size="5", weight="bold"),
#         rx.text(
#             "Inserisci i dati nei relativi campi",
#             color="#6b7280", size="2"
#         ),
        
#         rx.divider(),
        
#         # Dati anagrafici
#         rx.text("Dati anagrafici", weight="bold"),
#         rx.vstack(
#             rx.hstack(
#                 rx.vstack(
#                     rx.text("Nome", size="2", weight="medium"),
#                     rx.input(value=State.name, on_change=State.set_name, placeholder="Giada"),
#                     spacing="1",
#                     width="100%",
#                 ),
       
#                 rx.vstack(
#                     rx.text("Cognome", size="2", weight="medium"),
#                     rx.input(value=State.surname, on_change=State.set_surname, placeholder="Caponio"),
#                     spacing="1",
#                     width="100%",
#                 ),
#                 spacing="3",
#                 width="100%",
        
#             ),

#             rx.hstack(
#                 rx.vstack(
#                     rx.text("Data di nascita", size="2", weight="medium"),
#                     rx.input(value=State.birthdate, on_change=State.set_birthdate, type="date"),
#                     spacing="1",
#                     width="100%",
#                 ),
#                 rx.vstack(
#                     rx.text("Genere (M/F)", size="2", weight="medium"),
#                     rx.input(value=State.gender, on_change=State.set_gender, placeholder="F"),
#                     spacing="1",
#                     width="100%",
#                 ),
#                 spacing="3",
#                 width="100%",
#             ),
#             spacing="3",
#             style={"background":"#ffffff","border":"1px solid #e5e7eb","borderRadius":"10px","padding":"12px"},
#             width="100%",
#         ),

#          # Luogo di nascita
#         rx.text("Luogo di nascita", weight="bold"),
#         rx.vstack(
#             rx.vstack(
#                 rx.text("Regione", size="2", weight="medium"),
#                 rx.select(
#                     items=REGIONI,
#                     value=State.regione,
#                     on_change=lambda v: State.set_regione(v),
#                     placeholder="Seleziona la regione",
#                 ),
#                 spacing="1",
#             ),
#             rx.vstack(
#                 rx.text("Provincia", size="2", weight="medium"),
#                 rx.select(
#                     items=State.province_labels,
#                     value=State.provincia_label,
#                     on_change=lambda label: State.set_provincia(label.split("(")[-1][:-1]),
#                     placeholder="Seleziona la provincia",
#                 ),
#                 spacing="1",
#             ),
#             rx.vstack(
#                 rx.text("Comune", size="2", weight="medium"),
#                 rx.select(
#                     items=State.comuni_options,
#                     value=State.comune_nome,
#                     on_change=lambda v: State.set_comune(v),
#                     placeholder="Seleziona il comune",
#                 ),

#                  # piccolo aiuto visivo: mostro subito il codice catastale
#                 rx.text(
#                     rx.cond(
#                         State.birthplace != "",
#                         f"Codice catastale: {State.birthplace}",
#                         "Codice catastale non disponibile"
#                     ),
#                     size="1", color="#6b7280"
#                 ),
#                 spacing="1",
#             ),
#             spacing="3",
#             style={"background":"#ffffff","border":"1px solid #e5e7eb","borderRadius":"10px","padding":"12px"},
#             width="100%",
#         ),

        
        
        
        
        
        
        
        
        
#         def index():
#             return rx.vstack(
#         # Titolo un po' più evidente
#         rx.text("Generatore Codice Fiscale", size="5", weight="bold"),
#         rx.text(
#             "Inserisci i dati e seleziona Regione → Provincia → Comune.",
#             color="#6b7280", size="2"
#         ),

#         rx.divider(),

#         # Dati anagrafici
#         rx.text("Dati anagrafici", weight="bold"),
#         rx.vstack(
#             rx.hstack(
#                 rx.vstack(
#                     rx.text("Nome", size="2", weight="medium"),
#                     rx.input(value=State.name, on_change=State.set_name, placeholder="Giada"),
#                     spacing="1",
#                     width="100%",
#                 ),
#                 rx.vstack(
#                     rx.text("Cognome", size="2", weight="medium"),
#                     rx.input(value=State.surname, on_change=State.set_surname, placeholder="Caponio"),
#                     spacing="1",
#                     width="100%",
#                 ),
#                 spacing="3",
#                 width="100%",
#             ),
#             rx.hstack(
#                 rx.vstack(
#                     rx.text("Data di nascita", size="2", weight="medium"),
#                     rx.input(value=State.birthdate, on_change=State.set_birthdate, type="date"),
#                     spacing="1",
#                     width="100%",
#                 ),
#                 rx.vstack(
#                     rx.text("Genere (M/F)", size="2", weight="medium"),
#                     rx.input(value=State.gender, on_change=State.set_gender, placeholder="F"),
#                     spacing="1",
#                     width="100%",
#                 ),
#                 spacing="3",
#                 width="100%",
#             ),
#             spacing="3",
#             style={"background":"#ffffff","border":"1px solid #e5e7eb","borderRadius":"10px","padding":"12px"},
#             width="100%",
#         ),

#         # Luogo di nascita
#         rx.text("Luogo di nascita", weight="bold"),
#         rx.vstack(
#             rx.vstack(
#                 rx.text("Regione", size="2", weight="medium"),
#                 rx.select(
#                     items=REGIONI,
#                     value=State.regione,
#                     on_change=lambda v: State.set_regione(v),
#                     placeholder="Seleziona la regione",
#                 ),
#                 spacing="1",
#             ),
#             rx.vstack(
#                 rx.text("Provincia", size="2", weight="medium"),
#                 rx.select(
#                     items=State.province_labels,
#                     value=State.provincia_label,
#                     on_change=lambda label: State.set_provincia(label.split("(")[-1][:-1]),
#                     placeholder="Seleziona la provincia",
#                 ),
#                 spacing="1",
#             ),
#             rx.vstack(
#                 rx.text("Comune", size="2", weight="medium"),
#                 rx.select(
#                     items=State.comuni_options,
#                     value=State.comune_nome,
#                     on_change=lambda v: State.set_comune(v),
#                     placeholder="Seleziona il comune",
#                 ),
#                 # piccolo aiuto visivo: mostro subito il codice catastale
#                 rx.text(
#                     rx.cond(
#                         State.birthplace != "",
#                         f"Codice catastale: {State.birthplace}",
#                         "Codice catastale non disponibile"
#                     ),
#                     size="1", color="#6b7280"
#                 ),
#                 spacing="1",
#             ),
#             spacing="3",
#             style={"background":"#ffffff","border":"1px solid #e5e7eb","borderRadius":"10px","padding":"12px"},
#             width="100%",
#         ),

#         # Azione
#         rx.hstack(
#             rx.button("Genera", on_click=State.generate),
#             rx.text("I campi sono obbligatori.", size="1", color="#6b7280"),
#             spacing="3",
#             align="center",
#         ),

#         # Messaggi
#         rx.cond(
#             State.error != "",
#             rx.box(
#                 rx.text("Errore", weight="bold", color="#b91c1c"),
#                 rx.text(State.error, color="#991b1b"),
#                 style={"border":"1px solid #fecaca","background":"#fee2e2","borderRadius":"10px","padding":"12px"},
#                 width="100%",
#             ),
#         ),
#         rx.cond(
#             State.result != "",
#             rx.box(
#                 rx.text("Codice fiscale generato", weight="bold"),
#                 rx.box(
#                     rx.text(
#                         State.result,
#                         size="5",
#                         weight="bold",
#                         style={"letterSpacing":"1px","fontFamily":"ui-monospace, SFMono-Regular, Menlo, monospace"}
#                     ),
#                     style={"border":"1px dashed #94a3b8","background":"#f8fafc","borderRadius":"10px","padding":"10px"},
#                 ),
#                 width="100%",
#                 style={"border":"1px solid #e5e7eb","borderRadius":"10px","padding":"12px","background":"#ffffff"},
#             ),
#         ),

#         spacing="4",
#         padding="20px",
#         width="600px",
#     )


        



        # rx.text("Nome"),
        # rx.input(value=State.name, on_change=State.set_name, placeholder="Giada"),

        # rx.text("Cognome"),
        # rx.input(value=State.surname, on_change=State.set_surname, placeholder="Caponio"),

        # rx.text("Data di nascita"),
        # rx.input(value=State.birthdate, on_change=State.set_birthdate, type="date"),

        # rx.text("Genere (M/F)"),
        # rx.input(value=State.gender, on_change=State.set_gender, placeholder="F"),

        # # --- tendine a cascata ---
        # rx.text("Regione"),
        # rx.select(
        #     items=REGIONI,
        #     value=State.regione,
        #     on_change=lambda v: State.set_regione(v),
        #     placeholder="Seleziona la regione",
        # ),

        # rx.text("Provincia"),
        # rx.select(
        #     items=State.province_labels,                  # lista di "Bari (BA)", "Milano (MI)"...
        #     value=State.provincia_label,                  # etichetta corrente
        #     on_change=lambda label: State.set_provincia(  # estrae la sigla tra parentesi
        #         label.split("(")[-1][:-1]                 # prende la parte dopo "(" e toglie l'ultima ")"
        #     ),
        #     placeholder="Seleziona la provincia",
        # ),

        # rx.text("Comune di nascita"),
        # rx.select(
        #     items=State.comuni_options,
        #     value=State.comune_nome,
        #     on_change=lambda v: State.set_comune(v),
        #     placeholder="Seleziona il comune",
        # ),

#         rx.button("Genera", on_click=State.generate),

#         rx.cond(State.error != "", rx.text(State.error)),
#         rx.cond(State.result != "", rx.text(f"Risultato: {State.result}")),

#         spacing="2",
#         padding="20px",
#         width="480px",
#     )

# app = rx.App()
# app.add_page(index, title="CF base")

