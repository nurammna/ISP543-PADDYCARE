import json
from html import escape
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import urlopen

import streamlit as st
import streamlit.components.v1 as components


MALAYSIAN_STATES = [
    "Johor",
    "Kedah",
    "Kelantan",
    "Melaka",
    "Negeri Sembilan",
    "Pahang",
    "Penang",
    "Perak",
    "Perlis",
    "Sabah",
    "Sarawak",
    "Selangor",
    "Terengganu",
    "Kuala Lumpur",
    "Labuan",
    "Putrajaya",
]

WEATHER_CODES = {
    0: ("☀️", "Clear sky"),
    1: ("🌤️", "Mainly clear"),
    2: ("⛅", "Partly cloudy"),
    3: ("☁️", "Overcast"),
    45: ("🌫️", "Fog"),
    48: ("🌫️", "Depositing rime fog"),
    51: ("🌦️", "Light drizzle"),
    53: ("🌦️", "Moderate drizzle"),
    55: ("🌧️", "Dense drizzle"),
    56: ("🌧️", "Light freezing drizzle"),
    57: ("🌧️", "Dense freezing drizzle"),
    61: ("🌧️", "Light rain"),
    63: ("🌧️", "Moderate rain"),
    65: ("🌧️", "Heavy rain"),
    66: ("🌧️", "Light freezing rain"),
    67: ("🌧️", "Heavy freezing rain"),
    71: ("🌨️", "Light snow"),
    73: ("🌨️", "Moderate snow"),
    75: ("❄️", "Heavy snow"),
    77: ("🌨️", "Snow grains"),
    80: ("🌦️", "Rain showers"),
    81: ("🌧️", "Moderate rain showers"),
    82: ("⛈️", "Violent rain showers"),
    85: ("🌨️", "Light snow showers"),
    86: ("❄️", "Heavy snow showers"),
    95: ("⛈️", "Thunderstorm"),
    96: ("⛈️", "Thunderstorm with hail"),
    99: ("⛈️", "Thunderstorm with heavy hail"),
}

HOME_SECTION_IDS = {
    "farmer_dashboard",
    "local_conditions",
    "how_it_works",
    "video_guide",
    "your_activity",
    "quick_actions",
}


def normalize_state_name(state):
    normalized = state.strip().casefold()
    normalized = normalized.replace("federal territory of ", "")
    normalized = normalized.replace("wilayah persekutuan ", "")
    if normalized == "penang":
        return "pulau pinang"
    return normalized


@st.cache_data(ttl=1800, show_spinner=False)
def get_current_weather(location, state, fallback_location=""):
    place = None
    other_state = None
    for query in dict.fromkeys(part for part in (location, fallback_location) if part):
        geocoding_url = "https://geocoding-api.open-meteo.com/v1/search?" + urlencode(
            {
                "name": query,
                "count": 10,
                "language": "en",
                "format": "json",
                "countryCode": "MY",
            }
        )
        with urlopen(geocoding_url, timeout=10) as response:
            geocoding_data = json.load(response)

        results = geocoding_data.get("results", []) if isinstance(geocoding_data, dict) else []
        for result in results:
            if not isinstance(result, dict):
                continue
            result_state = str(result.get("admin1") or "").strip()
            if not result_state or normalize_state_name(result_state) == normalize_state_name(state):
                place = result
                break
            other_state = other_state or result_state
        if place:
            break

    if not place:
        if other_state:
            raise ValueError(
                f"{location} appears to be in {other_state}, not {state}. Check the selected state."
            )
        raise ValueError("No matching location found. Try a nearby city or district.")

    try:
        latitude = float(place["latitude"])
        longitude = float(place["longitude"])
    except (KeyError, TypeError, ValueError) as error:
        raise ValueError("The location service returned incomplete coordinates.") from error

    forecast_url = "https://api.open-meteo.com/v1/forecast?" + urlencode(
        {
            "latitude": latitude,
            "longitude": longitude,
            "current": "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m,weather_code",
            "timezone": "auto",
        }
    )
    with urlopen(forecast_url, timeout=10) as response:
        forecast_data = json.load(response)

    current = forecast_data.get("current", {}) if isinstance(forecast_data, dict) else {}
    required_values = (
        "temperature_2m",
        "relative_humidity_2m",
        "precipitation",
        "wind_speed_10m",
        "weather_code",
        "time",
    )
    if not isinstance(current, dict) or any(key not in current for key in required_values):
        raise ValueError("The weather service returned incomplete current conditions.")

    place_name = ", ".join(
        part
        for part in (place.get("name"), place.get("admin1"), place.get("country"))
        if part
    )
    return {"location": place_name, **current}


