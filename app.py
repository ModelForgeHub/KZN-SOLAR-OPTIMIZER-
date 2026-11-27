import streamlit as st
import requests
import math
import matplotlib.pyplot as plt
from PIL import Image

# MUST BE FIRST - before any st.title / st.image
st.set_page_config(page_title="ModelForge Hub - SA Solar Optimizer", page_icon="☀️", layout="wide")

st.markdown("""
<style>
img {image-rendering: -webkit-optimize-contrast;}
</style>
""", unsafe_allow_html=True)

# Logo - safe version, won't crash if logo missing
try:
    logo = Image.open("logo.png")
    w, h = logo.size
    logo_hd = logo.resize((w*3, h*3), Image.LANCZOS)
    st.image(logo_hd, width=350)
except:
    st.write("☀️ ModelForge Hub")

st.title("☀️ ModelForge Hub - SA Solar Optimizer")
st.caption("From Equation to Impact | By Ntusani & Nontando - UniZulu | Data: NASA POWER")

# --- ALL PROVINCES + TOWNS ---
PROVINCES = {
    "KwaZulu-Natal": {
        "Durban": (-29.85, 31.02),
        "Richards Bay": (-28.78, 32.09),
        "Nongoma (Rural)": (-27.89, 31.64),
        "Esikhaleni": (-28.83, 31.90),
        "Empangeni": (-28.72, 31.88),
        "Pietermaritzburg": (-29.60, 30.38),
        "Newcastle": (-27.75, 29.93),
        "Ladysmith": (-28.55, 29.78),
        "Port Shepstone": (-30.74, 30.44),
    },
    "Limpopo": {
        "Polokwane": (-23.90, 29.45),
        "Thohoyandou": (-23.06, 30.38),
        "Tzaneen": (-23.83, 30.16),
        "Mokopane": (-24.19, 29.01),
        "Musina": (-22.34, 30.04),
        "Phalaborwa": (-23.94, 31.14),
        "Lebowakgomo": (-24.31, 29.56),
        "Giyani": (-23.31, 30.68),
    },
    "Gauteng": {
        "Johannesburg": (-26.20, 28.04),
        "Pretoria": (-25.74, 28.18),
        "Soweto": (-26.26, 27.85),
        "Centurion": (-25.86, 28.18),
        "Vereeniging": (-26.67, 27.93),
        "Sandton": (-26.10, 28.05),
    },
    "Western Cape": {
        "Cape Town": (-33.92, 18.42),
        "Stellenbosch": (-33.93, 18.86),
        "George": (-33.96, 22.46),
        "Paarl": (-33.73, 19.00),
        "Knysna": (-34.03, 23.05),
        "Hermanus": (-34.42, 19.23),
    },
    "Eastern Cape": {
        "Gqeberha": (-33.96, 25.60),
        "East London": (-33.01, 27.91),
        "Mthatha": (-31.58, 28.78),
        "Makhanda": (-33.30, 26.52),
        "Queenstown": (-31.90, 26.88),
    },
    "Free State": {
        "Bloemfontein": (-29.12, 26.21),
        "Welkom": (-27.97, 26.73),
        "Bethlehem": (-28.23, 28.31),
        "Sasolburg": (-26.81, 27.82),
    },
    "Mpumalanga": {
        "Mbombela": (-25.47, 30.97),
        "eMalahleni": (-25.87, 29.23),
        "Secunda": (-26.55, 29.17),
        "Nelspruit": (-25.47, 30.97),
        "Middleburg": (-25.77, 29.46),
    },
    "North West": {
        "Mahikeng": (-25.86, 25.64),
        "Rustenburg": (-25.66, 27.24),
        "Klerksdorp": (-26.85, 26.66),
        "Potchefstroom": (-26.71, 27.10),
    },
    "Northern Cape": {
        "Kimberley": (-28.73, 24.76),
        "Upington": (-28.45, 21.25),
        "Springbok": (-29.66, 17.88),
        "De Aar": (-30.65, 24.01),
        "Kuruman": (-27.45, 23.43),
    },
}

