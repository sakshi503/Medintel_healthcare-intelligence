import sqlite3
import pandas as pd
import plotly.express as px
import streamlit as st

# Page Configuration
st.set_page_config(
    page_title="Hospital Data Analysis Dashboard",
    page_icon="🏥",
    layout="wide",
)


# Load data directly from SQLite database
@st.cache_resource
def load_data():
  conn = sqlite3.connect("hospital_data.db")
  payers = pd.read_sql("select * from payers;", conn)
  patients = pd.read_sql("select * from patients;", conn)
  encounters = pd.read_sql("select * from encounters;", conn)
  conn.close()
  return payers, patients, encounters


try:
  payers_df, patients_df, encounters_df = load_data()
except Exception as e:
  st.error(
      f"Error connecting to database 'hospital_data.db': {e}. Please ensure"
      " the database file is in your project folder."
  )
  st.stop()

# Sidebar Navigation
st.sidebar.title("🏥 Hospital Dashboard")
st.sidebar.markdown(
    "Exploratory Data Analysis (EDA) of hospital patients, encounters, and"
    " insurance payers."
)
page = st.sidebar.radio(
    "Navigation",
    ["Overview & Summary", "Patient Demographics", "Encounters & Costs", "Payers"],
)

if page == "Overview & Summary":
  st.title("🏥 Hospital Dataset Overview")
  st.markdown(
      "Welcome to the hospital analytics dashboard. Below is a high-level summary"
      " of the loaded database tables."
  )

  col1, col2, col3 = st.columns(3)
  col1.metric("Total Patients", f"{len(patients_df):,}")
  col2.metric("Total Encounters", f"{len(encounters_df):,}")
  col3.metric("Total Payers", f"{len(payers_df)}")

  st.subheader("Dataset Shapes")
  summary_data = {
      "Table Name": ["Payers", "Patients", "Encounters"],
      "Total Rows": [len(payers_df), len(patients_df), len(encounters_df)],
      "Total Columns": [
          len(payers_df.columns),
          len(patients_df.columns),
          len(encounters_df.columns),
      ],
  }
  st.dataframe(pd.DataFrame(summary_data), use_container_width=True)

  st.subheader("Data Preview")
  table_choice = st.selectbox(
      "Select Table to Preview:", ["Patients", "Encounters", "Payers"]
  )
  if table_choice == "Patients":
    st.dataframe(patients_df.head(10), use_container_width=True)
  elif table_choice == "Encounters":
    st.dataframe(encounters_df.head(10), use_container_width=True)
  else:
    st.dataframe(payers_df, use_container_width=True)

elif page == "Patient Demographics":
  st.title("👤 Patient Demographics & EDA")

  col1, col2 = st.columns(2)

  with col1:
    st.subheader("Gender Distribution")
    if "GENDER" in patients_df.columns:
      gender_counts = patients_df["GENDER"].value_counts().reset_index()
      gender_counts.columns = ["Gender", "Count"]
      fig_gender = px.pie(
          gender_counts,
          names="Gender",
          values="Count",
          title="Patient Gender Breakdown",
          hole=0.4,
      )
      st.plotly_chart(fig_gender, use_container_width=True)

  with col2:
    st.subheader("Race Distribution")
    if "RACE" in patients_df.columns:
      race_counts = patients_df["RACE"].value_counts().reset_index()
      race_counts.columns = ["Race", "Count"]
      fig_race = px.bar(
          race_counts,
          x="Race",
          y="Count",
          title="Patients by Race",
          color="Race",
      )
      st.plotly_chart(fig_race, use_container_width=True)

  col3, col4 = st.columns(2)
  with col3:
    st.subheader("Marital Status")
    if "MARITAL" in patients_df.columns:
      marital_counts = patients_df["MARITAL"].value_counts().reset_index()
      marital_counts.columns = ["Marital Status", "Count"]
      fig_marital = px.bar(
          marital_counts,
          x="Marital Status",
          y="Count",
          title="Marital Status Breakdown",
      )
      st.plotly_chart(fig_marital, use_container_width=True)

  with col4:
    st.subheader("Ethnicity Split")
    if "ETHNICITY" in patients_df.columns:
      eth_counts = patients_df["ETHNICITY"].value_counts().reset_index()
      eth_counts.columns = ["Ethnicity", "Count"]
      fig_eth = px.pie(
          eth_counts,
          names="Ethnicity",
          values="Count",
          title="Patient Ethnicity Distribution",
      )
      st.plotly_chart(fig_eth, use_container_width=True)

elif page == "Encounters & Costs":
  st.title("💊 Encounters & Financial Cost Analysis")

  st.subheader("Statistical Summary (Numeric Costs)")
  numeric_cols = [
      "BASE_ENCOUNTER_COST",
      "TOTAL_CLAIM_COST",
      "PAYER_COVERAGE",
  ]
  st.dataframe(
      encounters_df[numeric_cols].describe().T, use_container_width=True
  )

  col1, col2 = st.columns(2)
  with col1:
    st.subheader("Encounters by Class")
    if "ENCOUNTERCLASS" in encounters_df.columns:
      enc_class = (
          encounters_df["ENCOUNTERCLASS"].value_counts().reset_index()
      )
      enc_class.columns = ["Encounter Class", "Count"]
      fig_class = px.bar(
          enc_class,
          x="Encounter Class",
          y="Count",
          title="Encounter Class Distribution",
          color="Encounter Class",
      )
      st.plotly_chart(fig_class, use_container_width=True)

  with col2:
    st.subheader("Total Claim Cost Distribution")
    fig_cost = px.histogram(
        encounters_df,
        x="TOTAL_CLAIM_COST",
        nbins=50,
        title="Distribution of Total Claim Costs",
        log_y=True,
    )
    st.plotly_chart(fig_cost, use_container_width=True)

elif page == "Payers":
  st.title("📋 Insurance Payers Directory")
  st.dataframe(payers_df, use_container_width=True)

  if "STATE_HEADQUARTERED" in payers_df.columns:
    st.subheader("Payers by Headquarters State")
    state_counts = (
        payers_df["STATE_HEADQUARTERED"].value_counts().reset_index()
    )
    state_counts.columns = ["State", "Count"]
    fig_payers = px.bar(
        state_counts,
        x="State",
        y="Count",
        title="Payer Headquarters Distribution",
    )
    st.plotly_chart(fig_payers, use_container_width=True)