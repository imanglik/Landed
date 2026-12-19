import streamlit as st
import pandas as pd

st.title("Landed")
st.write("Find your neighborhood in a new city.")

rent = st.slider("How much does low rent matter?", 0, 10, 5)
st.write(f"Rent importance: {rent}")

df = pd.read_csv("data/tracts.csv")

area = st.selectbox("Where are you moving?", sorted(df["area"].unique()))
max_rent = st.slider("Maximum median rent", 1000, 3500, 2500, step=100)

results = df[(df["area"] == area) & (df["median_rent"] <= max_rent)]
results = results.sort_values("median_rent")

st.write(f"{len(results)} areas match")
st.dataframe(results[["NAME", "median_rent", "median_income", "median_age"]])