def fetch_nasa_data(lat, lon):
    """Fetch real NASA irradiance data - no key needed"""
    url = "https://power.larc.nasa.gov/api/temporal/climatology/point"
    params = {
        "parameters": "ALLSKY_SFC_SW_DWN",
        "community": "RE",
        "longitude": lon,
        "latitude": lat,
        "format": "JSON"
    }
    try:
        r = requests.get(url, params=params, timeout=15)
        data = r.json()
        monthly = data['properties']['parameter']['ALLSKY_SFC_SW_DWN']
        months = ["JAN","FEB","MAR","APR","MAY","JUN","JUL","AUG","SEP","OCT","NOV","DEC"]
        values = [monthly[m] for m in months]
        return values
    except:
        return None

def calc_optimal_tilt(lat, month):
    declinations = [-20.9,-13.0,-2.4,9.4,18.8,23.1,21.2,13.5,2.2,-9.6,-18.9,-23.0]
    tilt = abs(lat) + declinations[month] * 0.5
    return max(5, min(45, tilt))

# UI
col1, col2 = st.columns([1,2])

with col1:
    province = st.selectbox("1. Choose Province", list(PROVINCES.keys()))
    town = st.selectbox("2. Choose Town", list(PROVINCES[province].keys()))

    # Custom option
    if st.checkbox("Use Custom Coordinates?"):
        lat = st.number_input("Latitude", -35.0, -22.0, -28.78)
        lon = st.number_input("Longitude", 16.0, 33.0, 32.09)
        loc_name = f"Custom ({lat:.2f}, {lon:.2f})"
    else:
        lat, lon = PROVINCES[province][town]
        loc_name = f"{town}, {province}"

    st.metric("Latitude", f"{lat:.2f}°")
    st.metric("Longitude", f"{lon:.2f}°")
    st.metric("Location", loc_name)

    if st.button("Fetch NASA Data & Calculate", type="primary"):
        with st.spinner("Contacting NASA POWER..."):
            nasa_data = fetch_nasa_data(lat, lon)
        st.session_state['nasa'] = nasa_data
        st.session_state['lat'] = lat
        st.session_state['loc'] = loc_name

with col2:
    if 'nasa' in st.session_state:
        nasa = st.session_state['nasa']
        lat = st.session_state['lat']

        if nasa is None:
            st.warning("NASA offline - using estimated SA average (5.5 kWh/m2/day). Try again on WiFi.")
            nasa = [5.8,5.9,5.5,4.8,4.2,3.9,4.0,4.6,5.2,5.6,5.7,5.9]
        else:
            st.success("Real NASA data loaded! 20-year climatology (2001-2020)")

        tilts = [calc_optimal_tilt(lat, i) for i in range(12)]
        month_names = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]

        fig, ax = plt.subplots()
        ax.bar(month_names, nasa, color="#FF6A00")
        ax.set_ylabel("Solar Energy (kWh/m2/day)")
        ax.set_title(f"NASA Real Data for {st.session_state['loc']}")
        st.pyplot(fig)

        fig2, ax2 = plt.subplots()
        ax2.plot(month_names, tilts, marker='o', color="#0A1931", linewidth=3)
        ax2.set_ylabel("Optimal Tilt (°)")
        ax2.set_title("Optimal Panel Tilt by Month")
        ax2.grid(True, alpha=0.3)
        st.pyplot(fig2)

        st.dataframe({
            "Month": month_names,
            "NASA Sun (kWh/m2/day)": [f"{v:.2f}" for v in nasa],
            "Optimal Tilt (°)": [f"{t:.1f}" for t in tilts],
            "Est. Yield (x tilt gain)": [f"{v * (1+ (t-20)*0.005):.2f}" for v,t in zip(nasa, tilts)]
        })

        annual_tilt = sum(tilts)/12
        st.info(f"**Recommendation for {st.session_state['loc']}: Set fixed tilt at {annual_tilt:.1f}° facing North. Best months: Sep-Feb with {max(nasa):.1f} kWh/m2/day. Source: NASA POWER ALLSKY_SFC_SW_DWN**")
    else:
        st.info("👈 Select Province → Town and click to fetch real NASA data. Built for all 9 provinces - from Nongoma to Polokwane.")

st.divider()
st.caption("Data: NASA POWER Prediction Of Worldwide Energy Resources, Parameter ALLSKY_SFC_SW_DWN. No API key required. Model: ModelForge Hub V1.2 - From Equation to Impact.")