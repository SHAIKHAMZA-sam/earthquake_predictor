import random
from pathlib import Path
import pandas as pd
import matplotlib as plt
import streamlit as st
import plotly.graph_objects as go

st.set_page_config(page_title="EARTH QUAKE FORECASTER",layout="wide")
HERE=Path(__file__).parent

# FOR BACKGROUNF THE TWINKLING STARS
def dots(seed):
    r = random.Random(seed)
    return ",".join(f"radial-gradient(2px 2px at {r.randint(0,100)}% {r.randint(0,100)}%, white 50%, transparent 100%)"
        for _ in range(80))
st.markdown(f"""
<style>
.stApp {{ background: #03050d; }}
.stApp::before, .stApp::after {{ content: ""; position: fixed; inset: 0; pointer-events: none;
  animation: twinkle 2s ease-in-out infinite alternate; }}
.stApp::before {{ background-image: {dots(1)}; }}
.stApp::after {{ background-image: {dots(2)}; animation-delay: 1s; }}
@keyframes twinkle {{ from {{ opacity: 0.15; }} to {{ opacity: 1; }} }}
.stApp h1, .stApp h3, .stApp p, .stApp label, [data-testid="stMetricValue"] {{ color: #f1f3f8; }}
[data-testid="stHeader"] {{ background: transparent; }}
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_predictions():
    df=pd.read_csv(HERE/"predictions.csv")
    df["lat0"]=df["lat_c"]//5*5
    df["lon0"]=df["lon_c"]//5*5
    df["cell"]=df["lat0"].astype(int).astype(str)+"_"+df["lon0"].astype(int).astype(str)
    return df
@st.cache_data
def load_quakes():
    files=sorted((HERE/"data").glob("*.csv"))    
    q=pd.concat([pd.read_csv(f) for f in files],ignore_index=True)
    q=q[q["type"]=="earthquake"].copy()
    q["time"]=pd.to_datetime(q["time"],utc=True,format="ISO8601")
    q["cell"]=((q["latitude"]//5*5).astype(int).astype(str)+"_"+(q["longitude"]//5*5).astype(int).astype(str))
    return q
df=load_predictions()
quakes=load_quakes()

names=(quakes.sort_values("time").dropna(subset=["place"]).groupby("cell")["place"].last().str.split(",").str[-1])
df["place"]=df["cell"].map(names).fillna("Unknown Area")
def level(p):
    if p>=0.6:
        return 2  #red
    if p>=0.2:
        return 1  #yellow
    return 0      #green
df["level"]=df["xgb_prob_test"].apply(level)

#For creating the Globe
def square(lat,lon):
    return[[[lon,lat],[lon,lat+5],[lon+5,lat+5],[lon+5,lat],[lat,lon]]]

shapes = {"type": "FeatureCollection", "features":[{"type": "Feature", "id": r.cell,"geometry": {"type": "Polygon", "coordinates": square(r.lat0, r.lon0)}} for r in df.itertuples()]}

colours = [[0, "#2ecc71"], [0.33, "#2ecc71"], [0.33, "#f1c40f"],[0.66, "#f1c40f"], [0.66, "#e74c3c"], [1, "#e74c3c"]]
fig=go.Figure()
fig.add_trace(go.Choropleth(geojson=shapes, locations=df["cell"], z=df["level"], zmin=0, zmax=2,colorscale=colours, showscale=False, marker_opacity=0.65,marker_line_width=0, hoverinfo="skip",selected=dict(marker=dict(opacity=0.65)),unselected=dict(marker=dict(opacity=0.65))))
fig.add_trace(go.Scattergeo(lat=df["lat0"] + 2.5, lon=df["lon0"] + 2.5, mode="markers",marker=dict(size=12, opacity=0.01, color="white"),customdata=df[["cell", "place", "xgb_prob_test"]],hovertemplate="<b>%{customdata[1]}</b><br>lat: %{lat:.1f}<br>lon: %{lon:.1f}""<br>chance: %{customdata[2]:.0%}<extra></extra>",selected=dict(marker=dict(opacity=0.01)),unselected=dict(marker=dict(opacity=0.01)),showlegend=False))
fig.update_geos(projection_type="orthographic",
projection_rotation=dict(lon=100, lat=15),bgcolor="rgba(0,0,0,0)",showocean=True, oceancolor="#1565c0",showlakes=True, lakecolor="#1565c0",showland=True, landcolor="#3b3f46",showcountries=True, countrycolor="#cfd8dc",coastlinecolor="#ffffff")
fig.update_layout(height=650, margin=dict(l=0, r=0, t=0, b=0),paper_bgcolor="rgba(0,0,0,0)", clickmode="event+select",uirevision="keep")
st.plotly_chart(fig, width="stretch")

st.title("Earthquake Forecaster")
st.caption("Chance of an M5+ earthquake in November 2026.")
st.markdown("🔴 High (60% or more)  🟡 Medium (20 to 60%)  🟢 Lower chance (under 20%)")

left, right = st.columns([1, 2])

with right:
    event = st.plotly_chart(fig, width="stretch", key="globe",
                            on_select="rerun", selection_mode="points")

points = event.selection.points
if points and points[0].get("customdata"):
    clicked = points[0]["customdata"][0]
    if clicked != st.session_state.get("last_click"):
        st.session_state["last_click"] = clicked
        st.session_state["cell"] = clicked

with left:
    ordered = df.sort_values("xgb_prob_test", ascending=False)
    labels = {r.cell: f"{r.place} ({r.lat0 + 2.5:.1f}, {r.lon0 + 2.5:.1f})"
              for r in ordered.itertuples()}
    cell = st.selectbox("Click the globe, or choose a place", list(labels),
                        format_func=labels.get, key="cell")
    row = df[df["cell"] == cell].iloc[0]
    st.metric("Chance in November 2026", f"{row.xgb_prob_test:.0%}")

    past = quakes[(quakes["cell"] == cell)
                  & (quakes["time"] >= "2025-11-01")
                  & (quakes["time"] < "2026-11-01")].sort_values("time")

    st.subheader("Magnitudes, Nov 2025 to Oct 2026")
    if past.empty:
        st.info("No M5+ earthquakes recorded here in these 12 months.")
    else:
        chart = go.Figure(go.Scatter(x=past["time"], y=past["mag"],
                                     mode="lines+markers", line_color="#ff7043"))
        chart.update_layout(height=320, margin=dict(l=0, r=0, t=10, b=0),
                            template="plotly_dark", yaxis_title="Magnitude",
                            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(chart, width="stretch", theme=None)
        st.caption(f"{len(past)} quakes, largest M{past['mag'].max():.1f}")




