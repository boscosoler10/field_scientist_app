import streamlit as st
from fpdf import FPDF
from PIL import Image
import os
from datetime import datetime
from streamlit_geolocation import streamlit_geolocation

# PAGE CONFIGURATION
st.set_page_config(
    page_title="Scientific Field Reporting App",
    layout="centered"
)

# Initialize session state for coordinates
if 'user_latitude' not in st.session_state:
    st.session_state.user_latitude = 0.0
if 'user_longitude' not in st.session_state:
    st.session_state.user_longitude = 0.0

# TITLE
st.title("Scientific Field Reporting App")

# --------------------------------------------------
# RESEARCHER INFORMATION
# --------------------------------------------------
st.header("1. Researcher Information")

researcher_name = st.text_input("Researcher Name")
discovery_title = st.text_input("Discovery Title")
description = st.text_area("Description / Notes")

# --------------------------------------------------
# GPS LOCATION
# --------------------------------------------------
st.header("2. GPS Location")

# Get user's location button
if st.button("Get My Location"):
    loc = streamlit_geolocation()
    if loc and loc.get('latitude') and loc.get('longitude'):
        st.session_state.user_latitude = loc['latitude']
        st.session_state.user_longitude = loc['longitude']
        st.success("Location retrieved!")
    else:
        st.warning("Location not available. Please enable location access.")

latitude = st.number_input(
    "Latitude",
    min_value=-90.0,
    max_value=90.0,
    format="%.6f",
    value=st.session_state.user_latitude
)

longitude = st.number_input(
    "Longitude",
    min_value=-180.0,
    max_value=180.0,
    format="%.6f",
    value=st.session_state.user_longitude
)

# Display coordinates
st.write(f"Latitude: {latitude}")
st.write(f"Longitude: {longitude}")

# Show map only if coordinates are valid (not 0,0)
if (latitude != 0.0 or longitude != 0.0) and latitude is not None and longitude is not None:
    st.map(data={
        'lat': [latitude],
        'lon': [longitude]
    })

# --------------------------------------------------
# VISUAL EVIDENCE
# --------------------------------------------------
st.header("3. Visual Evidence")

uploaded_image = st.file_uploader(
    "Upload a photo",
    type=["jpg", "jpeg", "png"]
)

image_path = None

if uploaded_image is not None:
    image = Image.open(uploaded_image)
    st.image(image, caption="Uploaded Evidence", use_container_width=True)

    # Save image temporarily
    os.makedirs("reports", exist_ok=True)

    image_path = os.path.join("reports", uploaded_image.name)

    with open(image_path, "wb") as f:
        f.write(uploaded_image.getbuffer())

# --------------------------------------------------
# PDF GENERATION FUNCTION
# --------------------------------------------------
def generate_pdf(name, title, notes, lat, lon, img_path):

    pdf = FPDF()
    pdf.add_page()

    # Title
    pdf.set_font("Arial", "B", 18)
    pdf.cell(200, 10, "Scientific Discovery Report", ln=True, align="C")

    pdf.ln(10)

    # Date
    pdf.set_font("Arial", size=12)
    pdf.cell(200, 10, f"Generated: {datetime.now()}", ln=True)

    pdf.ln(5)

    # Researcher Information
    pdf.set_font("Arial", "B", 14)
    pdf.cell(200, 10, "Researcher Information", ln=True)

    pdf.set_font("Arial", size=12)
    pdf.multi_cell(0, 10, f"Researcher Name: {name}")
    pdf.multi_cell(0, 10, f"Discovery Title: {title}")
    pdf.multi_cell(0, 10, f"Description / Notes: {notes}")

    pdf.ln(5)

    # Location
    pdf.set_font("Arial", "B", 14)
    pdf.cell(200, 10, "GPS Coordinates", ln=True)

    pdf.set_font("Arial", size=12)
    pdf.multi_cell(0, 10, f"Latitude: {lat}")
    pdf.multi_cell(0, 10, f"Longitude: {lon}")

    pdf.ln(5)

    # Add Image
    if img_path and os.path.exists(img_path):
        pdf.set_font("Arial", "B", 14)
        pdf.cell(200, 10, "Visual Evidence", ln=True)

        pdf.image(img_path, x=10, w=100)

    # Save PDF
    pdf_output = os.path.join(
        "reports",
        f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    )

    pdf.output(pdf_output)

    return pdf_output

# --------------------------------------------------
# REPORT GENERATION
# --------------------------------------------------
st.header("4. Generate PDF Report")

if st.button("Generate Report"):

    # Validation
    if not researcher_name:
        st.error("Please enter the researcher name.")

    elif not discovery_title:
        st.error("Please enter the discovery title.")

    elif not description:
        st.error("Please enter a description.")

    elif uploaded_image is None:
        st.error("Please upload an image as evidence.")

    else:
        try:
            pdf_file = generate_pdf(
                researcher_name,
                discovery_title,
                description,
                latitude,
                longitude,
                image_path
            )

            st.success("PDF report generated successfully!")

            with open(pdf_file, "rb") as file:
                st.download_button(
                    label="Download PDF Report",
                    data=file,
                    file_name=os.path.basename(pdf_file),
                    mime="application/pdf"
                )

        except Exception as e:
            st.error(f"An error occurred: {e}")