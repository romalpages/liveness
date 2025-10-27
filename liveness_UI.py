import streamlit as st
import requests

API_URL = "https://api.utils-testing.pagesoft.xyz/api/v1/predict"  

st.set_page_config(page_title="Liveness Detection", layout="centered")
st.title("Liveness Detection Interface")
st.caption("Upload or capture an image to check if it's live or spoofed.")

input_method = st.radio("Select Image Input Method:", ("Upload Image", "Capture from Camera"))


with st.form("liveness_form"):
    namespace = st.text_input("Namespace", placeholder="Enter namespace...")
    user_id = st.text_input("User ID", placeholder="Enter user ID...")
    token = st.text_input("JWT Token", type="password", placeholder="Enter your JWT token")

    uploaded_file = None
    if input_method == "Upload Image":
        uploaded_file = st.file_uploader("Upload Image", type=["jpg", "jpeg", "png"])
    else:
        uploaded_file = st.camera_input("Capture Image")

    submitted = st.form_submit_button("Check Liveness")

if submitted:
    if not uploaded_file:
        st.warning("Please provide an image.")
    elif not namespace or not user_id or not token:
        st.warning("Namespace, User ID, and JWT Token are required.")
    else:
        try:
            uploaded_file.seek(0)

            files = {"file": (uploaded_file.name, uploaded_file, uploaded_file.type)}
            data = {"namespace": namespace, "user_id": user_id}
            headers = {"Authorization": f"Bearer {token}"}

       
            with st.spinner("Analyzing liveness... Please wait..."):
                response = requests.post(API_URL, files=files, data=data, headers=headers, timeout=60)

            st.write(f"**Response Status Code:** {response.status_code}")

          
            try:
                result = response.json()
            except Exception:
                st.error("Failed to parse JSON from response. Here's the raw response:")
                st.text(response.text)
                st.stop()

            if response.status_code == 200:
                st.success(" Liveness Detection Successful!")
                st.subheader("Prediction Result")
                st.json(result)

                if "label" in result:
                    st.write(f"**Label:** {result['label']}")
                if "confidence" in result:
                    st.write(f"**Confidence:** {result['confidence']:.2f}")
                if "cdn_url" in result:
                    st.image(result["cdn_url"], caption="Uploaded Image", use_container_width=True)
            else:
                st.error("API Error")
                st.json(result)

        except requests.exceptions.RequestException as e:
            st.error(f"Request failed: {e}")
        except Exception as e:
            st.error(f"Exception occurred: {e}")
