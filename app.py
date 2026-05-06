import streamlit as st
import numpy as np
import matplotlib.pyplot as plt

# Configuração da Página
st.set_page_config(page_title="Simulador Solar Itajubá", layout="wide")

st.title("☀️ Simulador de Irradiância: Itajubá-MG")
st.markdown("---")

# Barra Lateral com Sliders
st.sidebar.header("Parâmetros de Entrada")
dia = st.sidebar.slider("Dia do Ano (n)", 1, 365, 172)
hora = st.sidebar.slider("Hora Local (h)", 0.0, 23.5, 12.0, 0.5)
temp_sol = st.sidebar.number_input("Temperatura do Sol (K)", value=5777)

# --- Lógica Física ---
lat = -22.508 # Itajubá
h_planck = 6.626e-34; c = 3.0e8; k_boltz = 1.38e-23; R_sol = 6.96e8; d_media = 1.496e11

# 1. Cálculo da Irradiância TOA (Planck + Diluição)
lambdas = np.linspace(200, 3000, 500) * 1e-9
radiancia = (2*h_planck*c**2)/(lambdas**5) * (1/(np.exp((h_planck*c)/(lambdas*k_boltz*temp_sol))-1))
fator_diluicao = (R_sol / d_media)**2
irrad_toa = radiancia * fator_diluicao * 1e-9 # W/m2/nm

# 2. Geometria Solar (Cálculo do Seno da Elevação)
delta = 23.45 * np.sin(np.deg2rad(360/365 * (284 + dia)))
omega = 15 * (hora - 12)
sen_alpha = np.sin(np.deg2rad(lat)) * np.sin(np.deg2rad(delta)) + \
            np.cos(np.deg2rad(lat)) * np.cos(np.deg2rad(delta)) * np.cos(np.deg2rad(omega))
sen_alpha = max(0, sen_alpha) # Se for < 0, é noite

# --- Exibição de Resultados ---
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Elevação Solar", f"{np.degrees(np.arcsin(sen_alpha)):.2f}°")
with col2:
    # Aproximação da irradiância total (Área sob a curva * seno da elevação)
    total_w = 1361 * sen_alpha
    st.metric("Irradiância Estimada", f"{total_w:.2f} W/m²")
with col3:
    st.metric("Pico de Wien", f"{2.898e-3 / temp_sol * 1e9:.1f} nm")

# --- Gráfico Interativo ---
fig, ax = plt.subplots(figsize=(10, 4))
ax.plot(lambdas*1e9, irrad_toa, color='gold', label='Topo da Atmosfera (TOA)')
ax.fill_between(lambdas*1e9, irrad_toa * sen_alpha, color='orange', alpha=0.4, label='Estimativa Superfície')
ax.set_xlabel("Comprimento de onda (nm)")
ax.set_ylabel("Irradiância (W/m² nm)")
ax.legend()
st.pyplot(fig)

st.info("Ferramenta desenvolvida para a disciplina de Radiação Atmosférica - UNIFEI.")
