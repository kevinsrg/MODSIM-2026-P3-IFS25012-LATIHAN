import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def create_wait_time_distribution(df: pd.DataFrame):
    fig = px.histogram(
        df,
        x='waktu_tunggu',
        nbins=30,
        title='📊 Distribusi Waktu Tunggu Mahasiswa',
        labels={'waktu_tunggu': 'Waktu Tunggu (menit)', 'count': 'Jumlah Mahasiswa'},
        color_discrete_sequence=['#1f77b4'],
        opacity=0.8
    )
    avg_wait = df['waktu_tunggu'].mean()
    fig.add_vline(x=avg_wait, line_dash="dash", line_color="red",
                  annotation_text=f"Rata-rata: {avg_wait:.2f} menit", annotation_position="top right")
    fig.update_layout(xaxis_title="Waktu Tunggu (menit)", yaxis_title="Frekuensi", showlegend=False, hovermode="x unified")
    return fig


def create_timeline_chart(df: pd.DataFrame):
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df['waktu_datang'], y=df['id'], mode='markers', name='Kedatangan', marker=dict(size=5, color='blue', opacity=0.5), hovertemplate='Mahasiswa ID: %{y}<br>Waktu: %{x:.1f} menit<extra></extra>'))
    fig.add_trace(go.Scatter(x=df['waktu_selesai'], y=df['id'], mode='markers', name='Selesai', marker=dict(size=5, color='green', opacity=0.5), hovertemplate='Mahasiswa ID: %{y}<br>Waktu: %{x:.1f} menit<extra></extra>'))
    fig.update_layout(title='📈 Timeline Kedatangan dan Penyelesaian', xaxis_title="Waktu Simulasi (menit)", yaxis_title="ID Mahasiswa", hovermode="closest", legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1))
    return fig


def create_hourly_distribution_chart(results: dict):
    hours = list(results['distribusi_jam'].keys())
    counts = list(results['distribusi_jam'].values())
    fig = px.bar(x=hours, y=counts, title='🕐 Distribusi Penyelesaian per Jam', labels={'x': 'Jam', 'y': 'Jumlah Mahasiswa'}, color=counts, color_continuous_scale='Viridis')
    fig.update_layout(xaxis_title="Jam", yaxis_title="Jumlah Mahasiswa", coloraxis_showscale=False)
    return fig


def create_service_time_boxplot(df: pd.DataFrame, config):
    kelompok_data = []
    kelompok_labels = []
    for kelompok in sorted(df['kelompok'].unique()):
        kelompok_df = df[df['kelompok'] == kelompok]
        kelompok_data.append(kelompok_df['waktu_layanan'].values)
        kelompok_labels.append(f'Kelompok {kelompok+1}')
    fig = go.Figure()
    for i, data in enumerate(kelompok_data):
        fig.add_trace(go.Box(y=data, name=kelompok_labels[i], boxpoints='outliers', marker_color=px.colors.qualitative.Set2[i % len(px.colors.qualitative.Set2)], hoverinfo='y'))
    fig.update_layout(title='👨•🍳 Waktu Layanan per Kelompok Staff', yaxis_title="Waktu Layanan (menit)", xaxis_title="Kelompok Staff", showlegend=True)
    return fig


def create_queue_length_chart(model):
    if not model.statistics['queue_lengths']:
        return None
    queue_df = pd.DataFrame(model.statistics['queue_lengths'])
    fig = px.line(queue_df, x='time', y='queue_length', title='📊 Panjang Antrian Sepanjang Waktu', labels={'time': 'Waktu Simulasi (menit)', 'queue_length': 'Panjang Antrian'}, color_discrete_sequence=['#ff7f0e'])
    fig.update_layout(xaxis_title="Waktu (menit)", yaxis_title="Panjang Antrian", hovermode="x unified")
    return fig


def create_utilization_gauge_chart(results: dict, config):
    avg_util = np.mean(list(results['utilisasi_kelompok'].values()))
    fig = go.Figure(go.Indicator(mode="gauge+number+delta", value=avg_util, title={'text': f"Rata-rata Utilisasi Staff ({config.NUM_KELOMPOK} kelompok)"}, delta={'reference': 80}, gauge={'axis': {'range': [0, 100]}, 'bar': {'color': "darkblue"}, 'steps': [{'range': [0, 50], 'color': "lightgray"}, {'range': [50, 80], 'color': "gray"}, {'range': [80, 100], 'color': "darkgray"}], 'threshold': {'line': {'color': "red", 'width': 4}, 'thickness': 0.75, 'value': 90}}))
    fig.update_layout(height=300)
    return fig