def render_weather():
    st.markdown('<div id="local_conditions"></div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-label dashboard-section-heading">'
        '<span class="eyebrow">Local conditions</span>'
        '<h2>Weather at your field.</h2></div>',
        unsafe_allow_html=True,
    )

    with st.form("weather_location_form"):
        state = st.selectbox(
            "State",
            ["Select a state"] + MALAYSIAN_STATES,
        )
        city = st.text_input(
            "City",
            placeholder="e.g. Kota Bharu",
        )
        district = st.text_input(
            "District",
            placeholder="e.g. Tumpat",
        )
        submitted = st.form_submit_button("Get current weather", use_container_width=True)

    if submitted:
        if state == "Select a state" or not (city.strip() or district.strip()):
            st.warning("Choose a state and enter a city or district to see its current weather.")
            st.session_state.pop("current_weather", None)
        else:
            st.session_state.pop("current_weather", None)
            try:
                with st.spinner("Loading current weather..."):
                    st.session_state.current_weather = get_current_weather(
                        district.strip() or city.strip(),
                        state,
                        city.strip() if district.strip() else "",
                    )
            except (URLError, TimeoutError, OSError, json.JSONDecodeError, ValueError) as error:
                st.error(f"Could not load current weather: {error}")

    weather = st.session_state.get("current_weather")
    if not weather:
        st.caption("Choose a state and enter a city or district to load live weather conditions.")
        return

    icon, condition = WEATHER_CODES.get(weather["weather_code"], ("🌡️", "Current conditions"))
    st.subheader(f"{icon} {condition}")
    st.caption(f'{weather["location"]} · Updated {weather["time"]}')
    metrics = st.columns(4)
    values = [
        (f'{weather["temperature_2m"]} °C', "Temperature"),
        (f'{weather["relative_humidity_2m"]}%', "Humidity"),
        (f'{weather["precipitation"]} mm', "Precipitation"),
        (f'{weather["wind_speed_10m"]} km/h', "Wind speed"),
    ]
    for column, (value, label) in zip(metrics, values):
        with column:
            st.markdown(
                f'<div class="card dashboard-weather-card">'
                f'<div class="metric">{value}</div>'
                f'<div class="metric-label">{label}</div></div>',
                unsafe_allow_html=True,
            )
    st.caption("Weather data: Open-Meteo. Precipitation shows the current reported amount.")


