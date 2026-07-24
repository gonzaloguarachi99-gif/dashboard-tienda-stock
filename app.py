import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime
import numpy as np

# ==========================================
# CONFIGURACIÓN PARA MÓVIL
# ==========================================
st.set_page_config(
    page_title="Dashboard Gerencial - Tienda Stock",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ==========================================
# CSS PARA VISTA MÓVIL
# ==========================================
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
        padding: 1rem;
        border-radius: 12px;
        color: white;
        text-align: center;
        margin-bottom: 1rem;
        box-shadow: 0 4px 20px rgba(0,0,0,0.3);
    }
    .main-header h1 {
        margin: 0;
        font-size: 1.8rem;
        font-weight: 700;
    }
    .main-header p {
        margin: 0.3rem 0 0 0;
        opacity: 0.8;
        font-size: 0.9rem;
    }
    div[data-testid="stMetricValue"] {
        font-size: 2rem !important;
        font-weight: 800 !important;
        color: #0f3460 !important;
    }
    div[data-testid="stMetricLabel"] {
        font-size: 0.85rem !important;
        font-weight: 600 !important;
        color: #4a5568 !important;
    }
    .stButton button {
        padding: 0.8rem !important;
        font-size: 1rem !important;
        border-radius: 10px !important;
    }
    .stSelectbox div[data-baseweb="select"] {
        font-size: 1rem !important;
        min-height: 44px !important;
    }
</style>
""", unsafe_allow_html=True)

# ==========================================
# HEADER
# ==========================================
st.markdown("""
    <div class="main-header">
        <h1>📊 Dashboard Gerencial</h1>
        <p>Ventas y Stock en Tiempo Real</p>
        <p style="font-size: 0.7rem; opacity: 0.6;">
            Última actualización: {}
        </p>
    </div>
