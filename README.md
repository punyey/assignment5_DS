# Mashup Web Service 

## Description
This project implements a Mashup tool that downloads videos from YouTube, processes the audio, and emails the result to the user.

### Files
-   `102303567.py`: The core logic for downloading, cutting, and merging audio.
-   `app.py`: The Streamlit Web Interface.

## How to Run
1.  Install dependencies:
    ```bash
    pip install streamlit yt-dlp moviepy
    ```
2.  Run the app:
    ```bash
    streamlit run app.py
    ```

## Email Configuration
The application is **pre-configured** with a functional Sender Account. 
**No setup is required by the user.**

## How to use
1.  Run the app:
    ```bash
    streamlit run app.py
    ```
2.  Enter the **Singer Name**, **Number of Videos**, **Duration**, and **Target Email**.
3.  Click **Submit**.
4.  The result (zip file) will be sent to the Target Email automatically.

