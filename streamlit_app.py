from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "models" / "drybean_pipeline.joblib"

FEATURES = [
    "Area", "Perimeter", "MajorAxisLength", "MinorAxisLength",
    "AspectRation", "Eccentricity", "ConvexArea", "EquivDiameter",
    "Extent", "Solidity", "roundness", "Compactness",
    "ShapeFactor1", "ShapeFactor2", "ShapeFactor3", "ShapeFactor4",
]

st.set_page_config(
    page_title="Dry Bean Classification",
    page_icon="🫘",
    layout="wide",
)

st.title("🫘 Dry Bean Classification")
st.caption("Dashboard klasifikasi jenis kacang kering menggunakan model machine learning.")

@st.cache_resource
def load_model():
    return joblib.load(MODEL_PATH)

with st.sidebar:
    st.header("Navigasi")
    page = st.radio("Pilih halaman", ["Beranda", "Prediksi", "Tentang"])

if page == "Beranda":
    st.subheader("Selamat datang")
    st.write(
        "Aplikasi ini membantu memprediksi kelas kacang kering berdasarkan "
        "16 karakteristik bentuk dan ukuran biji."
    )
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Jumlah fitur", "16")
    with col2:
        st.metric("Jenis keluaran", "Klasifikasi")
    st.info("Buka menu **Prediksi** untuk memasukkan nilai fitur dan menjalankan model.")
    st.markdown("### Cara menggunakan")
    st.markdown(
        "1. Pilih halaman **Prediksi** pada menu di samping.\n"
        "2. Masukkan nilai 16 fitur sesuai data pengukuran biji.\n"
        "3. Klik **Prediksi jenis kacang**.\n"
        "4. Lihat kelas hasil prediksi dan probabilitas jika model mendukungnya."
    )

elif page == "Prediksi":
    st.subheader("Prediksi jenis kacang")
    if not MODEL_PATH.exists():
        st.error(
            "File model belum ditemukan. Pastikan file "
            "`models/drybean_pipeline.joblib` sudah ada di repository GitHub."
        )
        st.stop()

    st.write("Masukkan seluruh nilai fitur berdasarkan satu sampel kacang.")
    with st.form("prediction_form"):
        values = {}
        columns = st.columns(2)
        for index, feature in enumerate(FEATURES):
            with columns[index % 2]:
                values[feature] = st.number_input(
                    feature,
                    min_value=0.0,
                    value=0.0,
                    step=0.0001,
                    format="%.6f",
                    key=feature,
                )
        submitted = st.form_submit_button("Prediksi jenis kacang", type="primary")

    if submitted:
        try:
            model = load_model()
            sample = pd.DataFrame([[values[name] for name in FEATURES]], columns=FEATURES)
            prediction = model.predict(sample)[0]
            st.success(f"Hasil prediksi: **{prediction}**")

            if hasattr(model, "predict_proba"):
                probabilities = model.predict_proba(sample)[0]
                classes = getattr(model, "classes_", range(len(probabilities)))
                probability_df = pd.DataFrame({
                    "Jenis kacang": [str(name) for name in classes],
                    "Probabilitas (%)": [float(prob) * 100 for prob in probabilities],
                }).sort_values("Probabilitas (%)", ascending=False)
                st.markdown("#### Probabilitas setiap kelas")
                st.dataframe(
                    probability_df.style.format({"Probabilitas (%)": "{:.2f}%"}),
                    use_container_width=True,
                    hide_index=True,
                )
                st.bar_chart(probability_df.set_index("Jenis kacang"))
        except Exception as error:
            st.error(f"Prediksi gagal dijalankan: {error}")
            st.caption(
                "Jika muncul masalah versi scikit-learn, sesuaikan versi library "
                "dengan versi yang digunakan saat pipeline model dilatih."
            )

else:
    st.subheader("Tentang aplikasi")
    st.write(
        "Dashboard ini menggunakan pipeline machine learning yang disimpan "
        "dalam format Joblib. Model menerima 16 fitur numerik dan menghasilkan "
        "prediksi kelas kacang kering."
    )
    st.caption("Pastikan data input menggunakan satuan dan format yang sama dengan data pelatihan.")
