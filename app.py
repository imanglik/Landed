import streamlit as st

st.title("Landed")
st.write("Find your neighborhood in a new city.")

rent = st.slider("How much does low rent matter?", 0, 10, 5)
st.write(f"Rent importance: {rent}")