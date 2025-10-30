import streamlit as st
import pandas as pd
import requests
import google.generativeai as genai
import json
import os
import time

# --- CONFIGURATION ---
# IMPORTANT: Set these as environment variables for security, 
# but for a 1-day PoC, you can hardcode them to get started.
X_BEARER_TOKEN = "AAAAAAAAAAAAAAAAAAAAAN6N5AEAAAAAqnjgLjLBWe5n2kTa2sL6vy1icfE%3DMxFEEMSAemBk06bNuwR6v6yI6gZzrPWcRMNNusw8HAKKCjfABt" 
GEMINI_API_KEY = "AIzaSyB6oaa33uGOzrBaNuFR7EW0YydEJNdLXZA"

# File to store our data
DATA_FILE = "cyber_incidents.csv"

# --- LLM PROMPT ---
# This is the "brain" of our operation.
PROMPT = """
You are a top-tier cybersecurity intelligence analyst. Your task is to analyze the following text which is a tweet about a potential cyber incident in India.
Extract the following information and return it ONLY as a valid JSON object with the keys: "attack_type", "affected_sector", "threat_actor", and "summary".

- "attack_type": Classify the incident. Examples: "Data Breach", "Ransomware", "Phishing", "DDoS", "Website Defacement", "Unknown".
- "affected_sector": Identify the Indian sector targeted. Examples: "Government", "Banking", "Healthcare", "Technology", "Energy", "Individual", "Unknown".
- "threat_actor": If mentioned, name the hacking group or individual. Otherwise, "Unknown".
- "summary": Provide a one-sentence summary of the incident.

If the text is not about a cyber incident or doesn't target India, return a JSON object where every value is "N/A".

Here is the text to analyze:
"{text}"
"""

# --- X (TWITTER) API FUNCTION ---
def search_twitter(query, max_results=10):
    """Searches for recent tweets matching the query."""
    headers = {"Authorization": f"Bearer {X_BEARER_TOKEN}"}
    url = "https://api.twitter.com/2/tweets/search/recent"
    params = {"query": query, "max_results": max_results}
    
    response = requests.get(url, headers=headers, params=params)
    if response.status_code != 200:
        st.error(f"Twitter API Error: {response.text}")
        return []
    return response.json().get("data", [])

# --- GEMINI API FUNCTION ---
def analyze_text_with_gemini(text):
    """Analyzes text using the Gemini Pro model."""
    try:
        genai.configure(api_key=GEMINI_API_KEY)
        model = genai.GenerativeModel('gemini-pro')
        response = model.generate_content(PROMPT.format(text=text))
        
        # Clean the response to get only the JSON part
        json_str = response.text.strip().replace("```json", "").replace("```", "").strip()
        return json.loads(json_str)
    except Exception as e:
        print(f"Error analyzing text: {e}")
        return None

# --- MAIN APP LOGIC ---
st.set_page_config(layout="wide")
st.title("🇮🇳 Real-time Cyber Incident PoC Dashboard")
st.write("This proof-of-concept scans X (Twitter) for cyber threats related to India and analyzes them with AI.")

# Initialize data file if it doesn't exist
if not os.path.exists(DATA_FILE):
    df = pd.DataFrame(columns=["timestamp", "tweet_text", "attack_type", "affected_sector", "summary"])
    df.to_csv(DATA_FILE, index=False)

# Button to trigger a new scan
if st.button("Scan for New Incidents"):
    with st.spinner("Scanning Twitter and analyzing results..."):
        # 1. FETCH DATA
        search_query = '("data breach" OR "hacked" OR "ransomware") (India OR ".gov.in" OR ".nic.in") -is:retweet'
        tweets = search_twitter(search_query)
        
        if not tweets:
            st.warning("No new relevant tweets found in the last check.")
        else:
            # Load existing data to avoid duplicates
            df = pd.read_csv(DATA_FILE)
            existing_tweets = df['tweet_text'].tolist()
            new_incidents = []

            for tweet in tweets:
                tweet_text = tweet['text']
                if tweet_text in existing_tweets:
                    continue # Skip duplicates
                
                # 2. ANALYZE DATA
                analysis = analyze_text_with_gemini(tweet_text)
                time.sleep(1) # Respect API rate limits

                if analysis and analysis.get('attack_type') != "N/A":
                    new_incident = {
                        "timestamp": pd.Timestamp.now(),
                        "tweet_text": tweet_text,
                        "attack_type": analysis.get('attack_type', 'Error'),
                        "affected_sector": analysis.get('affected_sector', 'Error'),
                        "summary": analysis.get('summary', 'Error')
                    }
                    new_incidents.append(new_incident)

            if new_incidents:
                # 3. STORE DATA
                new_df = pd.DataFrame(new_incidents)
                updated_df = pd.concat([df, new_df], ignore_index=True)
                updated_df.sort_values(by='timestamp', ascending=False, inplace=True)
                updated_df.to_csv(DATA_FILE, index=False)
                st.success(f"Found and stored {len(new_incidents)} new incident(s)!")
            else:
                st.info("Scan complete. No new actionable incidents found.")

# 4. DISPLAY DATA
st.header("Latest Incidents")
try:
    final_df = pd.read_csv(DATA_FILE)
    st.dataframe(final_df, use_container_width=True)
except pd.errors.EmptyDataError:
    st.info("No incidents logged yet. Click the scan button to begin.")