def render(ctx,user):
    st.markdown('<div id="farmer_dashboard"></div>', unsafe_allow_html=True)
    ctx["page_header"]("Farmer dashboard",f"Good morning, {user['name'].split()[0]}.",f"Here is the latest view of {user['farm']}.")
    st.markdown(
        '<section class="dashboard-hero">'
        '<div class="dashboard-hero-copy">'
        '<span class="eyebrow">YOUR FIELD, ONE GLANCE AWAY</span>'
        '<h2>Catch crop problems early.</h2>'
        '<p>Track field observations, check local conditions, and find practical next steps—all in one place.</p>'
        '</div><div class="dashboard-hero-art" aria-hidden="true">'
        '<span>🌾</span><small>OBSERVE · RECORD · GROW</small></div></section>',
        unsafe_allow_html=True,
    )
    history = ctx["diagnosis_history"](st.session_state.email)
    high_priority = sum(
        str(record.get("risk", "")).strip().lower() == "high"
        for record in history
    )
    latest = history[0] if history else None
    latest_result = str(latest.get("disease") or "No diagnosis yet") if latest else "No diagnosis yet"
    latest_date = str(latest.get("timestamp") or "Date unavailable") if latest else "Complete a symptom check to get started."

    st.markdown(
        '<div id="your_activity"></div>'
        '<div class="section-label dashboard-summary-heading">'
        '<span class="eyebrow">YOUR ACTIVITY</span>'
        '<h2>Field health overview.</h2></div>',
        unsafe_allow_html=True,
    )
    summary = st.columns(3, gap="medium")
    summary_cards = [
        (
            "🗂",
            str(len(history)),
            "Total diagnoses",
            "All saved crop health checks",
            "",
        ),
        (
            "🔎",
            escape(latest_result),
            "Latest diagnosis",
            escape(latest_date),
            " dashboard-summary-latest",
        ),
        (
            "⚠️",
            str(high_priority),
            "High-risk findings",
            "Review these first",
            " dashboard-summary-alert" if high_priority else "",
        ),
    ]
    for col, (icon, value, label, detail, card_class) in zip(summary, summary_cards):
        with col:
            st.markdown(
                f'<div class="card dashboard-summary-card{card_class}">'
                f'<div class="dashboard-summary-head">'
                f'<div class="dashboard-summary-icon">{icon}</div>'
                f'<div class="metric-label">{label}</div></div>'
                f'<div class="metric">{value}</div><p>{detail}</p></div>',
                unsafe_allow_html=True,
            )

    render_weather()

    st.markdown('<div id="how_it_works"></div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-label dashboard-section-heading">'
        '<span class="eyebrow">How it works</span>'
        '<h2>How PaddyCare checks crop health.</h2></div>',
        unsafe_allow_html=True,
    )
    steps = [
        (
            "01",
            "🔎",
            "Pick visible symptoms",
            "Use the guided checklist to select signs you can see on your rice plants.",
        ),
        (
            "02",
            "📷",
            "Add a photo (optional)",
            "Attach a field photo as part of your crop health check.",
        ),
        (
            "03",
            "🌱",
            "Review your result",
            "Check the likely disease, risk level, and suggested actions. This is a screening guide, not lab confirmation.",
        ),
    ]
    for column, (number, icon, title, copy) in zip(
        st.columns(3, gap="medium"), steps
    ):
        with column:
            st.markdown(
                f'<div class="dashboard-step-card">'
                f'<div class="dashboard-step-head">'
                f'<span class="dashboard-step-number">STEP {number}</span>'
                f'<span class="dashboard-step-icon">{icon}</span></div>'
                f'<h3>{title}</h3><p>{copy}</p></div>',
                unsafe_allow_html=True,
            )

    st.markdown('<div id="video_guide"></div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-label dashboard-section-heading">'
        '<span class="eyebrow">Video guide</span>'
        '<h2>How to use PaddyCare.</h2></div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="dashboard-video-card"><span class="dashboard-video-icon">▶</span>'
        '<div><h3>Coming soon</h3><p>Step-by-step guidance for recording symptoms '
        'and reviewing crop health results.</p></div></div>',
        unsafe_allow_html=True,
    )

    st.markdown('<div id="quick_actions"></div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-label dashboard-section-heading">'
        '<span class="eyebrow">Quick actions</span>'
        '<h2>What would you like to do?</h2></div>',
        unsafe_allow_html=True,
    )
    quick_actions = [
        ("🩺", "Check symptoms", "Run a guided crop health check.", "SYMPTOMS_CHECKLIST"),
        ("📚", "Browse disease library", "Learn common paddy diseases.", "DISEASE_LIBRARY"),
        ("🗂", "View past reports", "Review previous diagnoses.", "DIAGNOSIS_HISTORY"),
    ]
    for col, (icon, title, copy, screen) in zip(
        st.columns(3, gap="medium"), quick_actions
    ):
        with col:
            st.markdown(
                f'<div class="card dashboard-action-card">'
                f'<div class="icon-tile">{icon}</div>'
                f'<h3>{title}</h3><p>{copy}</p></div>',
                unsafe_allow_html=True,
            )
            if st.button(title, key=screen, use_container_width=True):
                st.session_state.screen = screen
                st.rerun()

    section_id = st.session_state.get("home_section")
    scroll_target = section_id if section_id in HOME_SECTION_IDS else ""
    if scroll_target:
        components.html(
            f"""
            <script>
                window.setTimeout(() => {{
                    const target = window.parent.document.getElementById({json.dumps(scroll_target)});
                    if (target) target.scrollIntoView({{ behavior: "smooth", block: "start" }});
                }}, 100);
            </script>
            """,
            height=0,
        )
        st.session_state.home_section = None
