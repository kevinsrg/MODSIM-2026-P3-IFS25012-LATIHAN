import streamlit as st
import numpy as np
import pandas as pd
from datetime import datetime

from model import Config, KantinPrasmananDES
from visuals import (
    create_wait_time_distribution,
    create_timeline_chart,
    create_hourly_distribution_chart,
    create_service_time_boxplot,
    create_queue_length_chart,
    create_utilization_gauge_chart,
)


def main():
    st.set_page_config(
        page_title="Simulasi Kantin IT Del",
        page_icon="🍽️",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    # Sidebar untuk input parameter
    with st.sidebar:
        st.subheader("⚙️ Parameter Simulasi")

        num_mahasiswa = st.number_input(
            "Jumlah Mahasiswa",
            min_value=100,
            max_value=2000,
            value=500,
            step=50,
            help="Total mahasiswa yang akan dilayani"
        )

        num_kelompok = st.number_input(
            "Jumlah Kelompok Staff",
            min_value=1,
            max_value=5,
            value=2,
            help="Jumlah kelompok staff yang tersedia"
        )

        num_staff_per_kelompok = st.number_input(
            "Staff per Kelompok",
            min_value=1,
            max_value=5,
            value=2,
            help="Jumlah staff dalam setiap kelompok"
        )

        st.markdown("---")

        st.subheader("⏱️ Parameter Waktu Layanan")
        min_service = st.slider(
            "Waktu Layanan Minimum (menit)",
            min_value=0.5,
            max_value=5.0,
            value=1.0,
            step=0.5
        )

        max_service = st.slider(
            "Waktu Layanan Maksimum (menit)",
            min_value=1.0,
            max_value=10.0,
            value=3.0,
            step=0.5
        )

        st.markdown("---")

        st.subheader("🕐 Waktu Mulai")
        start_hour = st.slider("Jam Mulai", 0, 23, 8)
        start_minute = st.slider("Menit Mulai", 0, 59, 0)

        st.markdown("---")

        run_simulation = st.button("🚀 Jalankan Simulasi", type="primary", use_container_width=True)
        reset_params = st.button("🔄 Reset Parameter", use_container_width=True)

        if reset_params:
            st.rerun()

    st.title("🍽️ Simulasi Prasmanan di Kantin ITDel")
    st.markdown("""
    **Simulasi Discrete Event System (DES)** untuk analisis kinerja pelayanan kantin 
    dengan variasi jumlah staff dan mahasiswa.
    """)

    if run_simulation:
        with st.spinner("Menjalankan simulasi..."):
            config = Config(
                NUM_MAHASISWA=num_mahasiswa,
                NUM_STAFF_PER_KELOMPOK=num_staff_per_kelompok,
                NUM_KELOMPOK=num_kelompok,
                MIN_SERVICE_TIME=min_service,
                MAX_SERVICE_TIME=max_service,
                START_HOUR=start_hour,
                START_MINUTE=start_minute
            )

            model = KantinPrasmananDES(config)
            results, df = model.run_simulation()

            if results:
                st.success(f"✅ Simulasi selesai! {num_mahasiswa} mahasiswa dilayani.")

                col1, col2, col3, col4 = st.columns(4)

                with col1:
                    st.metric("⏱️ Waktu Tunggu Rata-rata", f"{results['avg_waktu_tunggu']:.2f} menit")

                with col2:
                    st.metric("⏰ Waktu Selesai Terakhir", results['jam_selesai_terakhir'].strftime('%H:%M'))

                with col3:
                    total_staff = num_kelompok * num_staff_per_kelompok
                    st.metric("👨•🍳 Total Staff", f"{total_staff} orang")

                with col4:
                    avg_util = np.mean(list(results['utilisasi_kelompok'].values()))
                    st.metric("📈 Rata-rata Utilisasi", f"{avg_util:.1f}%")

                with st.expander("📋 Detail Hasil Simulasi", expanded=False):
                    col_left, col_right = st.columns(2)

                    with col_left:
                        st.subheader("Statistik Waktu Tunggu")
                        st.write(f"**Rata-rata:** {results['avg_waktu_tunggu']:.2f} menit")
                        st.write(f"**Maksimum:** {results['max_waktu_tunggu']:.2f} menit")
                        st.write(f"**Minimum:** {results['min_waktu_tunggu']:.2f} menit")
                        st.write(f"**Standar Deviasi:** {results['std_waktu_tunggu']:.2f} menit")

                        st.subheader("Statistik Waktu Layanan")
                        st.write(f"**Rata-rata:** {results['avg_waktu_layanan']:.2f} menit")
                        st.write(f"**Total:** {results['total_waktu_layanan']:.2f} menit")

                    with col_right:
                        st.subheader("Utilisasi per Kelompok")
                        for kelompok, util in results['utilisasi_kelompok'].items():
                            st.write(f"**Kelompok {kelompok+1}:** {util:.1f}%")

                        st.subheader("Parameter Simulasi")
                        st.write(f"**Jumlah Mahasiswa:** {num_mahasiswa}")
                        st.write(f"**Jumlah Kelompok:** {num_kelompok}")
                        st.write(f"**Staff per Kelompok:** {num_staff_per_kelompok}")
                        st.write(f"**Total Staff:** {num_kelompok * num_staff_per_kelompok}")
                        st.write(f"**Waktu Mulai:** {start_hour:02d}:{start_minute:02d}")
                        st.write(f"**Rentang Waktu Layanan:** {min_service}-{max_service} menit")

                st.markdown("---")
                st.header("📊 Visualisasi Hasil")

                col1, col2 = st.columns(2)
                with col1:
                    fig_wait = create_wait_time_distribution(df)
                    st.plotly_chart(fig_wait, use_container_width=True)

                with col2:
                    fig_timeline = create_timeline_chart(df)
                    st.plotly_chart(fig_timeline, use_container_width=True)

                col3, col4 = st.columns(2)
                with col3:
                    fig_hourly = create_hourly_distribution_chart(results)
                    st.plotly_chart(fig_hourly, use_container_width=True)

                with col4:
                    fig_boxplot = create_service_time_boxplot(df, config)
                    st.plotly_chart(fig_boxplot, use_container_width=True)

                col5, col6 = st.columns(2)
                with col5:
                    fig_queue = create_queue_length_chart(model)
                    if fig_queue:
                        st.plotly_chart(fig_queue, use_container_width=True)

                with col6:
                    fig_gauge = create_utilization_gauge_chart(results, config)
                    st.plotly_chart(fig_gauge, use_container_width=True)

                st.markdown("---")
                st.subheader("📄 Data Hasil Simulasi")

                with st.expander("Lihat Data", expanded=False):
                    st.dataframe(
                        df.sort_values('id'),
                        hide_index=True,
                        use_container_width=True
                    )

                    csv = df.to_csv(index=False).encode('utf-8')
                    st.download_button(label="📥 Download Data CSV", data=csv, file_name=f"simulasi_kantin_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv", mime="text/csv", use_container_width=True)

            else:
                st.error("❌ Gagal menjalankan simulasi!")

    else:
        st.info("""
        ### 🚀 Mulai Simulasi
        
        **Langkah-langkah:**
        1. Atur parameter simulasi di sidebar kiri
        2. Klik tombol **"Jalankan Simulasi"** 
        3. Tunggu proses simulasi selesai
        4. Lihat hasil dan visualisasi
        
        **Parameter default:**
        - Jumlah Mahasiswa: 500
        - Kelompok Staff: 2 kelompok
        - Staff per Kelompok: 2 orang
        - Total Staff: 4 orang
        - Waktu Layanan: 1-3 menit
        - Jam Mulai: 08:00
        """)

        st.markdown("---")
        st.subheader("🎯 Preview Visualisasi")

        col1, col2 = st.columns(2)
        with col1:
            st.write("📊 **Distribusi Waktu Tunggu**")
            st.info("Chart akan muncul setelah simulasi dijalankan")

        with col2:
            st.write("📈 **Timeline Pelayanan**")
            st.info("Chart akan muncul setelah simulasi dijalankan")

    st.markdown("---")
    st.caption(f"**MODSIM: Discrete Event System (DES)** | Terakhir diupdate: {datetime.now().strftime('%d/%m/%Y %H:%M')}")


if __name__ == "__main__":
    main()
