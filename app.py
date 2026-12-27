import streamlit as st
from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.exc import 
OperationalError
st.write("Secrets terbaca:", list(st.secrets.keys()))
st.stop()

cfg = st.secrets["postgres"]
url = URL.create(
    "postgresql+psycopg2",
    username=cfg["user"],
    password=cfg["password"],   # aman walau ada karakter @ # /
    host=cfg["host"],
    port=int(cfg["port"]),
    database=cfg["database"],
)
engine = create_engine(url, connect_args={"sslmode": "require"}, pool_pre_ping=True)

try:
    with engine.connect():
        pass
except OperationalError as e:
    st.error(f"Gagal konek: {e.orig}")  # sementara, untuk melihat penyebabnya
    st.stop()