""".format(datetime.now().strftime("%H:%M:%S")), unsafe_allow_html=True)

# ==========================================
# GENERAR DATOS DE EJEMPLO
# ==========================================
@st.cache_data(ttl=300)
def generar_datos():
    np.random.seed(42)
    fechas = pd.date_range(start='2026-01-01', end='2026-07-23', freq='D')
    prendas = ['Short', 'Camisa', 'Camiseta', 'Pantalón', 'Vestido', 'Blusa', 'Falda', 'Chaqueta', 'SaiaLon', 'Colete']
    colores = ['Negro', 'Blanco', 'Azul', 'Rojo', 'Verde', 'Amarillo', 'Marron', 'Bege']
    tallas = ['M', 'G', 'GG', 'G1', 'G2', 'G3']
    
    data = []
    for fecha in fechas:
        for _ in range(np.random.randint(5, 20)):
            data.append({
                'fecha': fecha.strftime('%Y-%m-%d'),
                'Fecha_DT': fecha,
                'prenda': np.random.choice(prendas),
                'color': np.random.choice(colores),
                'tamano': np.random.choice(tallas),
                'cant_entradas': np.random.randint(0, 8),
                'cant_salidas': np.random.randint(0, 12)
            })
    
    return pd.DataFrame(data)

# ==========================================
# CARGA DE DATOS
# ==========================================
with st.spinner("🔄 Cargando datos..."):
    df = generar_datos()

if not df.empty:
    # Métricas
    total_ventas = df['cant_salidas'].sum()
    total_entradas = df['cant_entradas'].sum()
    stock_actual = total_entradas - total_ventas
    total_pedidos = len(df)
    
    # ==========================================
    # KPI PRINCIPALES
    # ==========================================
    st.markdown("### 📈 KPIs Principales")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("🛒 Ventas", f"{int(total_ventas):,}")
    with col2:
        st.metric("📦 Stock", f"{int(stock_actual):,}")
    with col3:
        st.metric("📊 Entradas", f"{int(total_entradas):,}")
    with col4:
        st.metric("🏷️ Pedidos", f"{int(total_pedidos):,}")
    
    st.markdown("---")
    
    # ==========================================
    # VENTAS POR PRENDA
    # ==========================================
    st.markdown("### 👕 Ventas por Prenda")
    
    ventas_por_prenda = df.groupby('prenda')['cant_salidas'].sum().reset_index()
    ventas_por_prenda = ventas_por_prenda.sort_values('cant_salidas', ascending=False).head(10)
    
    fig = px.bar(
        ventas_por_prenda,
        x='prenda',
        y='cant_salidas',
        title="Top 10 Prendas Más Vendidas",
        labels={'prenda': 'Prenda', 'cant_salidas': 'Unidades'},
        color='cant_salidas',
        color_continuous_scale='Blues'
    )
    fig.update_layout(height=350, margin=dict(l=10, r=10, t=40, b=10))
    fig.update_traces(textposition='outside', texttemplate='%{y}')
    st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # ==========================================
    # VENTAS POR DÍA
    # ==========================================
    st.markdown("### 📅 Tendencia de Ventas")
    
    df['fecha_corta'] = df['Fecha_DT'].dt.strftime('%Y-%m-%d')
    ventas_por_dia = df.groupby('fecha_corta')['cant_salidas'].sum().reset_index()
    ventas_por_dia = ventas_por_dia.tail(30)
    
    if not ventas_por_dia.empty:
        fig2 = px.line(
            ventas_por_dia,
            x='fecha_corta',
            y='cant_salidas',
            title="Últimos 30 Días",
            labels={'fecha_corta': 'Fecha', 'cant_salidas': 'Unidades'},
            markers=True
        )
        fig2.update_traces(line=dict(color='#0f3460', width=3))
        fig2.update_layout(height=300, margin=dict(l=10, r=10, t=40, b=10))
        st.plotly_chart(fig2, use_container_width=True)
    
    st.markdown("---")
    
    # ==========================================
    # ALERTAS DE STOCK
    # ==========================================
    st.markdown("### 🚨 Alertas de Stock")
    
    stock_por_prenda = df.groupby('prenda').agg(
        Entradas=('cant_entradas', 'sum'),
        Salidas=('cant_salidas', 'sum')
    ).reset_index()
    stock_por_prenda['Stock'] = stock_por_prenda['Entradas'] - stock_por_prenda['Salidas']
    stock_por_prenda['Estado'] = stock_por_prenda['Stock'].apply(
        lambda x: '🟢 Óptimo' if x > 100 else ('🟡 Bajo' if x > 50 else '🔴 Crítico')
    )
    
    alertas = stock_por_prenda[stock_por_prenda['Estado'].isin(['🔴 Crítico', '🟡 Bajo'])]
    
    if not alertas.empty:
        for _, row in alertas.iterrows():
            if row['Estado'] == '🔴 Crítico':
                st.error(f"🚨 **{row['prenda']}** - Stock: {int(row['Stock'])} unidades - {row['Estado']}")
            else:
                st.warning(f"⚠️ **{row['prenda']}** - Stock: {int(row['Stock'])} unidades - {row['Estado']}")
    else:
        st.success("✅ Todas las prendas tienen stock óptimo")
    
    st.markdown("---")
    
    # ==========================================
    # TABLA RESUMEN
    # ==========================================
    with st.expander("📋 Tabla Resumen de Prendas"):
        st.dataframe(
            stock_por_prenda.sort_values('Stock', ascending=False),
            use_container_width=True,
            hide_index=True
        )
    
    # ==========================================
    # FILTRO POR PRENDA
    # ==========================================
    with st.expander("🔍 Ver detalle por Prenda"):
        prendas_opciones = ["TODAS"] + df['prenda'].unique().tolist()
        prenda_filtro = st.selectbox("Selecciona una prenda:", prendas_opciones)
        
        if prenda_filtro != "TODAS":
            df_filtrado = df[df['prenda'] == prenda_filtro]
            st.dataframe(
                df_filtrado[['fecha', 'prenda', 'color', 'tamano', 'cant_salidas']].head(50),
                use_container_width=True,
                hide_index=True
            )
    
    # ==========================================
    # FOOTER
    # ==========================================
    st.caption(f"🔄 Datos actualizados: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    st.caption("📱 Dashboard Gerencial - Tienda Stock")

else:
    st.error("⚠️ No se pudieron cargar los datos.")
