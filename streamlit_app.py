import streamlit as st
import pandas as pd
import os

# --- CONFIGURATION ---
# The local CSV file we will use as our database
DATA_FILE = "cyber_incidents.csv"

# --- MAIN APP LOGIC ---
st.set_page_config(layout="wide")
st.title("🇮🇳 Cyber Incident Intelligence Dashboard")
st.write("Real-time cybersecurity threat intelligence monitoring for India. Tracking data breaches, ransomware attacks, and critical vulnerabilities.")

# --- Data Loading and Processing ---
def load_data(filepath):
    """Loads the cyber incident data from a CSV file."""
    if os.path.exists(filepath):
        try:
            # Read the CSV file
            df = pd.read_csv(filepath)
            
            # --- Data Cleaning & Processing ---
            # Convert the 'timestamp' column to datetime objects for proper sorting
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            
            # Sort the data so the newest incidents are on top
            df.sort_values(by='timestamp', ascending=False, inplace=True)
            
            # Reformat the timestamp to be more readable
            df['Date'] = df['timestamp'].dt.strftime('%Y-%b-%d %H:%M')
            
            # Rename columns for display
            df_display = df[['Date', 'attack_type', 'affected_sector', 'victim_entity', 'threat_actor', 'severity', 'raw_text']].copy()
            df_display.columns = ['Date', 'Attack Type', 'Sector', 'Victim', 'Threat Actor', 'Severity', 'Details']
            
            return df_display
        except (pd.errors.EmptyDataError, FileNotFoundError):
            return pd.DataFrame(columns=['Date', 'Attack Type', 'Sector', 'Victim', 'Threat Actor', 'Severity', 'Details'])
    else:
        # Return an empty DataFrame if the file doesn't exist
        return pd.DataFrame(columns=['Date', 'Attack Type', 'Sector', 'Victim', 'Threat Actor', 'Severity', 'Details'])

# Load the data
incident_df = load_data(DATA_FILE)

if incident_df.empty:
    st.error(f"Error: The data file '{DATA_FILE}' was not found. Please make sure it's in the same folder as the script.")
else:
    # --- DASHBOARD METRICS ---
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Incidents", len(incident_df))
    with col2:
        critical_count = len(incident_df[incident_df['Severity'] == 'Critical'])
        st.metric("Critical Severity", critical_count)
    with col3:
        unique_sectors = incident_df['Sector'].nunique()
        st.metric("Affected Sectors", unique_sectors)
    with col4:
        unique_actors = incident_df[incident_df['Threat Actor'] != 'Unknown']['Threat Actor'].nunique()
        st.metric("Known Threat Actors", unique_actors)

    # --- DASHBOARD DISPLAY ---
    st.header("Latest Incidents")
    st.dataframe(incident_df, use_container_width=True, height=400)

    st.header("Threat Intelligence Analytics")
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Incidents by Attack Type")
        # Create a bar chart of attack types
        attack_type_counts = incident_df['Attack Type'].value_counts()
        st.bar_chart(attack_type_counts)

    with col2:
        st.subheader("Incidents by Sector")
        # Create a bar chart of affected sectors
        sector_counts = incident_df['Sector'].value_counts()
        st.bar_chart(sector_counts)
    
    # Additional analytics
    col3, col4 = st.columns(2)
    
    with col3:
        st.subheader("Severity Distribution")
        severity_counts = incident_df['Severity'].value_counts()
        st.bar_chart(severity_counts)
    
    with col4:
        st.subheader("Top Threat Actors")
        threat_actor_counts = incident_df[incident_df['Threat Actor'] != 'Unknown']['Threat Actor'].value_counts().head(10)
        if not threat_actor_counts.empty:
            st.bar_chart(threat_actor_counts)
        else:
            st.info("No known threat actors identified yet.")