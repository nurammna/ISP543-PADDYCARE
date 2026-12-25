from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import hashlib
import streamlit as st
import streamlit.components.v1 as components
import database as db
import inference_engine as ie

st.set_page_config(page_title="PaddyCare", page_icon="🌾", layout="wide", initial_sidebar_state="collapsed")

#shared data
USERS = {
    "farmer@paddycare.demo": {"password":"farmer123", "name":"nica & ammna", "role":"Farmer", "farm":"sawah seri muka"},
}
DISEASES = [
    {
        "name": "Rice Blast",
        "malay": "Karah Daun / Hawar Daun",
        "risk": "High",
        "symptoms": [
            "Diamond-shaped or spindle lesions with grey centres",
            "Brown or reddish margins on leaves",
            "Tiny water-soaked specks in early stages",
        ],
        "causes": "Favoured by high humidity, prolonged leaf wetness, excess nitrogen, and dense planting.",
        "actions": [
            "Remove heavily infected leaves where practical",
            "Avoid excess nitrogen fertiliser",
            "Improve field airflow and follow local fungicide guidance",
        ],
        "icon": "🍂",
    },
    {
        "name": "Neck Blast",
        "malay": "Karah Tangkal / Karah Leher",
        "risk": "High",
        "symptoms": [
            "Dark brown-black rotting band on the panicle neck",
            "Girdling lesions that cause panicles to break or dry",
            "Poor grain filling or empty grains on affected panicles",
        ],
        "causes": "Fungal infection at the panicle neck during flowering under cool, humid, and wet conditions.",
        "actions": [
            "Apply recommended fungicide protectively at booting/heading stage",
            "Avoid excessive nitrogen before flowering",
            "Use blast-resistant paddy varieties",
        ],
        "icon": "🥀",
    },
    {
        "name": "Bacterial Leaf Blight (BLB)",
        "malay": "Hawar Daun Bakteria",
        "risk": "High",
        "symptoms": [
            "Yellow-orange wavy stripes starting from leaf tips or edges",
            "Bleached grey-white lesions with leaf curling",
            "Whole plant wilting or greyish-green rolling in severe cases",
        ],
        "causes": "Spreads through rain splash, irrigation water, wounds, and contaminated tools or seedlings.",
        "actions": [
            "Use clean, certified seed and resistant varieties",
            "Avoid walking through wet crops and manage field drainage",
            "Keep bunds and irrigation channels clean",
        ],
        "icon": "🌾",
    },
    {
        "name": "Sheath Blight",
        "malay": "Hawar Sarung",
        "risk": "Medium",
        "symptoms": [
            "Greenish-grey oval or elliptical lesions on the leaf sheath",
            "Irregular blotches and snakeskin pattern expanding upward",
            "Dried or blighted leaves in severe infections",
        ],
        "causes": "Common in dense canopies with high humidity, high nitrogen, and prolonged standing water.",
        "actions": [
            "Reduce unnecessary plant density for better airflow",
            "Manage nitrogen fertiliser carefully",
            "Apply systemic fungicide if lesions spread above the lower sheath",
        ],
        "icon": "🌿",
    },
    {
        "name": "Brown Spot",
        "malay": "Bintik Coklat",
        "risk": "Low",
        "symptoms": [
            "Small circular or oval dark brown spots on leaves",
            "Yellow halos around older lesions",
            "Blackish-brown discoloration on grains and scorched seedlings",
        ],
        "causes": "Associated with nutrient deficiency, poor soil fertility, water stress, and infected seed.",
        "actions": [
            "Use balanced fertiliser (especially potassium and phosphorus)",
            "Improve soil condition and water management",
            "Use clean seed and remove crop residue after harvest",
        ],
        "icon": "🟤",
    },
    {
        "name": "Rice Tungro",
        "malay": "Penyakit Tungro",
        "risk": "High",
        "symptoms": [
            "Yellow-orange leaf discoloration starting from the tip",
            "Stunted growth and twisted or mottled leaves",
            "Incomplete panicle emergence and empty grains",
        ],
        "causes": "Viral disease transmitted by green leafhoppers, often aggravated by staggered planting schedules.",
        "actions": [
            "Control green leafhopper vectors early",
            "Practice synchronous planting across neighbouring fields",
            "Remove and destroy infected plants (no chemical cure once infected)",
        ],
        "icon": "🦠",
    },
    {
        "name": "Bacterial Leaf Streak (BLS)",
        "malay": "Jalur Daun Bakteria",
        "risk": "Medium",
        "symptoms": [
            "Narrow linear yellow-orange streaks between leaf veins",
            "Dark green water-soaked streaks on leaves",
            "Streaks coalesce into brown patches in advanced stages",
        ],
        "causes": "Bacterial infection spreading rapidly via wind-driven rain, heavy dew, and leaf contact.",
        "actions": [
            "Use disease-free seeds and resistant varieties",
            "Avoid excessive nitrogen application",
            "Ensure good field drainage and avoid working in wet fields",
        ],
        "icon": "📏",
    },
    {
        "name": "Bacterial Panicle Blight (BPB)",
        "malay": "Hawar Bulir Bakteria",
        "risk": "Medium",
        "symptoms": [
            "Dark brown rotting or discoloration on panicles and grains",
            "Small dark spots on glumes and light grey husk discoloration",
            "Light, unfilled grains standing upright",
        ],
        "causes": "Seed-borne bacterial disease favoured by high nighttime temperatures and high humidity during heading.",
        "actions": [
            "Avoid excessive nitrogen fertiliser",
            "Use clean, certified seeds and maintain proper field drainage",
            "Remove infected crop residues after harvest",
        ],
        "icon": "🌽",
    },
    {
        "name": "Sheath Rot",
        "malay": "Reput Sarung",
        "risk": "Medium",
        "symptoms": [
            "Reddish-brown irregular blotches on the boot and flag leaf sheath",
            "Incomplete or partial emergence of the panicle",
            "Greyish-brown rotting spots on leaf sheaths and florets",
        ],
        "causes": "Fungal infection affecting the flag leaf sheath enclosing young panicles under humid conditions.",
        "actions": [
            "Maintain proper plant spacing and field hygiene",
            "Avoid insect injury (stem borers/planthoppers) that creates entry wounds",
            "Use healthy seeds and balanced nutrients",
        ],
        "icon": "🍂",
    },
    {
        "name": "Brown Planthopper",
        "malay": "Bena Perang",
        "risk": "High",
        "symptoms": [
            "Yellow-brown leaves showing 'hopperburn' appearance",
            "Whole plant drying with scorched appearance",
            "Circular patches of dying and lodging plants in the field",
        ],
        "causes": "Insect pest infestation feeding on plant sap at the base of rice stems, favoured by dense planting and heavy nitrogen.",
        "actions": [
            "Monitor stem bases regularly for hopper populations",
            "Drain field water temporarily if infestation is severe",
            "Use resistant varieties and avoid broad-spectrum insecticides that kill natural predators",
        ],
        "icon": "🦗",
    },
]

