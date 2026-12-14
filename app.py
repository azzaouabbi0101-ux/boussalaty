import streamlit as st

st.set_page_config(page_title="بوصلتي في الاجتماعيات", page_icon="🚀")

st.title("سمية التطبيق ديالي 🚀")
st.write("مبروك! هادا أول موقع صاوبتو بـ Python.")

nom = st.text_input("his_gio:")

if st.button("ضغط هنا"):
    st.success(f"مرحباً بك أ {nom}!")
    st.balloons()