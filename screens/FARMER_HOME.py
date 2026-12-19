import json
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import urlopen

import streamlit as st
import streamlit.components.v1 as components


WEATHER_LOCATIONS = [
    "Alor Setar, Kedah",
    "Ipoh, Perak",
    "Shah Alam, Selangor",
    "Kota Bharu, Kelantan",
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
    "recent_activity",
}


@st.cache_data(ttl=1800, show_spinner=False)
def get_current_weather(location):
    geocoding_url = "https://geocoding-api.open-meteo.com/v1/search?" + urlencode(
        {
            "name": location,
            "count": 1,
            "language": "en",
            "format": "json",
            "countryCode": "MY",
        }
    )
    with urlopen(geocoding_url, timeout=10) as response:
        geocoding_data = json.load(response)

    results = geocoding_data.get("results", []) if isinstance(geocoding_data, dict) else []
    if not results or not isinstance(results[0], dict):
        raise ValueError("No matching location found. Try a nearby city or district.")

    place = results[0]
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
        '<div class="section-label"><span class="eyebrow">Local conditions</span><h2>Weather at your field.</h2></div>',
        unsafe_allow_html=True,
    )

    with st.form("weather_location_form"):
        selected_location = st.selectbox(
            "Choose a suggested location",
            ["Select a location"] + WEATHER_LOCATIONS + ["Search another location"],
        )
        custom_location = st.text_input(
            "City or district",
            placeholder="Enter a city or district",
        )
        submitted = st.form_submit_button("Get current weather", use_container_width=True)

    if submitted:
        location = (
            custom_location.strip()
            if selected_location == "Search another location"
            else selected_location.split(",")[0]
        )
        if location == "Select a location" or not location:
            st.warning("Choose or enter a location to see its current weather.")
            st.session_state.pop("current_weather", None)
        else:
            st.session_state.pop("current_weather", None)
            try:
                with st.spinner("Loading current weather..."):
                    st.session_state.current_weather = get_current_weather(location)
            except (URLError, TimeoutError, OSError, json.JSONDecodeError, ValueError) as error:
                st.error(f"Could not load current weather: {error}")

    weather = st.session_state.get("current_weather")
    if not weather:
        st.caption("Choose a location to load live weather conditions.")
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
                f'<div class="card"><div class="metric" style="font-size:1.45rem">{value}</div><div class="metric-label">{label}</div></div>',
                unsafe_allow_html=True,
            )
    st.caption("Weather data: Open-Meteo. Precipitation shows the current reported amount.")


def render(ctx,user):
    st.markdown('<div id="farmer_dashboard"></div>', unsafe_allow_html=True)
    ctx["page_header"]("Farmer dashboard",f"Good morning, {user['name'].split()[0]}.",f"Here is the latest view of {user['farm']}.")
    st.markdown('<div class="hero"><div class="eyebrow">Your field, one glance away</div><h2>Catch crop problems early.</h2><p>Record symptoms, get a likely diagnosis, and follow practical next steps before an issue spreads across the field.</p></div>',unsafe_allow_html=True)

    render_weather()

    st.markdown('<div id="how_it_works"></div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-label"><span class="eyebrow">How it works</span><h2>How PaddyCare checks crop health.</h2></div>',
        unsafe_allow_html=True,
    )
    st.info(
        "Select the symptoms you can see, then optionally attach a field photo for your records. "
        "This demo applies a few fixed symptom rules to suggest a likely disease and show its risk "
        "level and recommended next steps. "
        "Use the result as an early guide, not a confirmed diagnosis."
    )

    st.markdown('<div id="video_guide"></div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-label"><span class="eyebrow">Video guide</span><h2>How to use PaddyCare.</h2></div>',
        unsafe_allow_html=True,
    )
    with st.container(border=True):
        st.markdown("🎬 **Usage tutorial video goes here**")
        st.caption("Video guide placeholder — will add link or upload the video here.")

    history = ctx["diagnosis_history"](st.session_state.email)
    high_priority = sum(record["risk"] == "High" for record in history)
    latest = history[0] if history else None
    latest_result = latest["disease"] if latest else "—"
    latest_date = latest["timestamp"] if latest else "No checks yet"

    st.markdown('<div id="your_activity"></div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-label"><span class="eyebrow">Your activity</span><h2>Field health overview.</h2></div>',
        unsafe_allow_html=True,
    )
    summary = st.columns(3)
    summary_cards = [
        (str(len(history)), "Checks completed", "Total saved diagnoses"),
        (str(high_priority), "High-priority findings", "Review these first"),
        (latest_result, "Latest result", latest_date),
    ]
    for col, (value, label, detail) in zip(summary, summary_cards):
        with col:
            st.markdown(
                f'<div class="card"><div class="metric" style="font-size:1.45rem">{value}</div><div class="metric-label">{label}</div><p>{detail}</p></div>',
                unsafe_allow_html=True,
            )

    st.markdown('<div id="quick_actions"></div>', unsafe_allow_html=True)
    st.markdown('<div class="section-label"><span class="eyebrow">Quick actions</span><h2>What would you like to do?</h2></div>',unsafe_allow_html=True)
    for col,icon,title,copy,screen in zip(st.columns(3),["🩺","📚","🗂"],["Check symptoms","Browse disease library","View past reports"],["Run a guided crop health check.","Learn common paddy diseases.","Review previous diagnoses."],["SYMPTOMS_CHECKLIST","DISEASE_LIBRARY","DIAGNOSIS_HISTORY"]):
        with col:
            st.markdown(f'<div class="card"><div class="icon-tile">{icon}</div><h3>{title}</h3><p>{copy}</p></div>',unsafe_allow_html=True)
            if st.button(title,key=screen,use_container_width=True): st.session_state.screen=screen; st.rerun()

    st.markdown('<div id="recent_activity"></div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-label"><span class="eyebrow">Recent activity</span><h2>Latest diagnoses.</h2></div>',
        unsafe_allow_html=True,
    )
    if not history:
        st.info("Your completed symptom checks will appear here.")
    else:
        for record in history[:3]:
            st.markdown(
                f'<div class="card" style="margin:.6rem 0"><b>🌾 {record["disease"]}</b> <span class="pill">{record["risk"]} priority</span><br><span class="mono">{record["field"]} · {record["timestamp"]}</span></div>',
                unsafe_allow_html=True,
            )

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
