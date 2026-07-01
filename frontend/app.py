import streamlit as st
import requests
import os

BACKEND_URL = "http://localhost:8000"

st.set_page_config(page_title="Plant Doctor AI", page_icon="🌿", layout="wide")
st.title("🌿 Multimodal Plant Doctor Co-Pilot")

st.sidebar.header("📁 Your Botanical Garden")
with st.sidebar.expander("➕ Register a New Plant"):
    with st.form("add_plant_form"):
        new_name = st.text_input("Plant Nickname")
        new_loc = st.text_input("Location")
        if st.form_submit_button("Add Plant") and new_name:
            requests.post(f"{BACKEND_URL}/plants/", params={"name": new_name, "location": new_loc})
            st.rerun()

try:
    plants = requests.get(f"{BACKEND_URL}/plants/").json()
except:
    st.error("Please launch the FastAPI backend server on port 8000 first!")
    plants = []

if plants:
    plant_options = {f"{p['name']} ({p['location']})": p for p in plants}
    selected = st.sidebar.selectbox("Select a plant:", list(plant_options.keys()))
    active_plant = plant_options[selected]
    
    st.subheader(f"Current Patient: **{active_plant['name']}**")
    st.info(f"📍 Location: {active_plant['location']} | 🧬 Species: {active_plant['species']}")
    
    col1, col2 = st.columns([1, 1])
    with col1:
        st.write("### 📸 Upload Checkup Photo")
        uploaded_file = st.file_uploader("Upload leaf picture", type=["jpg", "jpeg", "png"])
        symptoms = st.text_area("Describe symptoms:")
        
        if st.button("🔬 Run Medical Diagnosis") and uploaded_file and symptoms:
            with st.spinner("Analyzing parameters..."):
                files = {"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
                requests.post(f"{BACKEND_URL}/plants/{active_plant['id']}/diagnose", files=files, data={"description": symptoms})
                st.rerun()
                
    with col2:
        st.write("### 📋 Treatment History")
        logs = requests.get(f"{BACKEND_URL}/plants/{active_plant['id']}/history").json()
        for idx, log in enumerate(logs):
            with st.expander(f"📆 Checkup — {log['created_at'][:10]}", expanded=(idx==0)):
                local_img = os.path.join("../backend", log["image_path"])
                if os.path.exists(local_img):
                    st.image(local_img, width=250)
                st.markdown(log["care_plan"])