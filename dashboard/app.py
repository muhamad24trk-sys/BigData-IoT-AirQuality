import streamlit as st
import pandas as pd
import plotly.express as px
from pymongo import MongoClient

st.set_page_config(page_title="Air Quality IoT Dashboard",
                   page_icon="🌍", layout="wide")

st.markdown("""
<style>
.stApp {background:#f4f7fb}
[data-testid="stSidebar"] {background:#10243a}
[data-testid="stSidebar"] * {color:white}
.block-container {padding-top:1.8rem}
div[data-testid="stMetric"] {
 background:white; border:1px solid #e5e7eb;
 padding:14px; border-radius:12px;
}
</style>
""", unsafe_allow_html=True)

@st.cache_resource
def connect_mongodb():
    uri = st.secrets["MONGO_URI"]
    db = st.secrets.get("MONGO_DB", "BigData_IoT")
    coll = st.secrets.get("MONGO_COLLECTION", "air_quality_data")
    client = MongoClient(uri, serverSelectionTimeoutMS=15000)
    client.admin.command("ping")
    return client, client[db][coll]

@st.cache_data(ttl=60)
def load_data():
    _, collection = connect_mongodb()
    docs = list(collection.find({}, {"_id": 0}))
    if not docs:
        return pd.DataFrame(columns=["hum", "mq", "ts", "temp"])
    data = pd.DataFrame(docs)
    required = ["hum", "mq", "ts", "temp"]
    missing = [c for c in required if c not in data.columns]
    if missing:
        raise ValueError(f"Kolom tidak ditemukan: {missing}")
    for col in required:
        data[col] = pd.to_numeric(data[col], errors="coerce")
    return data.dropna(subset=required).sort_values("ts").reset_index(drop=True)

st.sidebar.title("🌍 AIR QUALITY IoT")
st.sidebar.caption("Big Data Pipeline Dashboard")
menu = st.sidebar.radio("MENU", [
    "Dashboard", "Data Monitoring", "Temperature",
    "Humidity", "Gas Sensor", "Data Analytics", "Database"
])
st.sidebar.caption("Kaggle → EDA/ETL → MongoDB Atlas → Web")

try:
    client, collection = connect_mongodb()
    df = load_data()
except Exception as e:
    st.error("Koneksi atau pembacaan MongoDB gagal.")
    st.info("Periksa .streamlit/secrets.toml, URI, user database, dan Network Access Atlas.")
    with st.expander("Detail error"):
        st.code(str(e))
    st.stop()

if df.empty:
    st.warning("Collection berhasil diakses tetapi belum memiliki data.")
    st.stop()

n = len(df)
temp, hum, mq = df.temp.mean(), df.hum.mean(), df.mq.mean()

if menu == "Dashboard":
    st.title("Air Quality IoT Monitoring")
    st.write("Dashboard untuk eksplorasi dataset sensor kualitas udara yang telah diproses.")
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Total Records", f"{n:,}")
    c2.metric("Rata-rata Suhu", f"{temp:.2f} °C")
    c3.metric("Rata-rata Humidity", f"{hum:.2f}")
    c4.metric("Rata-rata MQ", f"{mq:.2f}")
    st.subheader("Tren Pembacaan Sensor")
    tabs = st.tabs(["Temperature", "Humidity", "Gas Sensor"])
    for tab, col, label in [
        (tabs[0], "temp", "Temperature (°C)"),
        (tabs[1], "hum", "Humidity"),
        (tabs[2], "mq", "MQ sensor value")
    ]:
        with tab:
            st.plotly_chart(px.line(df, x="ts", y=col, markers=True,
                                    labels={"ts":"Timestamp", col:label}),
                            use_container_width=True)
    st.subheader("10 Data Terakhir")
    st.dataframe(df.tail(10).iloc[::-1], use_container_width=True)

elif menu == "Data Monitoring":
    st.title("Data Monitoring")
    st.write(f"Jumlah record: **{n:,}**")
    st.dataframe(df, use_container_width=True, height=500)
    st.download_button("Unduh CSV", df.to_csv(index=False).encode("utf-8"),
                       "air_quality_from_database.csv", "text/csv")

elif menu == "Temperature":
    st.title("🌡️ Temperature")
    a,b,c = st.columns(3)
    a.metric("Rata-rata", f"{temp:.2f} °C")
    b.metric("Minimum", f"{df.temp.min():.2f} °C")
    c.metric("Maksimum", f"{df.temp.max():.2f} °C")
    st.plotly_chart(px.line(df, x="ts", y="temp", markers=True),
                    use_container_width=True)
    st.plotly_chart(px.histogram(df, x="temp"), use_container_width=True)

elif menu == "Humidity":
    st.title("💧 Humidity")
    st.metric("Rata-rata humidity", f"{hum:.2f}")
    st.plotly_chart(px.line(df, x="ts", y="hum", markers=True),
                    use_container_width=True)
    st.plotly_chart(px.histogram(df, x="hum"), use_container_width=True)

elif menu == "Gas Sensor":
    st.title("🧪 Gas Sensor")
    st.metric("Rata-rata nilai MQ", f"{mq:.2f}")
    st.warning("Nilai MQ adalah pembacaan sensor mentah, bukan ppm atau AQI terkalibrasi.")
    st.plotly_chart(px.line(df, x="ts", y="mq", markers=True),
                    use_container_width=True)
    st.plotly_chart(px.histogram(df, x="mq"), use_container_width=True)

elif menu == "Data Analytics":
    st.title("📊 Data Analytics")
    st.subheader("Statistik Deskriptif")
    st.dataframe(df[["hum","mq","temp"]].describe(), use_container_width=True)
    st.subheader("Korelasi Antarvariabel")
    corr = df[["hum","mq","temp"]].corr()
    st.plotly_chart(px.imshow(corr, text_auto=True, zmin=-1, zmax=1,
                              color_continuous_scale="RdBu_r"),
                    use_container_width=True)

elif menu == "Database":
    st.title("🗄️ Database Information")
    db = collection.database
    a,b = st.columns(2)
    a.metric("Jumlah dokumen", f"{collection.count_documents({}):,}")
    b.metric("Jumlah collection", str(len(db.list_collection_names())))
    st.write("Database:", db.name)
    st.write("Collection:", collection.name)
    st.success("MongoDB Atlas terhubung.")

st.divider()
st.caption("Big Data Pipeline | Dataset Kaggle • Python • Pandas • MongoDB Atlas • Streamlit")
