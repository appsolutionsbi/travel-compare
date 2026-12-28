"""TravelCompare: local frontend prototype using synthetic data only."""

from datetime import date, timedelta

import folium
import pandas as pd
import plotly.express as px
import streamlit as st
from streamlit_folium import st_folium

from mock_data import CITIES, FUEL_PRICE, TripRequest, compare_trip

st.set_page_config(page_title="TravelCompare", page_icon="🧭", layout="wide")

st.title("TravelCompare")
st.caption("Compare flight, driving, and train options across the United States.")
st.info("Prototype: all fares, times, distances and fees are synthetic. No live transportation APIs are connected.")

if "comparison" not in st.session_state:
    st.session_state.comparison = None

with st.sidebar:
    st.header("Trip details")
    trip_type = st.radio("Trip type", ["One-way", "Round-trip"])

    def city_label(zip_code):
        return f"{CITIES[zip_code]['name']} · {zip_code}"

    zips = list(CITIES)
    with st.form("trip_search"):
        origin = st.selectbox("Origin", zips, format_func=city_label)
        destination = st.selectbox(
            "Destination", zips, index=1, format_func=city_label
        )
        departure = st.date_input(
            "Departure date", value=date.today() + timedelta(days=14),
            min_value=date.today(),
        )
        return_date = None
        if trip_type == "Round-trip":
            return_date = st.date_input(
                "Return date", value=date.today() + timedelta(days=17),
                min_value=date.today(),
            )
        travelers = st.number_input("Travelers", min_value=1, max_value=10, value=2)
        mpg = st.number_input(
            "Vehicle fuel efficiency (MPG)", min_value=5.0, max_value=150.0, value=28.0
        )
        submitted = st.form_submit_button("Compare transportation", type="primary")

    if submitted:
        try:
            request = TripRequest(origin, destination, departure, return_date, travelers, mpg)
            st.session_state.comparison = (request, compare_trip(request))
        except ValueError as exc:
            st.session_state.comparison = None
            st.error(str(exc))

if st.session_state.comparison is None:
    st.subheader("Start a comparison")
    st.write("Select a sample route, travel dates, number of travelers and vehicle MPG.")
    st.stop()

request, results = st.session_state.comparison
df = pd.DataFrame(results)
cheapest = df.loc[df["Total cost"].idxmin()]
fastest = df.loc[df["Total hours"].idxmin()]
legs = 2 if request.return_date else 1
st.subheader(f"{CITIES[request.origin_zip]['name']} → {CITIES[request.destination_zip]['name']}")
dates = request.departure.isoformat()
if request.return_date:
    dates += f" to {request.return_date.isoformat()}"
st.caption(f"{dates} · {request.travelers} traveler(s) · {'Round-trip' if legs == 2 else 'One-way'}")

a, b = st.columns(2)
a.metric("Lowest group cost", f"${cheapest['Total cost']:,.2f}", str(cheapest["Mode"]), delta_color="off")
b.metric("Shortest travel time", f"{fastest['Total hours']:.1f} hours", str(fastest["Mode"]), delta_color="off")

st.subheader("Transportation options")
st.dataframe(
    df[["Mode", "Total cost", "Per traveler", "Total hours"]],
    hide_index=True,
    column_config={
        "Total cost": st.column_config.NumberColumn("Group cost (USD)", format="$%.2f"),
        "Per traveler": st.column_config.NumberColumn("Cost per traveler", format="$%.2f"),
        "Total hours": st.column_config.NumberColumn("Travel hours", format="%.1f"),
    },
)
colors = {"Flight": "#3769b0", "Driving": "#23856d", "Train": "#c17a28"}
left, right = st.columns(2)
with left:
    fig = px.bar(df, x="Mode", y="Total cost", color="Mode", color_discrete_map=colors,
                 title="Total group cost", labels={"Total cost": "USD"})
    fig.update_layout(showlegend=False)
    st.plotly_chart(fig)
with right:
    fig = px.bar(df, x="Mode", y="Total hours", color="Mode", color_discrete_map=colors,
                 title="Total travel time", labels={"Total hours": "Hours"})
    fig.update_layout(showlegend=False)
    st.plotly_chart(fig)

with st.expander("Cost breakdown and assumptions", expanded=True):
    st.dataframe(df[["Mode", "Tickets", "Fuel", "Tolls", "Ground transport"]],
                 hide_index=True)
    st.caption(
        f"Mock gasoline price: ${FUEL_PRICE:.2f}/gallon. Air and rail tickets are per "
        "traveler per leg. Fuel, tolls and terminal ground transport are group expenses. "
        "Parking, baggage, lodging and other expenses are not included. Travel time "
        "excludes time spent at the destination."
    )

st.subheader("Trip map")
points = [CITIES[request.origin_zip]["coords"], CITIES[request.destination_zip]["coords"]]
route_map = folium.Map(location=points[0], zoom_start=5)
for zip_code in (request.origin_zip, request.destination_zip):
    city = CITIES[zip_code]
    folium.Marker(city["coords"], tooltip=city["name"], popup=zip_code).add_to(route_map)
folium.PolyLine(points, color="#3769b0", dash_array="8,8", weight=3).add_to(route_map)
route_map.fit_bounds(points, padding=(30, 30))
st_folium(route_map, height=350, use_container_width=True, returned_objects=[], key="trip_map")
st.caption("Illustrative straight line between endpoints; not an actual road, flight, or train route.")
