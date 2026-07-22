"""
Asteroid Açı Tarayıcı — Streamlit Uygulaması
Kurulum: pip install streamlit pyswisseph plotly pandas
Çalıştırma: streamlit run app.py
"""

import streamlit as st
import swisseph as swe
import pandas as pd
import plotly.graph_objects as go
import json
import os
from datetime import datetime

st.set_page_config(
    page_title="Asteroid Açı Tarayıcı",
    page_icon="⭐",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Stil ────────────────────────────────────────────────────
st.markdown("""
<style>
.main { background-color: #06060f; color: #c0c0dc; }
.stButton>button { border: 1px solid #c8a84c; color: #c8a84c; background: transparent; }
.stButton>button:hover { background: rgba(200,168,76,.1); }
h1,h2,h3 { color: #eeeefa; }
.exact { color: #c8a84c; font-weight: bold; }
.jpl-badge { background: rgba(112,200,144,.15); color: #70c890;
             border: 1px solid #70c890; border-radius: 3px; padding: 1px 5px; font-size: 11px; }
</style>
""", unsafe_allow_html=True)

# ── Sabitler ────────────────────────────────────────────────
SIGNS = ["Koç","Boğa","İkizler","Yengeç","Aslan","Başak",
         "Terazi","Akrep","Yay","Oğlak","Kova","Balık"]
SIGN_GL = ["♈","♉","♊","♋","♌","♍","♎","♏","♐","♑","♒","♓"]
SIGN_COLORS = ["#e05050","#c8a84c","#a0c8e0","#60c890","#f5d06a","#c0c0dc",
               "#7060cc","#c86060","#c07898","#9898b8","#60b8cc","#7878e8"]

PLANETS = {
    swe.SUN:       ("☉","Güneş","#f5d06a"),
    swe.MOON:      ("☽","Ay","#c8c8e0"),
    swe.MERCURY:   ("☿","Merkür","#a0c8e0"),
    swe.VENUS:     ("♀","Venüs","#e0a0c8"),
    swe.MARS:      ("♂","Mars","#e07060"),
    swe.JUPITER:   ("♃","Jüpiter","#c8a878"),
    swe.SATURN:    ("♄","Satürn","#9898b8"),
    swe.URANUS:    ("⛢","Uranüs","#78c8d8"),
    swe.NEPTUNE:   ("♆","Neptün","#7878e8"),
    swe.PLUTO:     ("♇","Plüton","#b888c8"),
    swe.MEAN_NODE: ("☊","K.Düğüm","#d4a060"),
    swe.CHIRON:    ("⚷","Chiron","#90b870"),
}

ALL_ASPECTS = [
    (0,     "Kavuşum",     "☌",  "#c8a84c"),
    (30,    "Semi-sextil", "⟨30⟩","#6878a8"),
    (36,    "Decile",      "⟨36⟩","#5868a8"),
    (40,    "Novile",      "⟨40⟩","#789878"),
    (45,    "Semi-kare",   "∠",  "#a87060"),
    (51.43, "Septile",     "S",  "#9878b8"),
    (60,    "Sextil",      "✶",  "#6fbfcd"),
    (72,    "Quintil",     "Q",  "#90a870"),
    (90,    "Kare",        "□",  "#c86060"),
    (102.86,"Biseptile",   "bS", "#8868a8"),
    (120,   "Trigon",      "△",  "#70c890"),
    (135,   "Sesquikare",  "⊡",  "#b07050"),
    (144,   "Biquintil",   "bQ", "#809060"),
    (150,   "Quincunx",    "⚻",  "#c07898"),
    (154.29,"Triseptile",  "tS", "#7858a8"),
    (180,   "Karşıtlık",   "☍",  "#cc6060"),
]
MAJOR_ASPECTS = {0,60,90,120,150,180}

ASTEROIDS = {
    1:"Ceres",2:"Pallas",3:"Juno",4:"Vesta",5:"Astraea",
    6:"Hebe",7:"Iris",8:"Flora",9:"Metis",10:"Hygiea",
    11:"Parthenope",12:"Victoria",13:"Egeria",14:"Irene",15:"Eunomia",
    16:"Psyche",17:"Thetis",18:"Melpomene",19:"Fortuna",20:"Massalia",
    21:"Lutetia",22:"Kalliope",23:"Thalia",24:"Themis",25:"Phocaea",
    26:"Proserpina",27:"Euterpe",28:"Bellona",29:"Amphitrite",30:"Urania",
    31:"Euphrosyne",32:"Pomona",33:"Polyhymnia",34:"Circe",35:"Leukothea",
    36:"Atalante",37:"Fides",38:"Leda",39:"Laetitia",40:"Harmonia",
    41:"Daphne",42:"Isis",43:"Ariadne",44:"Nysa",45:"Eugenia",
    46:"Hestia",47:"Aglaja",48:"Doris",49:"Pales",50:"Virginia",
    51:"Nemausa",52:"Europa",53:"Kalypso",54:"Alexandra",55:"Pandora",
    56:"Melete",57:"Mnemosyne",58:"Concordia",59:"Elpis",60:"Echo",
    61:"Danae",62:"Erato",63:"Ausonia",64:"Angelina",65:"Cybele",
    66:"Maja",67:"Asia",68:"Leto",69:"Hesperia",70:"Panopaea",
    71:"Niobe",72:"Feronia",73:"Klytia",74:"Galatea",75:"Eurydike",
    76:"Freia",77:"Frigga",78:"Diana",79:"Eurynome",80:"Sappho",
    81:"Terpsichore",82:"Alkmene",83:"Beatrix",84:"Klio",85:"Io",
    86:"Semele",87:"Sylvia",88:"Thisbe",89:"Julia",90:"Antiope",
    91:"Aegina",92:"Undina",93:"Minerva",94:"Aurora",95:"Arethusa",
    96:"Aegle",97:"Klotho",98:"Ianthe",99:"Dike",100:"Hekate",
    101:"Helena",102:"Miriam",103:"Hera",104:"Klymene",105:"Artemis",
    106:"Dione",107:"Camilla",108:"Hecuba",109:"Felicitas",110:"Lydia",
    111:"Ate",112:"Iphigenia",113:"Amalthea",114:"Kassandra",115:"Thyra",
    116:"Sirona",117:"Lomia",118:"Peitho",119:"Althaea",120:"Lachesis",
    121:"Hermione",122:"Gerda",123:"Brunhild",124:"Alkeste",125:"Liberatrix",
    126:"Velleda",127:"Johanna",128:"Nemesis",129:"Antigone",130:"Elektra",
    131:"Vala",132:"Aethra",133:"Cyrene",134:"Sophrosyne",135:"Hertha",
    136:"Austria",137:"Meliboea",138:"Tolosa",139:"Juewa",140:"Siwa",
    141:"Lumen",142:"Polana",143:"Adria",144:"Vibilia",145:"Adeona",
    146:"Lucina",147:"Protogeneia",148:"Gallia",149:"Medusa",150:"Nuwa",
    151:"Abundantia",152:"Atala",153:"Hilda",154:"Bertha",155:"Scylla",
    156:"Xanthippe",157:"Dejanira",158:"Koronis",159:"Aemilia",160:"Una",
    161:"Athor",162:"Laurentia",163:"Erigone",164:"Eva",165:"Loreley",
    166:"Rhodope",167:"Urda",168:"Sibylla",169:"Zelia",170:"Maria",
    171:"Ophelia",172:"Baucis",173:"Ino",174:"Phaedra",175:"Andromache",
    176:"Iduna",177:"Irma",178:"Belisana",179:"Klytaemnestra",180:"Garumna",
    181:"Eucharis",182:"Elsa",183:"Istria",184:"Dejopeja",185:"Eunike",
    186:"Celuta",187:"Lamberta",188:"Menippe",189:"Phthia",190:"Ismene",
    191:"Kolga",192:"Nausikaa",193:"Ambrosia",194:"Prokne",195:"Eurykleia",
    196:"Philomela",197:"Arete",198:"Ampella",199:"Byblis",200:"Dynamene",
    201:"Penelope",202:"Chryseis",203:"Pompeja",204:"Kallisto",205:"Martha",
    206:"Hersilia",207:"Hedda",208:"Lacrimosa",209:"Dido",210:"Isabella",
    211:"Isolda",212:"Medea",213:"Lilaea",214:"Aschera",215:"Oenone",
    216:"Kleopatra",217:"Eudora",218:"Bianca",219:"Thusnelda",220:"Stephania",
    221:"Eos",222:"Lucia",223:"Rosa",224:"Oceana",225:"Henrietta",
    226:"Weringia",227:"Philosophia",228:"Agathe",229:"Adelinda",230:"Athamantis",
    231:"Vindobona",232:"Russia",233:"Asterope",234:"Barbara",235:"Carolina",
    236:"Honoria",237:"Coelestina",238:"Hypatia",239:"Adrastea",240:"Vanadis",
    241:"Germania",242:"Kriemhild",243:"Ida",244:"Sita",245:"Vera",
    246:"Asporina",247:"Eukrate",248:"Lameia",249:"Ilse",250:"Bettina",
    251:"Sophia",252:"Clementina",253:"Mathilde",254:"Augusta",255:"Oppavia",
    256:"Walpurga",257:"Silesia",258:"Tyche",259:"Aletheia",260:"Huberta",
    261:"Prymno",262:"Valda",263:"Dresda",264:"Libussa",265:"Anna",
    266:"Aline",267:"Tirza",268:"Adorea",269:"Justitia",270:"Anahita",
    271:"Penthesilea",272:"Antonia",273:"Atropos",274:"Philagoria",275:"Sapientia",
    276:"Adelheid",277:"Elvira",278:"Paulina",279:"Thule",280:"Philia",
    281:"Lucretia",282:"Clorinde",283:"Emma",284:"Amalia",285:"Regina",
    286:"Iclea",287:"Nephthys",288:"Glauke",289:"Nenetta",290:"Bruna",
    291:"Alice",292:"Ludovica",293:"Brasilia",294:"Felicia",295:"Theresia",
    296:"Phaetusa",297:"Caecilia",298:"Baptistina",299:"Thora",300:"Geraldina",
    301:"Bavaria",302:"Clarissa",303:"Josephina",304:"Olga",305:"Gordonia",
    306:"Unitas",307:"Nike",308:"Polyxo",309:"Fraternitas",310:"Margarita",
    311:"Claudia",312:"Pierretta",313:"Chaldaea",314:"Rosalia",315:"Constantia",
    316:"Goberta",317:"Roxane",318:"Magdalena",319:"Leona",320:"Katharina",
    321:"Florentina",322:"Phaeo",323:"Brucia",324:"Bamberga",325:"Heidelberga",
    326:"Tamara",327:"Columbia",328:"Gudrun",329:"Svea",330:"Adalberta",
    331:"Etheridgea",332:"Siri",333:"Badenia",334:"Chicago",335:"Roberta",
    336:"Lacadiera",337:"Devosa",338:"Budrosa",339:"Dorothea",340:"Eduarda",
    341:"California",342:"Endymion",343:"Ostara",344:"Desiderata",345:"Tercidina",
    346:"Hermentaria",347:"Pariana",348:"May",349:"Dembowska",350:"Ornamenta",
    351:"Yrsa",352:"Gisela",353:"Ruperto-Carola",354:"Eleonora",355:"Gabriella",
    356:"Liguria",357:"Ninina",358:"Apollonia",359:"Georgia",360:"Carlova",
    361:"Bononia",362:"Havnia",363:"Padua",364:"Isara",365:"Corduba",
    366:"Vincentina",367:"Amicitia",368:"Haidea",369:"Aeria",370:"Modestia",
    371:"Bohemia",372:"Palma",373:"Melusina",374:"Burgundia",375:"Ursula",
    376:"Geometria",377:"Campania",378:"Holmia",379:"Huenna",380:"Fiducia",
    381:"Myrrha",382:"Dodona",383:"Janina",384:"Burdigala",385:"Ilmatar",
    386:"Siegena",387:"Aquitania",388:"Charybdis",389:"Industria",390:"Alma",
    391:"Ingeborg",392:"Wilhelmina",393:"Lampetia",394:"Arduina",395:"Delia",
    396:"Aeolia",397:"Vienna",398:"Admete",399:"Persephone",400:"Ducrosa",
    401:"Ottilia",402:"Chloe",403:"Cyane",404:"Arsinoe",405:"Thia",
    406:"Erna",407:"Arachne",408:"Fama",409:"Aspasia",410:"Chloris",
    411:"Xanthe",412:"Elisabetha",413:"Edburga",414:"Liriope",415:"Palatia",
    416:"Vaticana",417:"Suevia",418:"Alemannia",419:"Aurelia",420:"Bertholda",
    421:"Zahringia",422:"Berolina",423:"Diotima",424:"Gratia",425:"Cornelia",
    426:"Hippo",427:"Galene",428:"Monachia",429:"Lotis",430:"Hybris",
    431:"Nephele",432:"Pythia",433:"Eros",434:"Hungaria",435:"Ella",
    436:"Patricia",437:"Rhodia",438:"Zeuxo",439:"Ohio",440:"Theodora",
    441:"Bathilde",442:"Eichsfeldia",443:"Photographica",444:"Gyptis",445:"Edna",
    446:"Aeternitas",447:"Valentine",448:"Natalie",449:"Hamburga",450:"Brigitta",
    451:"Patientia",452:"Hamiltonia",453:"Tea",454:"Mathesis",455:"Bruchsalia",
    456:"Abnoba",457:"Alleghenia",458:"Hercynia",459:"Signe",460:"Scania",
    461:"Saskia",462:"Eriphyla",463:"Lola",464:"Megaira",465:"Alekto",
    466:"Tisiphone",467:"Laura",468:"Lina",469:"Argentina",470:"Kilia",
    471:"Papagena",472:"Roma",473:"Nolli",474:"Prudentia",475:"Ocllo",
    476:"Hedwig",477:"Italia",478:"Tergeste",479,"Caprera":479,480:"Hansa",
    481:"Emita",482:"Petrina",483:"Seppina",484:"Pittsburghia",485:"Genua",
    486:"Cremona",487:"Venetia",488:"Kreusa",489:"Comacina",490:"Veritas",
    491:"Carina",492:"Gismonda",493:"Griseldis",494:"Virtus",495:"Eulalia",
    496:"Gryphia",497:"Iva",498:"Tokio",499:"Venusia",500:"Selinur",
    511:"Davida",532:"Herculina",588:"Achilles",617:"Patroclus",624:"Hektor",
    763:"Cupido",832:"Karin",911:"Agamemnon",944:"Hidalgo",
    1108:"Demeter",1143:"Odysseus",1172:"Aneas",1181:"Lilith",
    1221:"Amor",1388:"Aphrodite",1566:"Icarus",1620:"Geographos",
    1685:"Toro",1862:"Apollo",1864:"Daedalus",1865:"Cerberus",
    1923:"Osiris",2060:"Chiron",2062:"Aten",2101:"Adonis",
    2597:"Arthur",2878:"Panacea",3317:"Paris",3552:"Don Quixote",
    3811:"Karma",4179:"Toutatis",4341:"Poseidon",
    5143:"Heracles",5145:"Pholus",5731:"Zeus",
    7066:"Nessus",7088:"Ishtar",10199:"Chariklo",
}

DEFAULT_PEOPLE = [
    {"ad":"Marilyn Monroe","yil":1926,"ay":6,"gun":1,"saat":17,"dakika":30,"not":"Oyuncu"},
    {"ad":"Kurt Cobain","yil":1967,"ay":2,"gun":20,"saat":19,"dakika":20,"not":"Müzisyen"},
    {"ad":"Frida Kahlo","yil":1907,"ay":7,"gun":6,"saat":8,"dakika":30,"not":"Ressam"},
    {"ad":"David Bowie","yil":1947,"ay":1,"gun":8,"saat":9,"dakika":0,"not":"Müzisyen"},
    {"ad":"Nikola Tesla","yil":1856,"ay":7,"gun":10,"saat":0,"dakika":0,"not":"Bilim"},
    {"ad":"Carl Jung","yil":1875,"ay":7,"gun":26,"saat":19,"dakika":29,"not":"Psikolog"},
    {"ad":"Albert Einstein","yil":1879,"ay":3,"gun":14,"saat":11,"dakika":30,"not":"Fizikçi"},
    {"ad":"Virginia Woolf","yil":1882,"ay":1,"gun":25,"saat":0,"dakika":15,"not":"Yazar"},
    {"ad":"Leonardo da Vinci","yil":1452,"ay":4,"gun":15,"saat":10,"dakika":30,"not":"Sanatçı"},
    {"ad":"Rumi","yil":1207,"ay":9,"gun":30,"saat":6,"dakika":0,"not":"Şair"},
]

PEOPLE_FILE = "kisiler.json"

# ── Yardımcı Fonksiyonlar ────────────────────────────────────
def fmt_lon(lon):
    lon = lon % 360
    si = int(lon / 30)
    dd = lon - si * 30
    dm = int(dd)
    ds = int((dd - dm) * 60)
    return f"{dm}°{ds:02d}' {SIGN_GL[si]} {SIGNS[si]}"

def asp_diff(a, b):
    d = abs(a - b) % 360
    return d if d <= 180 else 360 - d

def get_jde(yil, ay, gun, saat=12, dakika=0):
    return swe.julday(yil, ay, gun, saat + dakika / 60.0)

def calc_planet(jde, pl_id):
    try:
        r, _ = swe.calc_ut(jde, pl_id, swe.FLG_SWIEPH | swe.FLG_SPEED)
        return r[0]
    except:
        try:
            r, _ = swe.calc_ut(jde, pl_id, swe.FLG_MOSEPH)
            return r[0]
        except:
            return None

def calc_asteroid(jde, num):
    ast_id = swe.AST_OFFSET + num
    try:
        r, _ = swe.calc_ut(jde, ast_id, swe.FLG_SWIEPH | swe.FLG_SPEED)
        return r[0]
    except:
        try:
            r, _ = swe.calc_ut(jde, ast_id, swe.FLG_MOSEPH)
            return r[0]
        except:
            return None

def apply_chart_type(lon, chart_type, node_lon):
    if lon is None:
        return None
    if chart_type == "Draconic":
        return (lon - node_lon + 360) % 360
    return lon % 360

def midpoint(lon1, lon2):
    diff = (lon2 - lon1 + 360) % 360
    if diff > 180:
        diff -= 360
    return (lon1 + diff / 2) % 360

def load_people():
    if os.path.exists(PEOPLE_FILE):
        with open(PEOPLE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return DEFAULT_PEOPLE.copy()

def save_people(people):
    with open(PEOPLE_FILE, "w", encoding="utf-8") as f:
        json.dump(people, f, ensure_ascii=False, indent=2)

# ── Harita Çizimi ────────────────────────────────────────────
def draw_chart(planet_lons, asteroid_lons, title="Harita"):
    fig = go.Figure()

    # Dış daire - burc dilimleri
    for i, (sign, color) in enumerate(zip(SIGNS, SIGN_COLORS)):
        start = i * 30
        end = (i + 1) * 30
        angles = list(range(start, end + 1))
        r_outer = [1.0] * len(angles)
        r_inner = [0.85] * len(angles)
        theta_rad = [a * 3.14159 / 180 for a in angles]
        xs_o = [r * -1 * (a) for r, a in zip(r_outer, theta_rad)]

        fig.add_shape(type="path",
            path=f"M {0.85*(-1)*3.14159} 0",
            fillcolor=color, opacity=0.15,
            line=dict(color=color, width=0.5))

        mid_angle = (start + 15) * 3.14159 / 180
        fig.add_annotation(
            x=0.925 * (-1 * mid_angle * 0 + 1) * 0,
            y=0,
            text=SIGN_GL[i],
            showarrow=False,
            font=dict(size=12, color=color)
        )

    # Burc dilimleri için polar plot kullan
    theta_signs = list(range(0, 361, 30))
    r_signs = [1.0] * len(theta_signs)

    # Gezegenler
    for pl_id, lon in planet_lons.items():
        if lon is None:
            continue
        gl, name, color = PLANETS[pl_id]
        theta = 90 - lon  # Astronomik koordinat
        r = 0.75
        fig.add_trace(go.Scatterpolar(
            r=[r],
            theta=[theta],
            mode='markers+text',
            marker=dict(size=10, color=color),
            text=[gl],
            textposition="top center",
            textfont=dict(size=11, color=color),
            name=name,
            hovertemplate=f"<b>{name}</b><br>{fmt_lon(lon)}<extra></extra>"
        ))

    # Asteroidler (açı yapanlar)
    for num, lon in asteroid_lons.items():
        if lon is None:
            continue
        aname = ASTEROIDS.get(num, f"#{num}")
        theta = 90 - lon
        fig.add_trace(go.Scatterpolar(
            r=[0.55],
            theta=[theta],
            mode='markers+text',
            marker=dict(size=6, color="#c8a84c", symbol="diamond"),
            text=[f"#{num}"],
            textposition="top center",
            textfont=dict(size=8, color="#c8a84c"),
            name=aname,
            hovertemplate=f"<b>{aname}</b><br>{fmt_lon(lon)}<extra></extra>"
        ))

    fig.update_layout(
        title=dict(text=title, font=dict(color="#eeeefa", size=16)),
        polar=dict(
            radialaxis=dict(visible=False, range=[0, 1.1]),
            angularaxis=dict(
                tickmode='array',
                tickvals=[90 - i * 30 for i in range(12)],
                ticktext=SIGN_GL,
                direction="clockwise",
                rotation=90,
                tickfont=dict(color="#c0c0dc"),
                gridcolor="#252540",
            ),
            bgcolor="#06060f",
        ),
        paper_bgcolor="#06060f",
        plot_bgcolor="#06060f",
        font=dict(color="#c0c0dc"),
        showlegend=False,
        height=600,
        margin=dict(l=50, r=50, t=60, b=50),
    )
    return fig

# ── Session State ────────────────────────────────────────────
if "people" not in st.session_state:
    st.session_state.people = load_people()
if "results" not in st.session_state:
    st.session_state.results = None
if "synastry_results" not in st.session_state:
    st.session_state.synastry_results = None

# ── Sidebar ──────────────────────────────────────────────────
st.sidebar.title("⭐ Asteroid Açı Tarayıcı")
st.sidebar.caption(f"{len(ASTEROIDS)} isimli asteroid · Swiss Ephemeris")

mod = st.sidebar.radio("Mod", ["Natal Harita", "Sinastri", "Kim Taşıyor?", "Kişi Veritabanı"])

# ═══════════════════════════════════════════════════════════
# NATAL HARITA
# ═══════════════════════════════════════════════════════════
if mod == "Natal Harita":
    st.title("🌟 Natal Harita — Asteroid Açı Tarayıcı")

    col1, col2 = st.columns([1, 2])
    with col1:
        st.subheader("Doğum Bilgileri")

        # Hazır kişi seç
        isimler = ["— Manuel Gir —"] + [p["ad"] for p in st.session_state.people]
        secim = st.selectbox("Hazır kişi seç", isimler)

        kisi = None
        if secim != "— Manuel Gir —":
            kisi = next(p for p in st.session_state.people if p["ad"] == secim)

        ad = st.text_input("Ad", value=kisi["ad"] if kisi else "")
        col_a, col_b, col_c = st.columns(3)
        with col_a:
            yil = st.number_input("Yıl", min_value=-3000, max_value=2100,
                                   value=kisi["yil"] if kisi else 1990)
        with col_b:
            ay = st.number_input("Ay", 1, 12, value=kisi["ay"] if kisi else 1)
        with col_c:
            gun = st.number_input("Gün", 1, 31, value=kisi["gun"] if kisi else 1)
        col_d, col_e = st.columns(2)
        with col_d:
            saat = st.number_input("Saat (UT)", 0, 23, value=kisi["saat"] if kisi else 12)
        with col_e:
            dakika = st.number_input("Dakika", 0, 59, value=kisi["dakika"] if kisi else 0)

        st.caption("⚠️ Saat UT (GMT) olarak girilmeli. TR yaz: yerel−3, kış: yerel−2")

        harita_turu = st.selectbox("Harita Türü",
            ["Geocentric","Heliocentric","Draconic"])

        st.subheader("Açı Ayarları")
        orb = st.slider("Orb (°)", 0.5, 5.0, 2.0, 0.5)

        st.write("**Aktif açılar:**")
        acik_acilar = set()
        cols_asp = st.columns(4)
        for i, (deg, name, sym, color) in enumerate(ALL_ASPECTS):
            with cols_asp[i % 4]:
                default = deg in MAJOR_ASPECTS
                if st.checkbox(f"{sym} {deg}°", value=default, key=f"asp_{deg}"):
                    acik_acilar.add(deg)

        st.subheader("Gezegenler")
        aktif_gezegenler = set()
        cols_pl = st.columns(4)
        for i, (pl_id, (gl, name, color)) in enumerate(PLANETS.items()):
            with cols_pl[i % 4]:
                if st.checkbox(f"{gl}", value=True, key=f"pl_{pl_id}"):
                    aktif_gezegenler.add(pl_id)

    with col2:
        if st.button("🔍 TARA", type="primary", use_container_width=True):
            if not acik_acilar:
                st.error("En az bir açı seçin.")
            elif not aktif_gezegenler:
                st.error("En az bir gezegen seçin.")
            else:
                jde = get_jde(int(yil), int(ay), int(gun), int(saat), int(dakika))
                node_lon = calc_planet(jde, swe.MEAN_NODE)

                # Gezegen konumları
                with st.spinner("Gezegen konumları hesaplanıyor..."):
                    planet_lons = {}
                    for pl_id in aktif_gezegenler:
                        lon = calc_planet(jde, pl_id)
                        if harita_turu == "Heliocentric" and pl_id in (swe.SUN, swe.MEAN_NODE):
                            continue
                        if lon is not None:
                            planet_lons[pl_id] = apply_chart_type(lon, harita_turu, node_lon or 0)

                # Asteroid konumları
                progress = st.progress(0, text="Asteroidler hesaplanıyor...")
                ast_nums = list(ASTEROIDS.keys())
                asteroid_lons = {}
                for i, num in enumerate(ast_nums):
                    lon = calc_asteroid(jde, num)
                    if lon is not None:
                        asteroid_lons[num] = apply_chart_type(lon, harita_turu, node_lon or 0)
                    if i % 50 == 0:
                        progress.progress((i+1)/len(ast_nums),
                            text=f"Asteroidler: {i+1}/{len(ast_nums)}")
                progress.empty()

                # Açıları bul
                results = []
                for num, ast_lon in asteroid_lons.items():
                    aname = ASTEROIDS[num]
                    for pl_id, pl_lon in planet_lons.items():
                        gl, pname, color = PLANETS[pl_id]
                        diff = asp_diff(ast_lon, pl_lon)
                        for deg, aname2, sym, acolor in ALL_ASPECTS:
                            if deg not in acik_acilar:
                                continue
                            d = abs(diff - deg)
                            if d <= orb:
                                results.append({
                                    "Açı": f"{sym} {aname2}",
                                    "Açı°": deg,
                                    "Gezegen": f"{gl} {pname}",
                                    "Gezegen Konumu": fmt_lon(pl_lon),
                                    "Asteroid #": num,
                                    "Asteroid Adı": ASTEROIDS[num],
                                    "Asteroid Konumu": fmt_lon(ast_lon),
                                    "Orb": round(d, 3),
                                    "_pl_id": pl_id,
                                    "_pl_lon": pl_lon,
                                    "_ast_lon": ast_lon,
                                    "_color": acolor,
                                })

                results.sort(key=lambda x: x["Orb"])
                st.session_state.results = {
                    "data": results,
                    "planet_lons": planet_lons,
                    "asteroid_lons": asteroid_lons,
                    "ad": ad, "yil": yil, "ay": ay, "gun": gun,
                    "saat": saat, "dakika": dakika,
                    "harita_turu": harita_turu,
                }
                st.success(f"✅ {len(results)} açı bulundu!")

        # Sonuçları göster
        if st.session_state.results:
            r = st.session_state.results
            data = r["data"]

            # Özet
            kesin = [x for x in data if x["Orb"] <= 1]
            m1, m2, m3 = st.columns(3)
            m1.metric("Toplam Açı", len(data))
            m2.metric("Kesin (≤1°)", len(kesin))
            m3.metric("Asteroid", len(r["asteroid_lons"]))

            # Harita
            with st.expander("🌐 Görsel Harita", expanded=False):
                fig = draw_chart(r["planet_lons"], r["asteroid_lons"],
                    title=f"{r['ad']} — {r['gun']}.{r['ay']}.{r['yil']}")
                st.plotly_chart(fig, use_container_width=True)

            # Tablo
            st.subheader(f"Bulunan Açılar — {r['ad']}")

            # Filtre
            ara = st.text_input("🔍 Asteroid adı veya # ara", "")
            df = pd.DataFrame(data)

            # Görüntülenecek sütunlar
            goster = ["Açı","Gezegen","Gezegen Konumu","Asteroid #",
                      "Asteroid Adı","Asteroid Konumu","Orb"]
            df_show = df[goster].copy()

            if ara:
                df_show = df_show[
                    df_show["Asteroid Adı"].str.lower().str.contains(ara.lower()) |
                    df_show["Asteroid #"].astype(str).str.contains(ara)
                ]

            # Sıralama
            siralama = st.radio("Sırala:", ["Orb ↑","Açı","Asteroid #"],
                                horizontal=True, key="sort_natal")
            if siralama == "Açı":
                df_show = df_show.sort_values("Açı°") if "Açı°" in df_show else df_show
            elif siralama == "Asteroid #":
                df_show = df_show.sort_values("Asteroid #")

            st.dataframe(df_show, use_container_width=True, hide_index=True)

            # Export
            col_ex1, col_ex2 = st.columns(2)
            with col_ex1:
                csv = df_show.to_csv(index=False).encode("utf-8")
                st.download_button("⬇ CSV İndir", csv,
                    f"asteroidler_{r['ad'].replace(' ','_')}.csv", "text/csv")
            with col_ex2:
                txt_lines = [f"ASTEROID AÇI RAPORU — {r['ad']}",
                             f"{r['gun']}.{r['ay']}.{r['yil']} {r['saat']:02d}:{r['dakika']:02d} UT",
                             f"Harita: {r['harita_turu']}", "="*50]
                for _, row in df[goster].iterrows():
                    txt_lines.append(
                        f"{row['Açı']:15} {row['Gezegen']:15} {row['Asteroid Adı']:20} "
                        f"{row['Asteroid Konumu']:25} orb:{row['Orb']:.2f}°"
                    )
                txt = "\n".join(txt_lines)
                st.download_button("⬇ TXT İndir",
                    txt.encode("utf-8"),
                    f"asteroidler_{r['ad'].replace(' ','_')}.txt",
                    "text/plain")

# ═══════════════════════════════════════════════════════════
# SİNASTRİ
# ═══════════════════════════════════════════════════════════
elif mod == "Sinastri":
    st.title("💫 Sinastri — İki Kişi Arasındaki Asteroid Açıları")
    st.info("Bir kişinin gezegenleri ile diğer kişinin asteroidleri arasındaki açılar karşılıklı olarak hesaplanır.")

    col1, col2 = st.columns(2)
    people_names = [p["ad"] for p in st.session_state.people]

    def kisi_form(col, label, key_prefix, default_idx=0):
        with col:
            st.subheader(label)
            secim = st.selectbox("Kişi seç", ["— Manuel —"] + people_names, key=f"{key_prefix}_sec")
            kisi = None
            if secim != "— Manuel —":
                kisi = next(p for p in st.session_state.people if p["ad"] == secim)
            ad = st.text_input("Ad", value=kisi["ad"] if kisi else "", key=f"{key_prefix}_ad")
            c1,c2,c3 = st.columns(3)
            yil = c1.number_input("Yıl", -3000, 2100, value=kisi["yil"] if kisi else 1990, key=f"{key_prefix}_y")
            ay  = c2.number_input("Ay", 1, 12, value=kisi["ay"] if kisi else 1, key=f"{key_prefix}_m")
            gun = c3.number_input("Gün", 1, 31, value=kisi["gun"] if kisi else 1, key=f"{key_prefix}_d")
            c4,c5 = st.columns(2)
            saat = c4.number_input("Saat(UT)", 0, 23, value=kisi["saat"] if kisi else 12, key=f"{key_prefix}_h")
            dak  = c5.number_input("Dakika", 0, 59, value=kisi["dakika"] if kisi else 0, key=f"{key_prefix}_min")
            return ad, int(yil), int(ay), int(gun), int(saat), int(dak)

    ad1, y1, m1, d1, h1, min1 = kisi_form(col1, "👤 Kişi 1", "k1")
    ad2, y2, m2, d2, h2, min2 = kisi_form(col2, "👤 Kişi 2", "k2")

    orb_syn = st.slider("Orb (°)", 0.5, 5.0, 2.0, 0.5, key="orb_syn")
    acik_syn = set()
    st.write("**Açılar:**")
    cols_s = st.columns(8)
    for i, (deg, name, sym, color) in enumerate(ALL_ASPECTS):
        with cols_s[i % 8]:
            if st.checkbox(f"{sym}", value=deg in MAJOR_ASPECTS, key=f"syn_asp_{deg}"):
                acik_syn.add(deg)

    if st.button("🔍 SİNASTRİ TARA", type="primary", use_container_width=True):
        jde1 = get_jde(y1,m1,d1,h1,min1)
        jde2 = get_jde(y2,m2,d2,h2,min2)

        with st.spinner("Hesaplanıyor..."):
            # Kişi 1 gezegen + asteroid
            planet1 = {pl_id: calc_planet(jde1, pl_id) for pl_id in PLANETS}
            planet1 = {k:v for k,v in planet1.items() if v is not None}

            asteroid1 = {}
            asteroid2 = {}
            prog = st.progress(0)
            ast_list = list(ASTEROIDS.keys())
            for i, num in enumerate(ast_list):
                asteroid1[num] = calc_asteroid(jde1, num)
                asteroid2[num] = calc_asteroid(jde2, num)
                if i % 50 == 0:
                    prog.progress((i+1)/len(ast_list))
            prog.empty()

            # Kişi 2 gezegen
            planet2 = {pl_id: calc_planet(jde2, pl_id) for pl_id in PLANETS}
            planet2 = {k:v for k,v in planet2.items() if v is not None}

        results = []

        def add_aspects(src_lons, src_name, src_label, tgt_lons, tgt_label, is_asteroid_src):
            for src_id, src_lon in src_lons.items():
                if src_lon is None: continue
                if is_asteroid_src:
                    s_name = ASTEROIDS.get(src_id, f"#{src_id}")
                    s_label = f"#{src_id} {s_name}"
                else:
                    gl, pname, _ = PLANETS[src_id]
                    s_label = f"{gl} {pname}"

                for tgt_id, tgt_lon in tgt_lons.items():
                    if tgt_lon is None: continue
                    if not is_asteroid_src:
                        t_name = ASTEROIDS.get(tgt_id, f"#{tgt_id}")
                        t_label = f"#{tgt_id} {t_name}"
                    else:
                        gl, pname, _ = PLANETS[tgt_id]
                        t_label = f"{gl} {pname}"

                    diff = asp_diff(src_lon, tgt_lon)
                    for deg, aname, sym, color in ALL_ASPECTS:
                        if deg not in acik_syn: continue
                        d = abs(diff - deg)
                        if d <= orb_syn:
                            results.append({
                                "Açı": f"{sym} {aname}",
                                "Açı°": deg,
                                f"{src_name} (kaynak)": s_label,
                                f"{src_name} Konumu": fmt_lon(src_lon),
                                f"{tgt_label.split()[0]} (hedef)": t_label,
                                "Hedef Konumu": fmt_lon(tgt_lon),
                                "Orb": round(d, 3),
                                "Yön": f"{src_name}→{tgt_label.split()[0]}",
                            })

        # K1 gezegenleri × K2 asteroidleri
        for pl_id, pl_lon in planet1.items():
            if pl_lon is None: continue
            gl, pname, _ = PLANETS[pl_id]
            for num, ast_lon in asteroid2.items():
                if ast_lon is None: continue
                diff = asp_diff(pl_lon, ast_lon)
                for deg, aname, sym, color in ALL_ASPECTS:
                    if deg not in acik_syn: continue
                    d = abs(diff - deg)
                    if d <= orb_syn:
                        results.append({
                            "Açı": f"{sym} {aname}","Açı°": deg,
                            "Yön": f"{ad1}→{ad2}",
                            "Kaynak": f"{gl} {pname} ({ad1})",
                            "Kaynak Konumu": fmt_lon(pl_lon),
                            "Hedef": f"#{num} {ASTEROIDS[num]} ({ad2})",
                            "Hedef Konumu": fmt_lon(ast_lon),
                            "Orb": round(d, 3),
                        })

        # K2 gezegenleri × K1 asteroidleri
        for pl_id, pl_lon in planet2.items():
            if pl_lon is None: continue
            gl, pname, _ = PLANETS[pl_id]
            for num, ast_lon in asteroid1.items():
                if ast_lon is None: continue
                diff = asp_diff(pl_lon, ast_lon)
                for deg, aname, sym, color in ALL_ASPECTS:
                    if deg not in acik_syn: continue
                    d = abs(diff - deg)
                    if d <= orb_syn:
                        results.append({
                            "Açı": f"{sym} {aname}","Açı°": deg,
                            "Yön": f"{ad2}→{ad1}",
                            "Kaynak": f"{gl} {pname} ({ad2})",
                            "Kaynak Konumu": fmt_lon(pl_lon),
                            "Hedef": f"#{num} {ASTEROIDS[num]} ({ad1})",
                            "Hedef Konumu": fmt_lon(ast_lon),
                            "Orb": round(d, 3),
                        })

        # K1 asteroidleri × K2 asteroidleri
        for num1, lon1 in asteroid1.items():
            if lon1 is None: continue
            for num2, lon2 in asteroid2.items():
                if lon2 is None: continue
                diff = asp_diff(lon1, lon2)
                for deg, aname, sym, color in ALL_ASPECTS:
                    if deg not in acik_syn: continue
                    d = abs(diff - deg)
                    if d <= orb_syn:
                        results.append({
                            "Açı": f"{sym} {aname}","Açı°": deg,
                            "Yön": "Ast×Ast",
                            "Kaynak": f"#{num1} {ASTEROIDS[num1]} ({ad1})",
                            "Kaynak Konumu": fmt_lon(lon1),
                            "Hedef": f"#{num2} {ASTEROIDS[num2]} ({ad2})",
                            "Hedef Konumu": fmt_lon(lon2),
                            "Orb": round(d, 3),
                        })

        results.sort(key=lambda x: x["Orb"])
        st.session_state.synastry_results = results

        st.success(f"✅ {len(results)} sinastri açısı bulundu!")

    if st.session_state.synastry_results:
        data = st.session_state.synastry_results
        df = pd.DataFrame(data)

        # Filtre
        yon_filter = st.multiselect("Yön filtrele",
            options=sorted(df["Yön"].unique()),
            default=sorted(df["Yön"].unique()))
        df_f = df[df["Yön"].isin(yon_filter)]

        ara_syn = st.text_input("Asteroid ara", "", key="ara_syn")
        if ara_syn:
            df_f = df_f[
                df_f["Kaynak"].str.lower().str.contains(ara_syn.lower()) |
                df_f["Hedef"].str.lower().str.contains(ara_syn.lower())
            ]

        goster = ["Açı","Yön","Kaynak","Kaynak Konumu","Hedef","Hedef Konumu","Orb"]
        st.dataframe(df_f[goster], use_container_width=True, hide_index=True)

        csv = df_f[goster].to_csv(index=False).encode("utf-8")
        st.download_button("⬇ CSV İndir", csv, "sinastri.csv", "text/csv")

# ═══════════════════════════════════════════════════════════
# KİM TAŞIYOR
# ═══════════════════════════════════════════════════════════
elif mod == "Kim Taşıyor?":
    st.title("👥 Kim Taşıyor?")
    st.info("Seçilen asteroidin veritabanındaki kişilerle hangi açıları yaptığını gösterir.")

    ast_options = {f"#{n} {name}": n for n, name in ASTEROIDS.items()}
    secilen = st.selectbox("Asteroid seç", list(ast_options.keys()))
    ast_num = ast_options[secilen]

    orb_kt = st.slider("Orb (°)", 0.5, 5.0, 2.0, 0.5, key="orb_kt")
    acik_kt = set()
    cols_kt = st.columns(8)
    for i, (deg, name, sym, color) in enumerate(ALL_ASPECTS):
        with cols_kt[i % 8]:
            if st.checkbox(f"{sym}", value=deg in MAJOR_ASPECTS, key=f"kt_{deg}"):
                acik_kt.add(deg)

    if st.button("🔍 TÜM VERİTABANINI TARA", type="primary"):
        results = []
        prog = st.progress(0, text="Kişiler taranıyor...")
        for i, kisi in enumerate(st.session_state.people):
            jde = get_jde(kisi["yil"],kisi["ay"],kisi["gun"],
                         kisi["saat"],kisi["dakika"])
            ast_lon = calc_asteroid(jde, ast_num)
            if ast_lon is None:
                continue
            for pl_id in PLANETS:
                pl_lon = calc_planet(jde, pl_id)
                if pl_lon is None: continue
                diff = asp_diff(ast_lon, pl_lon)
                for deg, aname, sym, color in ALL_ASPECTS:
                    if deg not in acik_kt: continue
                    d = abs(diff - deg)
                    if d <= orb_kt:
                        gl, pname, _ = PLANETS[pl_id]
                        results.append({
                            "Kişi": kisi["ad"],
                            "Not": kisi.get("not",""),
                            "Doğum": f"{kisi['gun']}.{kisi['ay']}.{kisi['yil']}",
                            "Açı": f"{sym} {aname}",
                            "Gezegen": f"{gl} {pname}",
                            "Asteroid Konumu": fmt_lon(ast_lon),
                            "Gezegen Konumu": fmt_lon(pl_lon),
                            "Orb": round(d, 3),
                        })
            prog.progress((i+1)/len(st.session_state.people),
                text=f"Taranan: {kisi['ad']}")
        prog.empty()

        if results:
            results.sort(key=lambda x: x["Orb"])
            df = pd.DataFrame(results)
            st.success(f"✅ {len(results)} sonuç — {len(set(r['Kişi'] for r in results))} kişide bulundu")
            st.dataframe(df, use_container_width=True, hide_index=True)
            csv = df.to_csv(index=False).encode("utf-8")
            st.download_button("⬇ CSV İndir", csv, f"kim_tasiyor_{ast_num}.csv", "text/csv")
        else:
            st.warning("Bu orb içinde sonuç bulunamadı.")

# ═══════════════════════════════════════════════════════════
# KİŞİ VERİTABANI
# ═══════════════════════════════════════════════════════════
elif mod == "Kişi Veritabanı":
    st.title("👤 Kişi Veritabanı")

    # Yeni kişi ekle
    with st.expander("➕ Yeni Kişi Ekle", expanded=False):
        c1,c2 = st.columns(2)
        yeni_ad = c1.text_input("Ad Soyad", key="yeni_ad")
        yeni_not = c2.text_input("Not/Kategori", key="yeni_not")
        c3,c4,c5 = st.columns(3)
        yeni_y = c3.number_input("Yıl", -3000, 2100, 1990, key="yeni_y")
        yeni_m = c4.number_input("Ay", 1, 12, 1, key="yeni_m")
        yeni_d = c5.number_input("Gün", 1, 31, 1, key="yeni_d")
        c6,c7 = st.columns(2)
        yeni_h = c6.number_input("Saat (UT)", 0, 23, 12, key="yeni_h")
        yeni_min = c7.number_input("Dakika", 0, 59, 0, key="yeni_min")
        yeni_yer = st.text_input("Doğum Yeri", key="yeni_yer")
        if st.button("💾 Kaydet"):
            if yeni_ad:
                st.session_state.people.append({
                    "ad": yeni_ad, "yil": int(yeni_y), "ay": int(yeni_m),
                    "gun": int(yeni_d), "saat": int(yeni_h), "dakika": int(yeni_min),
                    "yer": yeni_yer, "not": yeni_not
                })
                save_people(st.session_state.people)
                st.success(f"✅ {yeni_ad} kaydedildi!")
                st.rerun()

    # Kişi listesi
    st.subheader(f"Kayıtlı Kişiler ({len(st.session_state.people)})")
    ara_kisi = st.text_input("Ara", key="ara_kisi")
    for i, kisi in enumerate(st.session_state.people):
        if ara_kisi and ara_kisi.lower() not in kisi["ad"].lower():
            continue
        c1, c2, c3, c4 = st.columns([3, 2, 2, 1])
        c1.write(f"**{kisi['ad']}**")
        c2.write(f"{kisi['gun']}.{kisi['ay']}.{kisi['yil']}")
        c3.write(f"{kisi['saat']:02d}:{kisi['dakika']:02d} UT · {kisi.get('not','')}")
        if c4.button("🗑", key=f"del_{i}"):
            st.session_state.people.pop(i)
            save_people(st.session_state.people)
            st.rerun()
