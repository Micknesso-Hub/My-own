import streamlit as st
import folium
from streamlit_folium import folium_static
import pgeocode
from geopy.distance import geodesic
from folium import plugins

# Define office locations with two categories
office_locations = {
    "RQI Station": [
        {"name": "RQI Station", "lat": 38.96460603194042, "lon": -76.5131589617718, "address": "1160 Spa Rd, Annapolis, MD 21403, USA"},
        {"name": "RQI Station", "lat": 38.36513954401932, "lon": -75.60139644688721, "address": "111 Camden St, Salisbury, MD 21801"},
        {"name": "RQI Station", "lat": 38.97054080269604, "lon":  -76.91400168776835, "address": "6811 Kenilworth Ave, Riverdale, MD 20737, USA"},
        {"name": "RQI Station", "lat": 39.15038153630173, "lon": -77.20748526702134, "address": "101 Lakeforest Blvd, Gaithersburg, MD 20877, USA"},
        {"name": "RQI Station", "lat":38.978520858489745 , "lon": -77.0917487585972, "address": "6900 Wisconsin Ave, Bethesda, MD 20815, USA"},
        {"name": "RQI Station", "lat": 39.447754143755134, "lon": -76.62859648836208, "address": "2219 York Rd, Timonium, MD 21093, USA"},
        {"name": "RQI Station", "lat": 38.904042622787486, "lon":  -77.04107053498859, "address": "1120 Connecticut Ave NW, Washington, DC 20036, USA"},
        {"name": "RQI Station", "lat": 39.088650367183455, "lon":  -76.84440191167536, "address": "14502 Greenview Dr, Laurel, MD 20708, USA"},
        {"name": "RQI Station", "lat":38.62222864415191 , "lon":-76.90482548836208 , "address": "3215 Leonardtown Rd, Waldorf, MD 20602, USA"},
    ],
    "In Person Training": [
        
        {"name": "In Person Training", "lat": 38.93877153135336, "lon": -76.95728010264195, "address": "3716 Rhode Island Ave, Mt Rainier, MD 20712, USA"},
        {"name": "In Person Training", "lat": 39.09725518169302, "lon": -76.89763795353525, "address": "15101 Sweitzer Ln, Laurel, MD 20707, USA"},
        {"name": "In Person Training", "lat": 39.33432661720094, "lon": -76.6195208981097, "address": "4 W University Pkwy, Baltimore, MD 21218, USA"},
        {"name": "In Person Training", "lat": 39.178764848714636, "lon": -75.52607809484476, "address": "655 N Dupont Hwy, Dover, DE 19901, USA"},
        {"name": "In Person Training", "lat": 39.222471908130345, "lon": -76.8416388400836, "address": "5485 Twin Knolls Rd, Columbia, MD 21045, USA"},
        {"name": "In Person Training", "lat": 38.983949747925, "lon": -76.52818207135489, "address": "1994 Moreland Pkwy, Annapolis, MD 21401, USA"},
    ],
    "RQI Station / In Person Training":[
        {"name": "RQI Station / In Person Training", "lat": 39.04268469319316, "lon": -76.06369360069657, "address": "324 Pennsylvania Ave, Centreville, MD 21617, USA"},
    ]
}

# Function to get latitude & longitude from ZIP code
def get_lat_lon_from_zip(zip_code):
    nomi = pgeocode.Nominatim("us")
    location = nomi.query_postal_code(zip_code)
    if location.latitude is None or location.longitude is None:
        return None, None
    return location.latitude, location.longitude

# Function to find the nearest office
def find_nearest_office(user_lat, user_lon):
    nearest_office = None
    min_distance = float("inf")

    for category, offices in office_locations.items():
        for office in offices:
            office_coords = (office["lat"], office["lon"])
            user_coords = (user_lat, user_lon)
            distance = geodesic(user_coords, office_coords).miles  # Calculate distance in miles

            if distance < min_distance:
                min_distance = distance
                nearest_office = office

    return nearest_office, min_distance

# Streamlit UI
st.set_page_config(page_title="Office Locator", layout="wide")
st.sidebar.image("https://cdn-icons-png.flaticon.com/512/854/854878.png", width=100)
st.title("📍 Bayside CPR Locations Finder")

# Create a Folium map centered in Maryland
map_center = [39.0, -76.7]  # Center of Maryland
m = folium.Map(location=map_center, zoom_start=8)

# Add all office locations initially
for category, offices in office_locations.items():
    for office in offices:
        color = "blue" if category == "RQI Station" else "orange" if category == "RQI Station / In Person Training" else "green"
        folium.Marker(
            [office["lat"], office["lon"]],
            popup=f"{category}: {office['address']}",
            icon=folium.Icon(color=color)
        ).add_to(m)

# Get ZIP code input from user
zip_code = st.sidebar.text_input("Enter your ZIP Code to find the nearest office:")

if zip_code:
    user_lat, user_lon = get_lat_lon_from_zip(zip_code)
    
    if user_lat is None or user_lon is None:
        st.error("Invalid ZIP code. Please enter a valid US ZIP code.")
    else:
        nearest_office, distance = find_nearest_office(user_lat, user_lon)
        address_parts = nearest_office['address'].split(",")
        city = address_parts[1].strip() if len(address_parts) > 1 else "Unknown City"

        if nearest_office:
            st.sidebar.success(f"✅ Nearest Office: **{nearest_office['name']} ({city})**")
            st.sidebar.write(f"📍 **Address:** {nearest_office['address']}")
            st.sidebar.write(f"🚗 **Distance:** {distance:.2f} miles")

            # Add user location marker
            folium.Marker(
                [user_lat, user_lon],
                popup="Client Zipcode",
                icon=folium.Icon(color="red", icon="star")
            ).add_to(m)

            # Highlight the nearest office
            folium.Marker(
                [nearest_office["lat"], nearest_office["lon"]],
                popup=f"Nearest Office: {nearest_office['name']} ({nearest_office['address']})",
                icon=folium.Icon(color="purple", icon="star")
            ).add_to(m)

            # Draw a line from the user to the nearest office
            folium.PolyLine(
                [(user_lat, user_lon), (nearest_office["lat"], nearest_office["lon"])],
                color="blue",
                weight=3,
                dash_array="5, 5"
            ).add_to(m)

# Show the final map with markers and line

col1, col2 = st.columns([4.5, 1])  # 3:1 ratio (Map takes more space)

with col1:
    folium_static(m, width=700, height=400)

with col2:
    st.markdown("""
    ### 🗺️ Legend:
    - 🔵 **RQI Station**
    - 🟢 **In-Person Training** 
    - 🟠 **RQI Station / In-Person Training** 
    - 🟣 **Nearest Office**
    - 🔴 **Customer Zipcode** 
    """)
