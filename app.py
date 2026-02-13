
import streamlit as st
import os
import zipfile
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import shutil
import re

# Import logic from Program 1
# Using importlib because the filename starts with a number
import importlib
script_module = importlib.import_module("102303567")
download_videos = script_module.download_videos
process_audio = script_module.process_audio

def send_email(sender_email, sender_password, receiver_email, file_path):
    """Sends the zip file via email using SMTP."""
    msg = MIMEMultipart()
    msg['From'] = sender_email
    msg['To'] = receiver_email
    msg['Subject'] = "Your Mashup Result is Here!"

    body = "Please find the requested mashup file attached."
    # msg.attach(MIMEText(body, 'plain')) # Optional body

    filename = os.path.basename(file_path)
    attachment = open(file_path, "rb")

    part = MIMEBase('application', 'octet-stream')
    part.set_payload((attachment).read())
    encoders.encode_base64(part)
    part.add_header('Content-Disposition', "attachment; filename= %s" % filename)

    msg.attach(part)

    server = smtplib.SMTP('smtp.gmail.com', 587)
    server.starttls()
    server.login(sender_email, sender_password)
    text = msg.as_string()
    server.sendmail(sender_email, receiver_email, text)
    server.quit()

def make_zip(file_path):
    """Zips the given file and returns the zip file path."""
    zip_path = file_path.replace(".mp3", ".zip")
    with zipfile.ZipFile(zip_path, 'w') as zipf:
        zipf.write(file_path, os.path.basename(file_path))
    return zip_path

# --- Streamlit UI ---
st.title("Mashup Web Service")

# SENDER CONFIGURATION (Pre-configured Burner Account)
# Replace these with your Burner Account details before submitting
SENDER_EMAIL = "punyakalra01@gmail.com" 
SENDER_PASSWORD = "kwrv dprp xdlx hohl"

# Main Inputs
with st.form("mashup_form"):

    singer_name = st.text_input("Singer Name", "Sharry Maan")
    n_videos = st.number_input("Number of Videos", min_value=11, value=11, help="Must be > 10")
    duration = st.number_input("Duration of each video (sec)", min_value=21, value=21, help="Must be > 20")
    email_id = st.text_input("Email Id (to receive result)")
    
    submitted = st.form_submit_button("Submit")

if submitted:
    # 1. Validation
    if not SENDER_EMAIL or not SENDER_PASSWORD or "your_burner" in SENDER_EMAIL:
        st.error("Error: Burner account not configured in code! Please update app.py.")
    elif not email_id:
        st.error("Please enter a destination Email Id!")
    elif not re.match(r"[^@]+@[^@]+\.[^@]+", email_id):
        st.error("Invalid Email format!")
    else:
        # 2. Processing
        status_text = st.empty()
        progress_bar = st.progress(0)
        
        try:
            status_text.text("Downloading videos... (This may take a while)")
            progress_bar.progress(10)
            
            # Use specific output filename for this session/request
            output_mp3 = f"mashup_{singer_name.replace(' ', '_')}.mp3"
            
            # --- reuse Program 1 logic ---
            # Note: download_videos prints to stdout, we won't see it in UI easily
            # but it works in background.
            downloaded = download_videos(singer_name, int(n_videos))
            
            if not downloaded:
                st.error("No videos found or downloaded.")
            else:
                progress_bar.progress(50)
                status_text.text("Processing audio...")
                
                process_audio(downloaded, int(duration), output_mp3)
                
                progress_bar.progress(80)
                status_text.text("Zipping file...")
                
                # 3. Zip
                zip_file = make_zip(output_mp3)
                
                progress_bar.progress(90)
                status_text.text(f"Sending email to {email_id}...")
                
                # 4. Email
                send_email(SENDER_EMAIL, SENDER_PASSWORD, email_id, zip_file)
                
                progress_bar.progress(100)
                status_text.success(f"Sent successfully to {email_id}!")
                st.balloons()
                
                # Cleanup
                if os.path.exists(output_mp3):
                    os.remove(output_mp3)
                if os.path.exists(zip_file):
                    os.remove(zip_file)
                if os.path.exists("temp_mashup"):
                    shutil.rmtree("temp_mashup")
                    
        except Exception as e:
            st.error(f"An error occurred: {e}")
            # Cleanup on fail
            if os.path.exists("temp_mashup"):
                shutil.rmtree("temp_mashup")