#additional for db
db.init_db(USERS, DISEASES)
DISEASES = db.get_all_diseases()    

CHECKLIST = [
    {"id":"spots","title":"Brown or grey spots on leaves","help":"Check whether spots have a grey centre, brown margin, or yellow halo. Note whether they are round or diamond-shaped."},
    {"id":"yellowing","title":"Leaves turning yellow","help":"Compare older and newer leaves. Check if yellowing starts from the tip, edge, or between the veins."},
    {"id":"wilting","title":"Leaves curling or wilting","help":"Look for dry soil, water stress, insect damage, or lesions around the leaf sheath and stem."},
    {"id":"sheath","title":"Lesions on the leaf sheath","help":"Open the canopy and inspect lower sheaths for oval, water-soaked, or green-grey marks."},
    {"id":"panicle","title":"Panicle or grain development problem","help":"Check if panicles are empty, broken at the neck, discoloured, or filling unevenly."},
    {"id":"pest","title":"Insects or unusual marks","help":"Inspect the underside of leaves and stems for insects, eggs, webbing, sticky residue, or feeding scars."},
]
#design
def inject_css():
    st.markdown("""<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Mono&family=Manrope:wght@400;500;600;700;800&display=swap');
    :root{--ink:#1b382f;--muted:#62766b;--cream:#f4f6f0;--paper:#fffefa;--moss:#286149;--lime:#dcebb4;--orange:#cd744e;--line:#d9e3da}
    html,body,[class*="css"]{font-family:Manrope,sans-serif}.stApp{background:var(--cream);color:var(--ink)}[data-testid="stHeader"]{background:transparent}[data-testid="stSidebar"]{background:#194b3a}[data-testid="stSidebar"] *{color:#f5f6e9!important}.block-container{padding:2rem 5vw 4rem;max-width:1500px}h1,h2,h3{color:var(--ink);letter-spacing:-.04em}h1{font-size:clamp(2.5rem,5vw,5rem);line-height:.98;font-weight:800}p{color:var(--muted);line-height:1.65}.eyebrow{color:var(--orange);font-family:'DM Mono',monospace;text-transform:uppercase;letter-spacing:.13em;font-size:.73rem}.mono{font-family:'DM Mono',monospace;font-size:.74rem;color:var(--muted)}.brand{font-size:1.25rem;font-weight:800;margin:.2rem 0 2.2rem}.brand-mark{display:inline-grid;place-items:center;background:var(--lime);color:var(--ink);width:2rem;height:2rem;border-radius:12px 12px 12px 4px;margin-right:.45rem}.hero,.card{background:var(--paper);border:1px solid var(--line);border-radius:22px;padding:1.3rem}.hero{padding:3rem;min-height:230px}.section-label{margin:2.7rem 0 1rem}.card h3{margin:.2rem 0 .35rem}.icon-tile{width:3rem;height:3rem;display:grid;place-items:center;background:var(--lime);border-radius:14px 14px 14px 4px;font-size:1.4rem}.pill{display:inline-block;background:#edf5dd;border-radius:100px;padding:.4rem .75rem;color:var(--moss);font-size:.73rem;font-weight:800;margin:.15rem .2rem .15rem 0}.metric{font-size:2rem;color:var(--moss);font-weight:800}.metric-label{font-size:.8rem;color:var(--muted)}.auth-wrap{max-width:510px;margin:4rem auto;background:var(--paper);border:1px solid var(--line);border-radius:28px;padding:2rem 2.2rem}.auth-brand{text-align:center;font-size:1.35rem;font-weight:800;margin-bottom:1.7rem}.auth-brand span{background:var(--lime);border-radius:13px;padding:.5rem;margin-right:.4rem}.result-head{background:var(--moss);border-radius:22px;padding:1.4rem;color:white}.result-head h2,.result-head p,.result-head .mono{color:white}.confidence{display:inline-block;background:var(--lime);color:var(--ink);border-radius:100px;padding:.35rem .7rem;font-size:.73rem;font-weight:800}.care-chip{background:#edf4df;border-radius:12px;padding:.8rem;min-height:85px}.care-chip strong{display:block;color:var(--moss);font-size:.78rem}.care-chip span{color:var(--ink);font-size:.8rem}.safety{border-left:4px solid var(--orange);background:#fff0e9;padding:1rem;border-radius:0 14px 14px 0}.alert-high,.alert-medium,.alert-low{padding:1rem;border-radius:0 14px 14px 0}.alert-high{background:#fff0e9;border-left:4px solid #e6684a}.alert-medium{background:#fff6dc;border-left:4px solid #e9a43b}.alert-low{background:#eaf4e8;border-left:4px solid #6a9a62}.stButton>button{background:var(--moss);color:white;border:0;border-radius:100px;font-weight:800}.stButton>button:hover{background:var(--orange);color:white}div[data-testid="stFileUploader"]{background:#eef5df;border:2px dashed #9abb77;border-radius:18px}
    .topbar{background:var(--paper);border:1px solid var(--line);border-radius:18px;padding:.65rem 1rem;margin-bottom:2rem;display:flex;align-items:center;gap:1rem}.topbar .brand{margin:0;white-space:nowrap}.topbar-user{text-align:right;white-space:nowrap;font-size:.78rem;color:var(--muted)}
    div[data-testid="stRadio"] > div{gap:.25rem;display:flex;flex-wrap:wrap}div[data-testid="stRadio"] label{background:transparent;border-radius:999px;padding:.55rem .8rem!important;color:var(--muted)!important;font-size:.78rem!important;transition:.2s}div[data-testid="stRadio"] label:hover{background:#edf5dd;color:var(--moss)!important}div[data-testid="stRadio"] label:has(input:checked){background:var(--moss);color:white!important}div[data-testid="stRadio"] label:has(input:checked) p{color:white!important}
    .auth-wrap{margin:2.5rem auto!important}.auth-brand{margin-bottom:1.25rem}.auth-copy{text-align:center;margin-bottom:1.25rem}.auth-copy .eyebrow{margin-bottom:.45rem}.auth-copy h2{margin:.15rem 0 .55rem;font-size:2rem}.auth-copy p{max-width:390px;margin:0 auto}.auth-wrap [data-testid="stForm"]{border:0;padding:0}.auth-wrap [data-testid="stTextInput"]{margin-bottom:.75rem}.auth-wrap [data-testid="stFormSubmitButton"]>button{margin-top:.25rem}.auth-signup{text-align:center;margin:1.1rem 0 .55rem}@media(max-width:640px){.auth-wrap{margin:1rem auto!important;padding:1.35rem!important}.auth-copy h2{font-size:1.75rem}}
    </style>""", unsafe_allow_html=True)
    st.markdown(
        """
        <style>
        .block-container {
            max-width: 1280px;
            padding: 2rem clamp(1rem, 4vw, 3rem) 4rem;
        }
        .card, .hero, .topbar {
            box-shadow: 0 8px 24px rgba(24, 53, 45, .045);
        }
        .card {
            transition: border-color .2s ease, box-shadow .2s ease;
        }
        .card:hover {
            border-color: #b9cbb0;
            box-shadow: 0 12px 30px rgba(24, 53, 45, .09);
        }
        .login-intro {
            max-width: 620px;
            padding: 1.5rem .75rem;
        }
        .login-intro h1 {
            max-width: 11ch;
            margin: .8rem 0 1rem;
            font-size: clamp(2.6rem, 4vw, 4.2rem);
            line-height: 1.04;
        }
        .login-intro > p {
            max-width: 37rem;
            font-size: 1.02rem;
        }
        .login-intro-features {
            display: grid;
            gap: .65rem;
            margin-top: 1.5rem;
        }
        .login-intro-feature {
            display: grid;
            grid-template-columns: 2rem 1fr;
            gap: .75rem;
            align-items: start;
            padding: .8rem .9rem;
            border: 1px solid rgba(217, 227, 218, .9);
            border-radius: 16px;
            background: rgba(255, 254, 250, .78);
            backdrop-filter: blur(8px);
        }
        .login-intro-feature > span {
            color: var(--orange);
            font-family: 'DM Mono', monospace;
            font-size: .78rem;
            font-weight: 700;
            padding-top: .15rem;
        }
        .login-intro-feature strong {
            display: block;
            color: var(--ink);
            font-size: .92rem;
        }
        .login-intro-feature small {
            display: block;
            margin-top: .15rem;
            color: var(--muted);
            line-height: 1.45;
        }
        .login-intro-note {
            margin-top: 1rem;
            color: var(--muted);
            font-size: .76rem;
        }
        .stButton > button, [data-testid="stFormSubmitButton"] > button {
            min-height: 2.8rem;
            border: 0;
            border-radius: 999px;
            background: var(--moss);
            color: white;
            transition: background-color .18s ease, transform .18s ease, box-shadow .18s ease;
        }
        .stButton > button:hover, [data-testid="stFormSubmitButton"] > button:hover {
            background: var(--orange);
            transform: translateY(-1px);
            box-shadow: 0 6px 16px rgba(31, 96, 71, .18);
        }
        .stButton > button p, [data-testid="stFormSubmitButton"] > button p {
            color: inherit;
        }
        .stButton > button:focus-visible, [data-testid="stFormSubmitButton"] > button:focus-visible {
            outline: 3px solid #ef8057;
            outline-offset: 3px;
        }
        .stApp:has(.auth-copy) {
            background:
                linear-gradient(rgba(247, 249, 242, .48), rgba(247, 249, 242, .58)),
                url("/app/static/paddy-field-bg.png") center / cover no-repeat;
        }
        .stApp:has(.auth-copy) [data-testid="stAppViewContainer"] {
            background: transparent;
        }
        .stApp:has(.auth-copy) div[data-testid="stVerticalBlock"]:has(.auth-copy):not(:has(div[data-testid="stVerticalBlock"] .auth-copy)) {
            background: var(--paper);
            border-color: rgba(217, 227, 218, .9);
            border-radius: 28px;
            box-shadow: 0 24px 70px rgba(27, 56, 47, .12);
        }
        .topbar {
            border-color: var(--line);
            box-shadow: 0 8px 26px rgba(27, 56, 47, .07);
        }
        div[data-testid="stRadio"] > div[role="radiogroup"] {
            width: 100%;
            gap: .35rem;
            padding: .4rem;
            border: 1px solid var(--line);
            border-radius: 18px;
            background: #eaf0e8;
        }
        div[data-testid="stRadio"] label {
            flex: 1 1 auto;
            justify-content: center;
            padding: .65rem .9rem !important;
            font-size: .82rem !important;
            font-weight: 700 !important;
        }
        .st-key-app-navigation div[data-testid="stRadio"] label[data-baseweb="radio"] > div:first-child {
            display: none;
        }
        div[data-testid="stRadio"] label:has(input:checked) {
            background: var(--moss);
            color: white !important;
            box-shadow: 0 3px 10px rgba(40, 97, 73, .2);
        }
        div[data-testid="stRadio"] label:has(input:checked) p {
            color: white !important;
        }
        [data-testid="stTextInput"] input,
        [data-testid="stSelectbox"] [role="combobox"] {
            border-radius: 12px;
        }
        [data-testid="stExpander"], [data-testid="stAlert"] {
            border-radius: 16px;
        }
        @media (max-width: 760px) {
            .block-container {
                width: auto;
                padding: 1.25rem 1rem 2.5rem;
            }
            .login-intro {
                padding: .5rem 0 1rem;
            }
            .login-intro h1 {
                font-size: clamp(2.2rem, 9vw, 3rem);
            }
            .topbar {
                flex-wrap: wrap;
                gap: .65rem;
                margin-bottom: 1.25rem;
            }
            .topbar-user {
                white-space: normal;
            }
            .hero {
                padding: 1.5rem;
            }
            div[data-testid="stRadio"] > div[role="radiogroup"] {
                justify-content: flex-start;
            }
            div[data-testid="stRadio"] label {
                flex: 1 1 30%;
                padding: .55rem .6rem !important;
            }
        }
        @media (prefers-reduced-motion: reduce) {
            *, *::before, *::after {
                transition-duration: .01ms !important;
                scroll-behavior: auto !important;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    if st.session_state.get("dark_mode"):
        st.markdown(
            """
            <style>
            :root {
                --ink: #e8f0e9;
                --muted: #b5c4b8;
                --cream: #101914;
                --paper: #1b2921;
                --moss: #397451;
                --lime: #334b39;
                --orange: #e99a76;
                --line: #35483c;
            }
            .stApp, [data-testid="stAppViewContainer"] {
                background: var(--cream) !important;
                color: var(--ink) !important;
            }
            h1, h2, h3, label, [data-testid="stWidgetLabel"] {
                color: var(--ink) !important;
            }
            .card, .hero, .topbar, .auth-wrap,
            [data-testid="stVerticalBlockBorderWrapper"] {
                background: var(--paper) !important;
                border-color: var(--line) !important;
                color: var(--ink) !important;
            }
            .login-intro-feature {
                background: #223129 !important;
                border-color: var(--line) !important;
            }
            .login-intro-feature strong, .login-intro-feature small {
                color: var(--ink) !important;
            }
            .stApp:has(.auth-copy) {
                background:
                    linear-gradient(rgba(16, 25, 20, .84), rgba(16, 25, 20, .88)),
                    url("/app/static/paddy-field-bg.png") center / cover no-repeat !important;
            }
            [data-testid="stTextInput"] input,
            [data-testid="stTextArea"] textarea,
            [data-testid="stSelectbox"] [role="combobox"],
            [data-baseweb="select"] > div {
                background: #223129 !important;
                color: var(--ink) !important;
                border-color: #465b4d !important;
            }
            [data-testid="stRadio"] > div[role="radiogroup"] {
                background: #223129 !important;
                border-color: var(--line) !important;
            }
            [data-testid="stRadio"] label:not(:has(input:checked)) {
                color: var(--muted) !important;
            }
            [data-testid="stAlert"] {
                background: #223129 !important;
                color: var(--ink) !important;
                border-color: var(--line) !important;
            }
            [data-testid="stExpander"] {
                background: var(--paper) !important;
                border-color: var(--line) !important;
            }
            .pill, .icon-tile, .confidence {
                background: var(--lime) !important;
                color: var(--ink) !important;
            }
            [data-testid="stSidebar"] {
                background: #17231c !important;
            }
            </style>
            """,
            unsafe_allow_html=True,
        )

def auth_header(): st.markdown('<div class="auth-brand"><span>🌾</span>paddycare</div>', unsafe_allow_html=True)

def login(email, password):
    return db.verify_user(email, password)

def diagnosis_history(email):
    return db.get_user_history(email)

def page_header(eyebrow,title,description=""): st.markdown(f'<div class="eyebrow">{eyebrow}</div><h1>{title}</h1><p>{description}</p>',unsafe_allow_html=True)

def sync_screen_navigation():
    st.session_state.screen = st.session_state.screen_navigation

def navigate_home_section(section_id):
    st.session_state.screen = "FARMER_HOME"
    st.session_state.home_section = section_id

def pick_disease(photo,ids):
    if ids:
        if "spots" in ids or "panicle" in ids:return DISEASES[0]
        if "sheath" in ids:return DISEASES[2]
        if "yellowing" in ids:return DISEASES[1]
    return DISEASES[0] if not photo else DISEASES[hashlib.sha256(photo.getvalue()).digest()[0]%len(DISEASES)]
def disease_card(d):
    r=d["risk"].lower(); st.markdown(f'<div class="card"><span class="pill">{d["risk"]} risk</span><span class="pill">{d["malay"]}</span><h3>{d["icon"]} {d["name"]}</h3><p>{d["causes"]}</p><div class="alert-{r}"><b>Look for:</b> {d["symptoms"][0]}</div></div>',unsafe_allow_html=True)

def load_screen(filename):
    spec=spec_from_file_location("paddycare_"+filename[:-3],Path(__file__).parent/"screens"/filename); mod=module_from_spec(spec); spec.loader.exec_module(mod); return mod

# backward_chaining for next phase (jic)
CTX = {
    "page_header": page_header,
    "auth_header": auth_header,
    "login": login,
    "register_user": db.register_user,
    "update_user_profile": db.update_user_profile,
    "diagnosis_history": diagnosis_history,
    "save_diagnosis": db.save_diagnosis,
    "pick_disease": pick_disease,
    "disease_card": disease_card,
    "USERS": USERS,
    "DISEASES": DISEASES,
    "CHECKLIST": CHECKLIST,
    "forward_chaining": ie.forward_chaining,
    "backward_chaining": ie.backward_chaining,
}
FILES={"LOGIN_PAGE":"LOGIN_PAGE.py","SIGNUP_PAGE":"SIGNUP_PAGE.py","FARMER_HOME":"FARMER_HOME.py","SYMPTOMS_CHECKLIST":"SYMPTOMS_CHECKLIST.py","RESULT_PAGE":"RESULT_PAGE.py","DISEASE_LIBRARY":"DISEASE_LIBRARY.py","PROFILE_SETTINGS":"PROFILE_SETTINGS.py","DIAGNOSIS_HISTORY":"DIAGNOSIS_HISTORY.py"}
SCREENS={key:load_screen(file) for key,file in FILES.items()}
if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = False
st.markdown('<div style="height:2.5rem"></div>', unsafe_allow_html=True)
theme_col, _ = st.columns([2, 9])
with theme_col:
    st.toggle("Dark mode", key="dark_mode")
inject_css()

if "authenticated" not in st.session_state: st.session_state.authenticated=False
if "auth_screen" not in st.session_state: st.session_state.auth_screen="LOGIN_PAGE"
if "screen" not in st.session_state: st.session_state.screen="FARMER_HOME"
if not st.session_state.authenticated:
    SCREENS[st.session_state.auth_screen].render(CTX); st.stop()

user=st.session_state.user
if user["role"] != "Farmer":
    st.session_state.authenticated=False
    st.rerun()
allowed=["FARMER_HOME","SYMPTOMS_CHECKLIST","RESULT_PAGE","DISEASE_LIBRARY","PROFILE_SETTINGS","DIAGNOSIS_HISTORY"]
if st.session_state.screen not in allowed: st.session_state.screen=allowed[0]
navigation_screens = [screen for screen in allowed if screen != "FARMER_HOME"]
NAV_LABELS = {
    "SYMPTOMS_CHECKLIST": "Check symptoms",
    "RESULT_PAGE": "Results",
    "DISEASE_LIBRARY": "Disease library",
    "PROFILE_SETTINGS": "Profile",
    "DIAGNOSIS_HISTORY": "History",
}
if st.session_state.screen == "FARMER_HOME":
    st.session_state.screen_navigation = None
else:
    st.session_state.screen_navigation = st.session_state.screen

header_col, logout_col = st.columns([10, 1])
with header_col:
    st.markdown('<div class="topbar"><div class="brand"><span class="brand-mark">🌾</span>paddycare</div><div style="flex:1"></div><div class="topbar-user"><b>'+user["name"]+'</b><br>'+user["role"]+' · '+user["farm"]+'</div></div>',unsafe_allow_html=True)
with logout_col:
    if st.button("Log out", use_container_width=True, key="logout_button"):
        st.session_state.authenticated=False
        st.rerun()
_, navigation_col, _ = st.columns([0.5, 11, 0.5])
with navigation_col:
    with st.container(key="main-navigation"):
        home_menu_col, screen_navigation_col = st.columns([1, 5])
        with home_menu_col:
            home_sections = [
                ("Farmer dashboard", "farmer_dashboard"),
                ("Local conditions", "local_conditions"),
                ("How it works", "how_it_works"),
                ("Video guide", "video_guide"),
                ("Your activity", "your_activity"),
                ("Quick actions", "quick_actions"),
                ("Recent activity", "recent_activity"),
            ]
            home_links = []
            for label, section_id in home_sections:
                home_links.append(
                    f'<a href="#{section_id}" data-home-section="{section_id}" class="home-menu-link">{label}</a>'
                )
            home_state_class = (
                " home-menu-current"
                if st.session_state.screen == "FARMER_HOME"
                else ""
            )
            st.markdown(
                """
            <style>
                html { scroll-behavior: smooth; }
                div[data-testid="stVerticalBlock"] > div { overflow: visible !important; }
                .st-key-main-navigation div[data-testid="stHorizontalBlock"] {
                    align-items: center;
                    gap: .3rem;
                    padding: .35rem;
                    border: 1px solid var(--line);
                    border-radius: 18px;
                    background: #eaf0e8;
                }
                .st-key-main-navigation .st-key-home-menu-actions {
                    position: fixed !important;
                    top: 0 !important;
                    left: -10000px !important;
                    width: 1px !important;
                    height: 1px !important;
                    overflow: hidden !important;
                }
                .st-key-main-navigation [data-testid="stColumn"]:first-child [data-testid="stElementContainer"] {
                    min-height: 52px;
                }
                .st-key-main-navigation .st-key-app-navigation div[data-testid="stRadio"] > div[role="radiogroup"] {
                    width: 100%;
                    gap: .25rem;
                    padding: 0;
                    border: 0;
                    background: transparent;
                    flex-wrap: nowrap;
                    overflow-x: auto;
                }
                .st-key-main-navigation .st-key-app-navigation [data-testid="stRadio"] {
                    width: 100%;
                }
                .st-key-main-navigation .st-key-app-navigation div[data-testid="stRadio"] label {
                    flex: 1 1 0;
                    min-width: 0;
                    min-height: 52px;
                    margin-right: 0 !important;
                    padding: .65rem .35rem !important;
                    border: 1px solid var(--line);
                    border-radius: 999px !important;
                    background: #f8faf5;
                    font-size: .85rem !important;
                    white-space: nowrap;
                }
                .st-key-main-navigation .st-key-app-navigation div[data-testid="stRadio"] label:not(:has(input:checked)),
                .st-key-main-navigation .st-key-app-navigation div[data-testid="stRadio"] label:not(:has(input:checked)) p {
                    color: var(--ink) !important;
                }
                .st-key-main-navigation .st-key-app-navigation div[data-testid="stRadio"] label:has(input:checked) {
                    background: var(--moss);
                    border-color: var(--moss);
                    color: #fff !important;
                    box-shadow: 0 3px 10px rgba(40, 97, 73, .2);
                }
                .st-key-main-navigation .st-key-app-navigation div[data-testid="stRadio"] label:has(input:checked) p {
                    color: #fff !important;
                }
                .home-menu {
                    position: relative;
                    z-index: 9999;
                    display: flex;
                    width: 100%;
                    height: 52px;
                    justify-content: center;
                }
                .st-key-main-navigation .st-key-app-navigation [data-testid="stElementContainer"] {
                    width: 100%;
                }
                .home-menu-label {
                    position: relative;
                    display: flex;
                    width: 100%;
                    height: 52px;
                    align-items: center;
                    justify-content: center;
                    padding: .65rem .35rem;
                    border: 1px solid var(--line);
                    border-radius: 999px;
                    background: #f8faf5;
                    color: var(--ink);
                    font-size: .85rem;
                    font-weight: 700;
                    cursor: default;
                    text-align: center;
                    white-space: nowrap;
                    box-sizing: border-box;
                }
                .home-menu-label.home-menu-current {
                    background: var(--moss);
                    color: #fff;
                    border-color: var(--moss);
                    box-shadow: 0 3px 10px rgba(40, 97, 73, .2);
                }
                .home-menu:hover .home-menu-label:not(.home-menu-current),
                .home-menu:focus-within .home-menu-label:not(.home-menu-current) {
                    background: #edf5dd;
                    border-color: #b9cbb0;
                    color: var(--moss);
                }
                .st-key-main-navigation .st-key-app-navigation div[data-testid="stRadio"] label:not(:has(input:checked)):hover {
                    background: #edf5dd;
                    border-color: #b9cbb0;
                    color: var(--moss) !important;
                }
                .home-menu-label::after {
                    position: absolute;
                    right: .75rem;
                    bottom: .45rem;
                    left: .75rem;
                    height: 2px;
                    background: var(--moss);
                    content: "";
                    transform: scaleX(0);
                    transform-origin: left;
                    transition: transform .18s ease;
                }
                .home-menu-label.home-menu-current::after {
                    background: var(--lime);
                }
                .home-menu:hover .home-menu-label::after,
                .home-menu:focus-within .home-menu-label::after {
                    transform: scaleX(1);
                }
                .home-menu-dropdown {
                    position: absolute;
                    top: 100%;
                    left: 0;
                    z-index: 9999;
                    display: none;
                    min-width: 14rem;
                    padding: .45rem;
                    border: 1px solid #e6ece7;
                    border-radius: 12px;
                    background: #fff;
                    box-shadow: 0 12px 30px rgba(27, 56, 47, .14);
                }
                .home-menu:hover .home-menu-dropdown,
                .home-menu:focus-within .home-menu-dropdown {
                    display: block;
                }
                .home-menu-link {
                    display: block;
                    padding: .62rem .75rem;
                    border-radius: 8px;
                    color: var(--ink) !important;
                    font-size: .84rem;
                    text-decoration: none !important;
                    white-space: nowrap;
                }
                .home-menu-link:hover,
                .home-menu-link:focus-visible {
                    background: #f0f5eb;
                    color: var(--moss) !important;
                }
            </style>
            <div class="home-menu">
            """
                + f'<span class="home-menu-label{home_state_class}" tabindex="0">Home</span>'
                + """
                <div class="home-menu-dropdown">
            """
            + "".join(home_links)
            + """
                </div>
            </div>
            """,
                unsafe_allow_html=True,
            )
        with screen_navigation_col:
            with st.container(key="app-navigation"):
                st.radio(
                    "Navigate",
                    navigation_screens,
                    index=(
                        navigation_screens.index(st.session_state.screen_navigation)
                        if st.session_state.screen_navigation in navigation_screens
                        else None
                    ),
                    horizontal=True,
                    label_visibility="collapsed",
                    format_func=lambda screen: NAV_LABELS[screen],
                    key="screen_navigation",
                    on_change=sync_screen_navigation,
                )
        with st.container(key="home-menu-actions"):
            for label, section_id in home_sections:
                st.button(
                    label,
                    key=f"home-menu-{section_id}",
                    on_click=navigate_home_section,
                    args=(section_id,),
                )
        components.html(
            """
            <script>
                const parentDocument = window.parent.document;
                if (!parentDocument.__paddyHomeNavigationBound) {
                    parentDocument.addEventListener("click", (event) => {
                        const link = event.target.closest(".home-menu-link");
                        if (!link) return;

                        event.preventDefault();
                        const sectionId = link.dataset.homeSection;
                        const target = parentDocument.getElementById(sectionId);
                        if (target) {
                            target.scrollIntoView({ behavior: "smooth", block: "start" });
                            window.parent.history.replaceState(null, "", "#" + sectionId);
                            return;
                        }

                        const action = parentDocument.querySelector(
                            ".st-key-home-menu-" + sectionId + " button"
                        );
                        if (action) action.click();
                    });
                    parentDocument.__paddyHomeNavigationBound = true;
                }
            </script>
            """,
            height=0,
        )
SCREENS[st.session_state.screen].render(CTX,user)
st.markdown('<div style="text-align:center;color:#64766a;font-size:.75rem;margin-top:4rem">PaddyCare · Observe early, act carefully, grow stronger.</div>',unsafe_allow_html=True)