from importlib.util import module_from_spec, spec_from_file_location
from html import escape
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
    :root{--ink:#1b382f;--muted:#62766b;--cream:#f4f6f0;--paper:#fffefa;--moss:#286149;--lime:#dcebb4;--orange:#cd744e;--line:#d9e3da;--risk-high:#d94841;--risk-medium:#d99a18;--risk-low:#448a50;--risk-unidentified:#a82020}
    html,body,[class*="css"]{font-family:Manrope,sans-serif}.stApp{background:var(--cream);color:var(--ink)}[data-testid="stHeader"]{background:transparent}[data-testid="stSidebar"]{background:#194b3a}[data-testid="stSidebar"] *{color:#f5f6e9!important}.block-container{padding:2rem 5vw 4rem;max-width:1500px}h1,h2,h3{color:var(--ink);letter-spacing:-.04em}h1{font-size:clamp(2.5rem,5vw,5rem);line-height:.98;font-weight:800}p{color:var(--muted);line-height:1.65}.eyebrow{color:var(--orange);font-family:'DM Mono',monospace;text-transform:uppercase;letter-spacing:.13em;font-size:.73rem}.mono{font-family:'DM Mono',monospace;font-size:.74rem;color:var(--muted)}.brand{font-size:1.25rem;font-weight:800;margin:.2rem 0 2.2rem}.brand-mark{display:inline-grid;place-items:center;background:var(--lime);color:var(--ink);width:2rem;height:2rem;border-radius:12px 12px 12px 4px;margin-right:.45rem}.hero,.card{background:var(--paper);border:1px solid var(--line);border-radius:22px;padding:1.3rem}.hero{padding:3rem;min-height:230px}.section-label{margin:2.7rem 0 1rem}.card h3{margin:.2rem 0 .35rem}.icon-tile{width:3rem;height:3rem;display:grid;place-items:center;background:var(--lime);border-radius:14px 14px 14px 4px;font-size:1.4rem}.pill{display:inline-block;background:#edf5dd;border-radius:100px;padding:.4rem .75rem;color:var(--moss);font-size:.73rem;font-weight:800;margin:.15rem .2rem .15rem 0}.metric{font-size:2rem;color:var(--moss);font-weight:800}.metric-label{font-size:.8rem;color:var(--muted)}.auth-wrap{max-width:510px;margin:4rem auto;background:var(--paper);border:1px solid var(--line);border-radius:28px;padding:2rem 2.2rem}.auth-brand{text-align:center;font-size:1.35rem;font-weight:800;margin-bottom:1.7rem}.auth-brand span{background:var(--lime);border-radius:13px;padding:.5rem;margin-right:.4rem}.result-head{background:var(--moss);border-radius:22px;padding:1.4rem;color:white}.result-head h2,.result-head p,.result-head .mono{color:white}.confidence{display:inline-block;background:var(--lime);color:var(--ink);border-radius:100px;padding:.35rem .7rem;font-size:.73rem;font-weight:800}    .care-chip{background:#edf4df;border-radius:12px;padding:.8rem;min-height:85px}.care-chip strong{display:block;color:var(--moss);font-size:.78rem}.care-chip span{color:var(--ink);font-size:.8rem}.safety{border-left:4px solid var(--orange);background:#fff0e9;padding:1rem;border-radius:0 14px 14px 0}.alert-high,.alert-medium,.alert-low{padding:1rem;border-radius:0 14px 14px 0}.alert-high{background:#fff0e9;border-left:4px solid var(--risk-high)}.alert-medium{background:#fff6dc;border-left:4px solid var(--risk-medium)}.alert-low{background:#eaf4e8;border-left:4px solid var(--risk-low)}.risk-badge{display:inline-block;border-radius:100px;padding:.4rem .75rem;color:#fff;font-size:.73rem;font-weight:800;white-space:nowrap}.risk-badge.risk-high{background:var(--risk-high)}.risk-badge.risk-medium{background:var(--risk-medium)}.risk-badge.risk-low{background:var(--risk-low)}.risk-badge.risk-unidentified{background:var(--risk-unidentified)}.risk-badge.risk-unrated{background:#64766a}.disease-card{min-height:100%;border-width:1px;margin-bottom:1rem}.disease-card.risk-high{border-color:var(--risk-high);background:#fff7f4}.disease-card.risk-medium{border-color:var(--risk-medium);background:#fffaf0}.disease-card.risk-low{border-color:var(--risk-low);background:#f5faf3}.disease-card.risk-unidentified{border-color:var(--risk-unidentified);background:#fff3f3}.history-guidance{margin-top:1rem;padding:1rem;border-radius:14px;background:#edf4df}.history-guidance h4{margin:0 0 .45rem;color:var(--moss);font-size:.82rem;letter-spacing:.08em}.history-guidance ul{margin:.25rem 0 0;padding-left:1.2rem}.history-guidance li{margin:.3rem 0;color:var(--ink);font-size:.86rem}.history-guidance.risk-unidentified{border-left:4px solid var(--risk-unidentified);background:#fff0f0}.history-guidance.risk-unidentified h4{color:var(--risk-unidentified)}.stButton>button{background:var(--moss);color:white;border:0;border-radius:100px;font-weight:800}.stButton>button:hover{background:var(--orange);color:white}div[data-testid="stFileUploader"]{background:#eef5df;border:2px dashed #9abb77;border-radius:18px}
    .topbar{background:var(--paper);border:1px solid var(--line);border-radius:18px;padding:.65rem 1rem;margin-bottom:2rem;display:flex;align-items:center;gap:1rem}.topbar .brand{margin:0;white-space:nowrap}.topbar-user{text-align:right;white-space:nowrap;font-size:.78rem;color:var(--muted)}
    div[data-testid="stRadio"] > div{gap:.25rem;display:flex;flex-wrap:wrap}div[data-testid="stRadio"] label{background:transparent;border-radius:999px;padding:.55rem .8rem!important;color:var(--muted)!important;font-size:.78rem!important;transition:.2s}div[data-testid="stRadio"] label:hover{background:#edf5dd;color:var(--moss)!important}div[data-testid="stRadio"] label:has(input:checked){background:var(--moss);color:white!important}div[data-testid="stRadio"] label:has(input:checked) p{color:white!important}
    .auth-wrap{margin:2.5rem auto!important}.auth-brand{margin-bottom:1.25rem}.auth-copy{text-align:center;margin-bottom:1.25rem}.auth-copy .eyebrow{margin-bottom:.45rem}.auth-copy h2{margin:.15rem 0 .55rem;font-size:2rem}.auth-copy p{max-width:390px;margin:0 auto}.auth-wrap [data-testid="stForm"]{border:0;padding:0}.auth-wrap [data-testid="stTextInput"]{margin-bottom:.75rem}.auth-wrap [data-testid="stFormSubmitButton"]>button{margin-top:.25rem}.auth-signup{text-align:center;margin:1.1rem 0 .55rem}@media(max-width:640px){.auth-wrap{margin:1rem auto!important;padding:1.35rem!important}.auth-copy h2{font-size:1.75rem}}
    </style>""", unsafe_allow_html=True)
    st.markdown(
        """
        <style>
        .block-container {
            max-width: 1280px;
            padding: 1rem clamp(1rem, 4vw, 3rem) 4rem;
        }
        .st-key-dark_mode {
            position: relative;
            z-index: 999991;
        }
        [data-testid="stFileUploader"] [data-testid="stWidgetLabel"] {
            width: 100%;
            text-align: center;
        }
        .st-key-checklist_field_photo [data-testid="stWidgetLabel"] {
            width: 100%;
            text-align: center !important;
        }
        .st-key-checklist_field_photo [data-testid="stWidgetLabel"] * {
            text-align: center !important;
        }
        .st-key-login_email [data-testid="InputInstructions"],
        .st-key-login_password [data-testid="InputInstructions"] {
            display: none !important;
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
            padding: .25rem .75rem 1.5rem;
            transform: translateY(-.5rem);
        }
        .st-key-login-card {
            margin-top: clamp(1.5rem, 4vw, 3.75rem);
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
        .result-head {
            min-height: 0;
            padding: clamp(1.25rem, 3vw, 2rem);
            margin-bottom: 1.25rem;
        }
        .result-head-top {
            display: flex;
            align-items: flex-start;
            justify-content: space-between;
            gap: 1rem;
        }
        .result-head h2 {
            margin: 0 0 .45rem;
            font-size: clamp(1.5rem, 2.8vw, 2.25rem);
            line-height: 1.12;
        }
        .result-head .mono {
            color: rgba(255, 255, 255, .8);
        }
        .result-head .risk-badge {
            flex: 0 0 auto;
        }
        .result-head p {
            margin: .8rem 0 0;
        }
        .result-head-meta {
            display: flex;
            flex-wrap: wrap;
            gap: .45rem;
            margin-top: .9rem;
        }
        .result-head-meta span {
            padding: .35rem .65rem;
            border: 1px solid rgba(255, 255, 255, .25);
            border-radius: 999px;
            color: white;
            font-size: .72rem;
        }
        .result-card {
            height: auto;
            margin-bottom: 1rem;
        }
        .result-input-grid {
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: .65rem;
            margin-top: .85rem;
        }
        .result-input-tile {
            padding: .8rem;
            border: 1px solid var(--line);
            border-radius: 14px;
            background: var(--cream);
        }
        .result-input-tile:last-child:nth-child(odd) {
            grid-column: 1 / -1;
        }
        .result-input-tile span {
            display: block;
            margin-bottom: .3rem;
            color: var(--muted);
            font-size: .7rem;
        }
        .result-input-tile strong {
            color: var(--ink);
            font-size: .85rem;
        }
        .result-match-profile {
            margin-top: 1rem;
            padding-top: 1rem;
            border-top: 1px solid var(--line);
        }
        .result-match-profile h4 {
            margin: 0 0 .45rem;
            color: var(--moss);
            font-size: .95rem;
        }
        .result-match-profile p {
            margin: .35rem 0 0;
            font-size: .86rem;
        }
        .result-match-profile .result-cause {
            font-size: .78rem;
        }
        .result-empty-profile {
            grid-column: 1 / -1;
            margin: .25rem 0;
        }
        .result-rules-card {
            margin-bottom: 1.5rem;
        }
        .result-rules-heading {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 1rem;
        }
        .result-rules-heading h3 {
            margin: 0;
        }
        .result-rules-badge {
            flex: 0 0 auto;
            padding: .4rem .7rem;
            border-radius: 999px;
            background: #edf5dd;
            color: var(--moss);
            font-size: .72rem;
            font-weight: 800;
        }
        .result-rules-context {
            margin: .65rem 0 1rem;
        }
        .result-rule-list {
            display: grid;
            gap: .55rem;
        }
        .result-rule {
            padding: .75rem .85rem;
            border-left: 3px solid var(--moss);
            border-radius: 0 12px 12px 0;
            background: var(--cream);
            color: var(--ink);
            font-size: .82rem;
            line-height: 1.55;
        }
        .result-rule-id {
            color: var(--moss);
            font-family: 'DM Mono', monospace;
            font-size: .75rem;
            font-weight: 700;
        }
        .result-photo-placeholder {
            min-height: 17rem;
            display: grid;
            place-content: center;
            justify-items: center;
            gap: .75rem;
            padding: 1rem;
            border-radius: 14px;
            background: var(--lime);
            text-align: center;
        }
        .result-photo-placeholder span {
            font-size: 5rem;
        }
        .result-photo-placeholder p {
            margin: 0;
        }
        .result-card h3 {
            margin-top: 0;
        }
        .result-action-card {
            height: 100%;
            min-height: 9rem;
        }
        .result-action-card p {
            margin-bottom: 0;
        }
        .result-section {
            margin: 2rem 0 1rem;
        }
        .dashboard-summary-heading {
            margin: 1.75rem 0 .85rem;
        }
        .dashboard-summary-card {
            min-height: 12rem;
            height: 12rem;
            box-sizing: border-box;
            padding: 1rem;
            border-top: 3px solid var(--moss);
            display: grid;
            grid-template-rows: 2.35rem 3.6rem 2.4rem;
            align-content: center;
            gap: .35rem;
        }
        .dashboard-summary-card.dashboard-summary-alert {
            border-top-color: var(--risk-high);
        }
        .dashboard-summary-icon {
            width: 2.35rem;
            height: 2.35rem;
            display: grid;
            place-items: center;
            border-radius: 12px;
            background: #edf5dd;
            color: var(--moss);
            font-size: 1.1rem;
        }
        .dashboard-summary-alert .dashboard-summary-icon {
            background: #fff0e9;
            color: var(--risk-high);
        }
        .dashboard-summary-alert .metric {
            color: var(--risk-high);
        }
        .dashboard-summary-head {
            display: flex;
            min-width: 0;
            align-items: center;
            gap: .7rem;
        }
        .dashboard-summary-card .metric {
            margin: 0;
            font-size: 1.55rem;
            line-height: 1.15;
            display: -webkit-box;
            -webkit-box-orient: vertical;
            -webkit-line-clamp: 2;
            overflow: hidden;
            overflow-wrap: anywhere;
        }
        .dashboard-summary-card .metric-label {
            font-size: .8rem;
            font-weight: 700;
            letter-spacing: .04em;
            line-height: 1.2;
            text-transform: uppercase;
        }
        .dashboard-summary-card p {
            display: -webkit-box;
            margin: 0;
            font-size: .85rem;
            line-height: 1.45;
            -webkit-box-orient: vertical;
            -webkit-line-clamp: 2;
            overflow: hidden;
        }
        .dashboard-hero {
            position: relative;
            display: grid;
            grid-template-columns: minmax(0, 1.35fr) minmax(12rem, .65fr);
            align-items: center;
            gap: 2rem;
            overflow: hidden;
            margin: .75rem 0 1.75rem;
            padding: clamp(1.5rem, 4vw, 3rem);
            border: 1px solid rgba(255, 255, 255, .16);
            border-radius: 24px;
            background: linear-gradient(125deg, #194b3a 0%, #286149 65%, #3b7351 100%);
            color: #fff;
            box-shadow: 0 16px 36px rgba(27, 56, 47, .15);
        }
        .dashboard-hero::before {
            position: absolute;
            top: -7rem;
            right: -4rem;
            width: 15rem;
            height: 15rem;
            border-radius: 50%;
            background: rgba(220, 235, 180, .12);
            content: "";
            pointer-events: none;
        }
        .dashboard-hero-copy,
        .dashboard-hero-art {
            position: relative;
            z-index: 1;
        }
        .dashboard-hero .eyebrow {
            color: #dcebb4;
        }
        .stApp:has(#farmer_dashboard) .eyebrow,
        .dashboard-step-number,
        .dashboard-hero-art small {
            font-family: "Source Sans", sans-serif;
        }
        .stApp:has(#farmer_dashboard) .eyebrow {
            font-size: .78rem;
            letter-spacing: .08em;
        }
        .dashboard-hero h2 {
            max-width: 15ch;
            margin: .7rem 0 .6rem;
            color: #fff;
            font-size: clamp(1.9rem, 3vw, 2.4rem);
            line-height: 1.08;
        }
        .dashboard-hero p {
            max-width: 42rem;
            margin: 0;
            color: rgba(255, 255, 255, .82);
            font-size: .9rem;
        }
        .dashboard-hero-art {
            display: grid;
            min-height: 11rem;
            place-items: center;
            align-content: center;
            gap: .35rem;
            border: 1px solid rgba(255, 255, 255, .2);
            border-radius: 20px;
            background: rgba(255, 255, 255, .08);
        }
        .dashboard-hero-art span {
            font-size: 5rem;
            line-height: 1;
        }
        .dashboard-hero-art small {
            color: rgba(255, 255, 255, .8);
            font-family: Manrope, sans-serif;
            font-size: .78rem;
            letter-spacing: .06em;
        }
        .dashboard-section-heading {
            margin: 2.2rem 0 .9rem;
        }
        .dashboard-section-heading h2 {
            margin: .25rem 0 0;
            font-size: 1.65rem;
        }
        .dashboard-step-card {
            display: flex;
            height: 14rem;
            flex-direction: column;
            padding: 1.2rem 1.25rem;
            border: 1px solid var(--line);
            border-radius: 18px;
            background: var(--paper);
            box-shadow: 0 8px 24px rgba(24, 53, 45, .045);
        }
        .dashboard-step-head {
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: .85rem;
        }
        .dashboard-step-number {
            color: var(--orange);
            font-family: Manrope, sans-serif;
            font-size: .78rem;
            font-weight: 700;
            letter-spacing: .06em;
        }
        .dashboard-step-icon {
            display: grid;
            width: 2.8rem;
            height: 2.8rem;
            place-items: center;
            border-radius: 14px;
            background: var(--lime);
            font-size: 1.2rem;
        }
        .dashboard-step-card h3 {
            margin: 0 0 .4rem;
            font-size: 1rem;
        }
        .dashboard-step-card p {
            display: -webkit-box;
            margin: 0;
            overflow: hidden;
            font-size: .9rem;
            line-height: 1.5;
            -webkit-box-orient: vertical;
            -webkit-line-clamp: 4;
        }
        .dashboard-video-card {
            display: grid;
            grid-template-columns: 3rem 1fr;
            align-items: start;
            gap: 1rem;
            padding: 1.2rem 1.3rem;
            border: 1px solid var(--line);
            border-radius: 18px;
            background: var(--paper);
            box-shadow: 0 8px 24px rgba(24, 53, 45, .045);
        }
        .dashboard-video-icon {
            display: grid;
            width: 2.8rem;
            height: 2.8rem;
            place-items: center;
            border-radius: 14px;
            background: var(--lime);
            font-size: 1.25rem;
        }
        .dashboard-video-card h3 {
            margin: 0 0 .3rem;
            font-size: 1rem;
        }
        .dashboard-video-card p {
            margin: 0;
            font-size: .9rem;
        }
        .dashboard-action-card {
            min-height: 11rem;
            height: 100%;
            padding: 1.2rem;
        }
        .dashboard-action-card h3 {
            margin: .85rem 0 .35rem;
            font-size: 1rem;
        }
        .dashboard-action-card p {
            min-height: 2.8rem;
            margin: 0;
            font-size: .9rem;
        }
        .dashboard-weather-card {
            height: 100%;
            padding: 1rem 1.1rem;
        }
        .dashboard-weather-card .metric {
            font-size: 1.55rem;
        }
        .stButton > button, [data-testid="stFormSubmitButton"] > button {
            min-height: 2.8rem;
            border: 0;
            border-radius: 999px;
            background: var(--moss);
            color: white;
            font-family: Manrope, sans-serif;
            font-size: .9rem;
            font-weight: 800;
            line-height: 1.2;
            padding: .65rem .9rem;
            transition: background-color .18s ease, transform .18s ease, box-shadow .18s ease;
        }
        .stButton > button:hover, [data-testid="stFormSubmitButton"] > button:hover {
            background: var(--orange);
            transform: translateY(-1px);
            box-shadow: 0 6px 16px rgba(31, 96, 71, .18);
        }
        .stButton > button p, [data-testid="stFormSubmitButton"] > button p {
            color: inherit;
            font-family: inherit;
            font-size: inherit;
            font-weight: inherit;
            margin: 0;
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
        .st-key-topbar {
            background: var(--paper);
            border: 1px solid var(--line);
            border-radius: 18px;
            padding: .35rem .75rem;
            margin-bottom: 1.25rem;
            box-shadow: 0 8px 26px rgba(27, 56, 47, .07);
        }
        .st-key-topbar [data-testid="stVerticalBlock"] {
            gap: 0;
        }
        .st-key-topbar [data-testid="stHorizontalBlock"] {
            align-items: center;
        }
        .st-key-topbar .topbar-user {
            text-align: right;
            white-space: nowrap;
            font-size: .78rem;
            color: var(--muted);
        }
        .st-key-brand_home button {
            background: transparent !important;
            color: var(--ink) !important;
            border: 0 !important;
            border-radius: 12px !important;
            padding: .35rem .5rem !important;
            box-shadow: none !important;
            white-space: nowrap;
        }
        .st-key-brand_home button p {
            color: var(--ink) !important;
            font-size: 1.25rem !important;
            font-weight: 800 !important;
        }
        .st-key-brand_home button:hover {
            background: #edf5dd !important;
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
                padding: .75rem 1rem 2.5rem;
            }
            .login-intro {
                padding: .5rem 0 1rem;
                transform: none;
            }
            .st-key-login-card {
                margin-top: 0;
            }
            .login-intro h1 {
                font-size: clamp(2.2rem, 9vw, 3rem);
            }
            .topbar, .st-key-topbar {
                margin-bottom: 1.25rem;
            }
            .topbar {
                flex-wrap: wrap;
                gap: .65rem;
            }
            .topbar-user, .st-key-topbar .topbar-user {
                white-space: normal;
                text-align: left;
            }
            .hero {
                padding: 1.5rem;
            }
            .dashboard-hero {
                grid-template-columns: 1fr;
                gap: 1.25rem;
                padding: 1.5rem;
            }
            .dashboard-hero-art {
                min-height: 8rem;
                grid-template-columns: auto auto;
            }
            .dashboard-hero-art span {
                font-size: 3.5rem;
            }
            .result-head {
                min-height: 0;
            }
            .result-head-top {
                flex-direction: column;
            }
            .result-rules-heading {
                align-items: flex-start;
                flex-direction: column;
            }
            .result-input-grid {
                grid-template-columns: 1fr;
            }
            .result-input-tile:last-child:nth-child(odd) {
                grid-column: auto;
            }
            .result-photo-placeholder {
                min-height: 12rem;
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
            .dashboard-hero .eyebrow {
                color: #dcebb4 !important;
            }
            .dashboard-hero h2 {
                color: #fff !important;
            }
            .dashboard-summary-card.dashboard-summary-alert {
                border-top-color: var(--risk-high) !important;
            }
            .dashboard-summary-alert .dashboard-summary-icon {
                background: #4b2925 !important;
                color: #ff948b !important;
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
            [data-testid="stExpander"] summary {
                background: var(--paper) !important;
                color: var(--ink) !important;
            }
            [data-testid="stExpander"] summary * {
                color: var(--ink) !important;
            }
            .pill, .icon-tile, .confidence {
                background: var(--lime) !important;
                color: var(--ink) !important;
            }
            .alert-high, .safety {
                background: #392722 !important;
                color: var(--ink) !important;
            }
            .alert-medium {
                background: #3a311f !important;
                color: var(--ink) !important;
            }
            .alert-low {
                background: #223429 !important;
                color: var(--ink) !important;
            }
            [data-testid="stFileUploader"] {
                background: var(--paper) !important;
                border-color: #607765 !important;
                color: var(--ink) !important;
            }
            [data-testid="stFileUploader"] [data-testid="stFileUploaderDropzone"] {
                background: #223129 !important;
                border-color: #77945e !important;
                color: var(--ink) !important;
            }
            [data-testid="stFileUploader"] [data-testid="stFileUploaderDropzone"] * {
                color: var(--ink) !important;
            }
            [data-testid="stFileUploader"] [data-testid="stFileUploaderDropzone"] button {
                background: #334b39 !important;
                border-color: #607765 !important;
            }
            [data-testid="stSidebar"] {
                background: #17231c !important;
            }
            </style>
            """,
            unsafe_allow_html=True,
        )

def auth_header(): st.markdown('<div class="auth-brand"><span>🌾</span>PaddyCare</div>', unsafe_allow_html=True)

def login(email, password):
    return db.verify_user(email, password)

def diagnosis_history(email):
    return db.get_user_history(email)

def page_header(eyebrow,title,description=""): st.markdown(f'<div class="eyebrow">{eyebrow}</div><h1>{title}</h1><p>{description}</p>',unsafe_allow_html=True)

def sync_screen_navigation():
    selected_screen = st.session_state.get("screen_navigation")
    if isinstance(selected_screen, str) and selected_screen in allowed:
        st.session_state.screen = selected_screen

def navigate_home_section(section_id):
    st.session_state.screen = "FARMER_HOME"
    st.session_state.home_section = section_id

def navigate_home():
    st.session_state.screen = "FARMER_HOME"
    st.session_state.home_section = None

def risk_class(risk):
    risk_value = str(risk or "").strip().lower()
    unknown_values = {"unknown", "not identified", "unidentified"}
    if risk_value in unknown_values:
        return "risk-unidentified"
    return {
        "high": "risk-high",
        "medium": "risk-medium",
        "low": "risk-low",
    }.get(risk_value, "risk-unrated")

def risk_label(risk):
    risk_value = str(risk or "").strip().lower()
    if risk_value in {"", "unrated"}:
        return "Unrated"
    if risk_value in {"unknown", "not identified", "unidentified"}:
        return "Unidentified"
    return risk_value.capitalize()

UNRATED_ACTIONS = (
    "Consult a local agricultural officer for confirmation",
)

def pick_disease(photo,ids):
    if ids:
        if "spots" in ids or "panicle" in ids:return DISEASES[0]
        if "sheath" in ids:return DISEASES[2]
        if "yellowing" in ids:return DISEASES[1]
    return DISEASES[0] if not photo else DISEASES[hashlib.sha256(photo.getvalue()).digest()[0]%len(DISEASES)]
def disease_card(d):
    status_class = risk_class(d.get("risk"))
    risk = escape(str(d.get("risk", "Unrated")))
    malay = escape(str(d.get("malay", "")))
    name = escape(str(d.get("name", "Unknown disease")))
    icon = escape(str(d.get("icon", "")))
    causes = escape(str(d.get("causes", "")))
    symptom = escape(str((d.get("symptoms") or ["No symptom details available"])[0]))
    alert_class = {
        "risk-high": "alert-high",
        "risk-medium": "alert-medium",
        "risk-low": "alert-low",
    }.get(status_class, "alert-high")
    st.markdown(
        f'<div class="card disease-card {status_class}">'
        f'<span class="risk-badge {status_class}">{risk} risk</span> '
        f'<span class="pill">{malay}</span><h3>{icon} {name}</h3>'
        f'<p>{causes}</p><div class="{alert_class}"><b>Look for:</b> {symptom}</div></div>',
        unsafe_allow_html=True,
    )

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
    "mark_latest_diagnosis_photo": db.mark_latest_diagnosis_photo,
    "pick_disease": pick_disease,
    "disease_card": disease_card,
    "risk_class": risk_class,
    "risk_label": risk_label,
    "UNRATED_ACTIONS": UNRATED_ACTIONS,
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
st.markdown('<div style="height:.5rem"></div>', unsafe_allow_html=True)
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
if st.session_state.get("screen") not in allowed:
    st.session_state.screen = "FARMER_HOME"
navigation_screens = [screen for screen in allowed if screen != "FARMER_HOME"]
NAV_LABELS = {
    "SYMPTOMS_CHECKLIST": "CHECK SYMPTOMS",
    "RESULT_PAGE": "RESULTS",
    "DISEASE_LIBRARY": "DISEASE LIBRARY",
    "PROFILE_SETTINGS": "PROFILE",
    "DIAGNOSIS_HISTORY": "HISTORY",
}
if st.session_state.screen == "FARMER_HOME":
    st.session_state.screen_navigation = None
elif st.session_state.get("screen_navigation") != st.session_state.screen:
    st.session_state.screen_navigation = st.session_state.screen

header_col, logout_col = st.columns([10, 1])
with header_col:
    with st.container(key="topbar"):
        brand_col, user_info_col = st.columns([1.4, 1])
        with brand_col:
            if st.button("🌾 PaddyCare", key="brand_home"):
                navigate_home()
                st.rerun()
        with user_info_col:
            st.markdown(
                '<div class="topbar-user"><b>'
                + user["name"]
                + "</b><br>"
                + user["role"]
                + " · "
                + user["farm"]
                + "</div>",
                unsafe_allow_html=True,
            )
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
                ("FARMER DASHBOARD", "farmer_dashboard"),
                ("LOCAL CONDITIONS", "local_conditions"),
                ("HOW IT WORKS", "how_it_works"),
                ("VIDEO GUIDE", "video_guide"),
                ("YOUR ACTIVITY", "your_activity"),
                ("QUICK ACTIONS", "quick_actions"),
            ]
            home_links = []
            for label, section_id in home_sections:
                home_links.append(
                    f'<a href="#{section_id}" data-home-section="{section_id}" class="home-menu-link">{label}</a>'
                )
            st.markdown(
                """
            <style>
                html { scroll-behavior: smooth; }
                div[data-testid="stVerticalBlock"] > div { overflow: visible !important; }
                .st-key-main-navigation {
                    text-align: center;
                }
                .st-key-main-navigation [data-testid="stColumn"]:first-child [data-testid="stElementContainer"]:has(style) {
                    display: none !important;
                }
                .st-key-main-navigation div[data-testid="stHorizontalBlock"] {
                    display: inline-flex !important;
                    flex: 0 0 auto !important;
                    align-self: center !important;
                    align-items: center;
                    flex-wrap: nowrap;
                    justify-content: flex-start;
                    margin: 0 auto;
                    width: fit-content !important;
                    gap: 0;
                    padding: 6px;
                    border: 1px solid var(--line);
                    border-radius: 18px;
                    background: var(--paper);
                    overflow: visible;
                }
                .st-key-main-navigation div[data-testid="stHorizontalBlock"]:has(.st-key-home-menu) > div[data-testid="stColumn"]:has(.st-key-home-menu) {
                    flex: 0 0 auto !important;
                    width: max-content !important;
                    min-width: max-content !important;
                    padding: 0 !important;
                }
                .st-key-main-navigation div[data-testid="stHorizontalBlock"]:has(.st-key-app-navigation) > div[data-testid="stColumn"]:has(.st-key-app-navigation) {
                    flex: 0 0 auto !important;
                    width: max-content !important;
                    min-width: max-content !important;
                    padding: 0 !important;
                }
                .st-key-main-navigation .st-key-home-menu-actions {
                    position: fixed !important;
                    top: 0 !important;
                    left: -10000px !important;
                    width: 1px !important;
                    height: 1px !important;
                    overflow: hidden !important;
                }
                .st-key-main-navigation .st-key-home-menu {
                    position: relative;
                    z-index: 9999;
                    height: 52px;
                    min-height: 52px;
                    width: max-content;
                    overflow: visible !important;
                }
                .st-key-main-navigation .st-key-home-menu [data-testid="stElementContainer"],
                .st-key-main-navigation .st-key-home-menu .stButton {
                    width: max-content !important;
                }
                .st-key-main-navigation .st-key-app-navigation div[data-testid="stRadio"] > div[role="radiogroup"] {
                    width: max-content;
                    gap: 8px;
                    padding: 0;
                    border: 0;
                    background: transparent;
                    flex-wrap: nowrap;
                    overflow: visible;
                }
                .st-key-main-navigation .st-key-app-navigation [data-testid="stRadio"] {
                    width: max-content;
                }
                .st-key-main-navigation .st-key-app-navigation div[data-testid="stRadio"] label {
                    box-sizing: border-box;
                    flex: 0 0 auto;
                    width: max-content;
                    min-width: max-content;
                    height: 52px;
                    min-height: 52px;
                    margin-right: 0 !important;
                    padding: 10px 20px !important;
                    border: 1px solid var(--line);
                    border-radius: 9999px !important;
                    background: var(--paper);
                    font-size: .85rem !important;
                    white-space: nowrap;
                    transition: background-color .2s ease, border-color .2s ease, color .2s ease, box-shadow .2s ease;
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
                .st-key-main-navigation .st-key-home-menu .stButton > button {
                    box-sizing: border-box;
                    width: max-content !important;
                    min-width: max-content;
                    height: 52px;
                    min-height: 52px;
                    padding: 10px 20px;
                    border: 1px solid var(--line);
                    border-radius: 9999px;
                    background: var(--paper);
                    color: var(--ink);
                    font-family: Manrope, sans-serif;
                    font-size: .9rem;
                    font-weight: 700;
                    line-height: 1.2;
                    transition: background-color .2s ease, border-color .2s ease, color .2s ease, box-shadow .2s ease;
                }
                .st-key-main-navigation .st-key-home-menu .stButton > button p,
                .st-key-main-navigation .st-key-app-navigation div[data-testid="stRadio"] label,
                .st-key-main-navigation .st-key-app-navigation div[data-testid="stRadio"] label p {
                    font-family: Manrope, sans-serif !important;
                    font-size: .9rem !important;
                    font-weight: 700 !important;
                    letter-spacing: normal;
                }
                .st-key-main-navigation .st-key-home-menu .stButton > button:hover {
                    background: var(--moss);
                    border-color: var(--moss);
                    color: #fff;
                    transform: none;
                    box-shadow: none;
                }
                .st-key-main-navigation .st-key-home-menu .stButton > button:hover p {
                    color: #fff !important;
                }
                .stApp:has(#farmer_dashboard) .st-key-main-navigation .st-key-home-menu .stButton > button {
                    background: var(--moss);
                    color: #fff;
                    border-color: var(--moss);
                    box-shadow: 0 3px 10px rgba(40, 97, 73, .2);
                }
                .stApp:has(#farmer_dashboard) .st-key-main-navigation .st-key-home-menu .stButton > button p {
                    color: #fff !important;
                }
                .st-key-main-navigation .st-key-app-navigation div[data-testid="stRadio"] label:not(:has(input:checked)):hover {
                    background: var(--moss);
                    border-color: var(--moss);
                    color: #fff !important;
                }
                .home-menu-dropdown {
                    position: relative;
                    z-index: 9999;
                    display: none;
                    min-width: 14rem;
                    padding: .45rem;
                    border: 1px solid var(--line);
                    border-radius: 12px;
                    background: var(--paper);
                    box-shadow: 0 12px 30px rgba(27, 56, 47, .14);
                    text-align: left;
                }
                .st-key-main-navigation .st-key-home-menu [data-testid="stElementContainer"]:has(.home-menu-dropdown) {
                    position: absolute !important;
                    top: 52px;
                    left: 0;
                    z-index: 9999;
                    width: max-content;
                }
                .st-key-main-navigation .st-key-home-menu:hover .home-menu-dropdown,
                .st-key-main-navigation .st-key-home-menu:focus-within .home-menu-dropdown {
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
                    background: var(--moss);
                    color: #fff !important;
                }
            </style>
            """,
                unsafe_allow_html=True,
            )
            with st.container(key="home-menu"):
                st.button(
                    "HOME  ▾",
                    key="home-menu-home",
                    on_click=navigate_home,
                    use_container_width=True,
                )
                st.markdown(
                    '<div class="home-menu-dropdown">'
                    + "".join(home_links)
                    + "</div>",
                    unsafe_allow_html=True,
                )
        with screen_navigation_col:
            with st.container(key="app-navigation"):
                st.radio(
                    "Navigate",
                    navigation_screens,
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
                        const eventTarget = event.target;
                        if (!eventTarget || eventTarget.nodeType !== 1) return;
                        const link = eventTarget.closest(".home-menu-link");
                        if (!link) return;

                        event.preventDefault();
                        event.stopPropagation();
                        const sectionId = link.dataset.homeSection;
                        window.parent.history.replaceState(
                            null,
                            "",
                            "/#" + encodeURIComponent(sectionId)
                        );
                        const target = parentDocument.getElementById(sectionId);
                        if (target) {
                            target.scrollIntoView({ behavior: "smooth", block: "start" });
                            return;
                        }

                        const action = parentDocument.querySelector(
                            ".st-key-home-menu-" + sectionId + " button"
                        );
                        if (action) action.click();
                    }, true);
                    parentDocument.__paddyHomeNavigationBound = true;
                }
            </script>
            """,
            height=0,
        )
SCREENS[st.session_state.screen].render(CTX,user)
st.markdown('<div style="text-align:center;color:#64766a;font-size:.75rem;margin-top:4rem">PaddyCare · Observe early, act carefully, grow stronger.</div>',unsafe_allow_html=True)