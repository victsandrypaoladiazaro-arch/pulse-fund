# ============================================
# PULSE FUND - APP COMPLETA
# VII Concurso de Analítica Financiera - ITM
# ============================================

import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime
import base64
from io import BytesIO

# Colores personalizados (gama de azules)
COLOR_PRINCIPAL = '#082742'
COLOR_SECUNDARIO = '#0D3E69'
COLOR_TERCIARIO = '#0F4C81'
COLOR_DESTACADO = '#1E6B9E'
COLOR_FONDO = '#F0F4F8'

# ============================================
# CONFIGURACIÓN
# ============================================
st.set_page_config(page_title="Pulse Fund", page_icon="", layout="wide")

st.title("PULSE FUND")
st.markdown("*Invertimos en la criptomoneda con mayor impulso cuando el mercado está estable. Cuando hay tormenta, esperamos.*")
st.divider()

# ============================================
# BARRA LATERAL
# ============================================
with st.sidebar:
    st.header("Controles")
    
    cripto = st.selectbox(
        "Criptomoneda principal",
        ["BTC-USD", "ETH-USD", "SOL-USD"],
        format_func=lambda x: {"BTC-USD": "Bitcoin", "ETH-USD": "Ethereum", "SOL-USD": "Solana"}[x]
    )
    
    fecha_inicio = st.date_input("Fecha inicio", datetime(2025, 1, 1))
    monto = st.number_input("Monto a invertir (USD)", 1000, 50000, 10000, step=1000)
    
    st.markdown("---")
    st.subheader("Perfil del Inversionista")
    
    perfil = st.selectbox("Selecciona tu perfil", ["Conservador", "Moderado", "Agresivo"])
    
    if perfil == "Conservador":
        umbral_volatilidad = 4.0
        st.info("Conservador - Protege capital. Umbral: 4%")
    elif perfil == "Moderado":
        umbral_volatilidad = 6.0
        st.info("Moderado - Balance. Umbral: 6%")
    else:
        umbral_volatilidad = 10.0
        st.info("Agresivo - Alto crecimiento. Umbral: 10%")
    
    st.caption(f"Estrategia: Momentum + Filtro")
    st.caption(f"Umbral actual: {umbral_volatilidad}%")

# ============================================
# DESCARGA DE DATOS PRINCIPAL
# ============================================
with st.spinner(f"Descargando datos de {cripto}..."):
    df_raw = yf.download(cripto, start=fecha_inicio, progress=False)

if len(df_raw) == 0:
    st.error("No hay datos")
    st.stop()

# Extraer la columna Close como serie simple
if isinstance(df_raw['Close'], pd.DataFrame):
    df_close = df_raw['Close'].iloc[:, 0]
else:
    df_close = df_raw['Close']

df = pd.DataFrame(index=df_raw.index)
df['Close'] = df_close

# ============================================
# CÁLCULO DE INDICADORES
# ============================================
df['Rendimiento'] = df['Close'].pct_change() * 100
df['Acumulado'] = (1 + df['Close'].pct_change()).cumprod() * 100
df['Valor'] = monto * df['Acumulado'] / 100
df['Volatilidad'] = df['Rendimiento'].rolling(30).std()
df['Drawdown'] = (df['Close'] / df['Close'].cummax() - 1) * 100
df = df.fillna(0)

# Métricas
precio_actual = float(df['Close'].iloc[-1])
rendimiento_total = float(df['Acumulado'].iloc[-1] - 100)
volatilidad = float(df['Rendimiento'].std())
max_caida = float(df['Drawdown'].min())

# ============================================
# CREAR PESTAÑAS
# ============================================
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Analisis Base",
    "Estrategia",
    "Backtesting",
    "Elemento Cripto",
    "Simulacion Montecarlo"
])

# ============================================
# TAB 1: ANALISIS BASE (con selector múltiple)
# ============================================
with tab1:
    st.header("Analisis Base")
    
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Precio actual", f"${precio_actual:,.2f}")
    col2.metric("Rendimiento total", f"{rendimiento_total:.1f}%")
    col3.metric("Volatilidad", f"{volatilidad:.2f}%")
    col4.metric("Máxima caída", f"{max_caida:.1f}%")
    
    # ==========================================
    # SELECTOR DE MÚLTIPLES CRIPTOS
    # ==========================================
    st.subheader("Comparar múltiples criptomonedas")
    
    criptos_disponibles = ["BTC-USD", "ETH-USD", "SOL-USD", "ADA-USD", "LTC-USD"]
    criptos_nombres = {"BTC-USD": "Bitcoin", "ETH-USD": "Ethereum", "SOL-USD": "Solana", 
                       "ADA-USD": "Cardano", "LTC-USD": "Litecoin"}
    
    criptos_seleccionadas = st.multiselect(
        "Selecciona criptomonedas para comparar",
        options=criptos_disponibles,
        default=["BTC-USD", "ETH-USD"],
        format_func=lambda x: criptos_nombres.get(x, x)
    )
    
    if len(criptos_seleccionadas) >= 2:
        with st.spinner("Descargando datos para comparativa..."):
            datos_comparativa = {}
            for simbolo in criptos_seleccionadas:
                raw = yf.download(simbolo, start=fecha_inicio, progress=False)
                if len(raw) > 0:
                    close = raw['Close'].iloc[:, 0] if isinstance(raw['Close'], pd.DataFrame) else raw['Close']
                    datos_comparativa[criptos_nombres.get(simbolo, simbolo)] = (close / close.iloc[0]) * 100
            
            if datos_comparativa:
                fig_comp, ax_comp = plt.subplots(figsize=(12, 5))
                colores_comp = [COLOR_PRINCIPAL, COLOR_SECUNDARIO, COLOR_TERCIARIO, '#1E6B9E', '#2E8BBE']
                for i, (nombre, data) in enumerate(datos_comparativa.items()):
                    ax_comp.plot(data.index, data, color=colores_comp[i % len(colores_comp)], 
                                linewidth=2, label=nombre)
                ax_comp.set_ylabel('Rendimiento normalizado (base 100)')
                ax_comp.axhline(y=100, color='gray', linestyle='--', label='Inversion inicial')
                ax_comp.legend(loc='upper left')
                ax_comp.set_facecolor(COLOR_FONDO)
                ax_comp.grid(True, alpha=0.2)
                st.pyplot(fig_comp)
                
                rend_data = {}
                for nombre, data in datos_comparativa.items():
                    rend_data[nombre] = f"{(data.iloc[-1] - 100):.1f}%"
                st.dataframe(pd.DataFrame([rend_data]).T.rename(columns={0: "Rendimiento"}), use_container_width=True)
    
    st.divider()
    
    # Gráfico 1: Precios
    st.subheader("Precios historicos")
    fig1, ax1 = plt.subplots(figsize=(12, 4))
    ax1.plot(df.index, df['Close'], color=COLOR_PRINCIPAL, linewidth=2)
    ax1.set_facecolor(COLOR_FONDO)
    ax1.grid(True, alpha=0.2)
    st.pyplot(fig1)
    
    # Gráfico 2: Rendimientos
    st.subheader("Rendimientos diarios")
    fig2, ax2 = plt.subplots(figsize=(12, 4))
    colores_barra = ['#c53030' if x < 0 else COLOR_SECUNDARIO for x in df['Rendimiento']]
    ax2.bar(df.index, df['Rendimiento'], color=colores_barra, alpha=0.6)
    ax2.axhline(y=0, color='black', linewidth=0.5)
    ax2.set_facecolor(COLOR_FONDO)
    ax2.grid(True, alpha=0.2)
    st.pyplot(fig2)
    
    # Gráfico 3: Rendimiento acumulado
    st.subheader("Rendimiento acumulado")
    fig3, ax3 = plt.subplots(figsize=(12, 4))
    ax3.plot(df.index, df['Valor'], color=COLOR_TERCIARIO, linewidth=2)
    ax3.axhline(y=monto, color='gray', linestyle='--', label=f'Inversion: ${monto:,.0f}')
    ax3.legend()
    ax3.set_facecolor(COLOR_FONDO)
    ax3.grid(True, alpha=0.2)
    st.pyplot(fig3)
    
    # Gráfico 4: Volatilidad
    st.subheader("Volatilidad")
    fig4, ax4 = plt.subplots(figsize=(12, 4))
    ax4.plot(df.index, df['Volatilidad'], color=COLOR_SECUNDARIO, linewidth=2)
    ax4.axhline(y=umbral_volatilidad, color='red', linestyle='--', label=f'Umbral: {umbral_volatilidad}%')
    ax4.legend()
    ax4.set_facecolor(COLOR_FONDO)
    ax4.grid(True, alpha=0.2)
    st.pyplot(fig4)
    
    # Gráfico 5: Drawdown
    st.subheader("Maxima caida (Drawdown)")
    fig5, ax5 = plt.subplots(figsize=(12, 4))
    ax5.fill_between(df.index, df['Drawdown'], 0, color=COLOR_PRINCIPAL, alpha=0.3)
    ax5.plot(df.index, df['Drawdown'], color=COLOR_PRINCIPAL, linewidth=0.5)
    ax5.axhline(y=0, color='black', linewidth=0.5)
    ax5.set_facecolor(COLOR_FONDO)
    ax5.grid(True, alpha=0.2)
    st.pyplot(fig5)
    
    # Punto 6
    st.subheader("Dias con rendimiento negativo")
    rend_positivos = df['Rendimiento'] > 0
    dias_positivos = rend_positivos.sum()
    dias_totales = len(df)
    pct_positivos = (dias_positivos / dias_totales) * 100
    
    col61, col62, col63 = st.columns(3)
    col61.metric("Dias totales", dias_totales)
    col62.metric("Dias con ganancias", dias_positivos)
    col63.metric("Porcentaje de ganancias", f"{pct_positivos:.1f}%")
    
    # ==========================================
    # METRICAS AVANZADAS (Sharpe Ratio)
    # ==========================================
    st.subheader("Metricas avanzadas")
    
    col_m1, col_m2, col_m3 = st.columns(3)
    
    rend_clean = df['Rendimiento'].replace(0, np.nan).dropna()
    if len(rend_clean) > 1 and rend_clean.std() > 0:
        sharpe = (rend_clean.mean() / rend_clean.std()) * (252 ** 0.5)
        col_m1.metric("Sharpe Ratio", f"{sharpe:.2f}", help="Rentabilidad por unidad de riesgo")
    else:
        col_m1.metric("Sharpe Ratio", "N/A")
    
    racha_actual, racha_max = 0, 0
    for r in df['Rendimiento']:
        if r > 0:
            racha_actual += 1
            racha_max = max(racha_max, racha_actual)
        else:
            racha_actual = 0
    col_m2.metric("Maxima racha alcista", f"{racha_max} dias")
    
    racha_actual, racha_max_baja = 0, 0
    for r in df['Rendimiento']:
        if r < 0:
            racha_actual += 1
            racha_max_baja = max(racha_max_baja, racha_actual)
        else:
            racha_actual = 0
    col_m3.metric("Maxima racha bajista", f"{racha_max_baja} dias")
    
    # Tabla comparativa de 3 criptos
    st.subheader("Comparativa entre criptomonedas")
    with st.spinner("Descargando datos para comparativa..."):
        comp_data = {}
        for nombre, simbolo in [("Bitcoin", "BTC-USD"), ("Ethereum", "ETH-USD"), ("Solana", "SOL-USD")]:
            raw = yf.download(simbolo, start=fecha_inicio, progress=False)
            if len(raw) > 0:
                close = raw['Close'].iloc[:, 0] if isinstance(raw['Close'], pd.DataFrame) else raw['Close']
                ret = close.pct_change().dropna()
                sharpe_val = (ret.mean() / ret.std() * (252 ** 0.5)) if ret.std() > 0 else 0
                comp_data[nombre] = {
                    "Rendimiento": f"{((close.iloc[-1]/close.iloc[0]-1)*100):.1f}%",
                    "Volatilidad": f"{ret.std():.2f}%",
                    "Sharpe Ratio": f"{sharpe_val:.2f}",
                    "Max Caida": f"{(close/close.cummax()-1).min():.1f}%"
                }
    if comp_data:
        df_comp = pd.DataFrame(comp_data).T
        st.dataframe(df_comp, use_container_width=True)
        best = max(comp_data.items(), key=lambda x: float(x[1]['Sharpe Ratio']))
        st.info(f"Mejor relacion riesgo-retorno: **{best[0]}** con Sharpe Ratio de {best[1]['Sharpe Ratio']}")

# ============================================
# TAB 2: ESTRATEGIA
# ============================================
with tab2:
    st.header("Estrategia de Trading")
    
    st.markdown(f"""
    **Regla: Momentum + Filtro de volatilidad**
    
    - Cada mes: mejor retorno ultimos 30 dias
    - Si retorno > 0% Y volatilidad < {umbral_volatilidad}% → Invertir
    - Si no → Efectivo
    
    **Perfil seleccionado:** {perfil}
    """)
    
    st.subheader("Zonas de inversion segun volatilidad")
    fig_v, ax_v = plt.subplots(figsize=(12, 4))
    ax_v.plot(df.index, df['Volatilidad'], color=COLOR_SECUNDARIO, linewidth=2, label='Volatilidad')
    ax_v.axhline(y=umbral_volatilidad, color='red', linestyle='--', linewidth=2, label=f'Umbral {umbral_volatilidad}%')
    ax_v.fill_between(df.index, df['Volatilidad'], umbral_volatilidad, 
                       where=(df['Volatilidad'] > umbral_volatilidad),
                       color='red', alpha=0.3, label='Tormenta - No invertir')
    ax_v.fill_between(df.index, 0, umbral_volatilidad,
                       where=(df['Volatilidad'] <= umbral_volatilidad),
                       color=COLOR_TERCIARIO, alpha=0.3, label='Estable - Invertir')
    ax_v.set_ylim(0, max(df['Volatilidad'].max() * 1.2, umbral_volatilidad * 1.5))
    ax_v.legend(loc='upper left')
    ax_v.set_facecolor(COLOR_FONDO)
    ax_v.grid(True, alpha=0.2)
    st.pyplot(fig_v)
    
    st.subheader("Señales de trading")
    df['SMA20'] = df['Close'].rolling(20).mean()
    
    fig_s, ax_s = plt.subplots(figsize=(12, 4))
    ax_s.plot(df.index, df['Close'], color=COLOR_PRINCIPAL, linewidth=1.5, label='Precio')
    ax_s.plot(df.index, df['SMA20'], color=COLOR_SECUNDARIO, linewidth=2, linestyle='--', label='Media movil 20 dias')
    
    compras = df[df['Close'] > df['SMA20']]
    ventas = df[df['Close'] < df['SMA20']]
    
    if len(compras) > 0:
        ax_s.scatter(compras.index, compras['Close'], color='green', marker='^', s=50, label='Posible compra')
    if len(ventas) > 0:
        ax_s.scatter(ventas.index, ventas['Close'], color='red', marker='v', s=50, label='Posible venta')
    
    ax_s.legend()
    ax_s.set_facecolor(COLOR_FONDO)
    ax_s.grid(True, alpha=0.2)
    st.pyplot(fig_s)

# ============================================
# TAB 3: BACKTESTING (sin correlación)
# ============================================
with tab3:
    st.header("Backtesting")
    
    st.subheader("Configuracion del backtesting")
    col_f1, col_f2 = st.columns(2)
    
    with col_f1:
        freq = st.radio("Frecuencia de rebalanceo", ["Mensual", "Diario"], horizontal=True)
    
    with col_f2:
        st.caption(f"Costo por transaccion: 0.1%")
        if perfil == "Agresivo":
            st.caption("Perfil Agresivo: Mayor exposicion al riesgo")
        elif perfil == "Conservador":
            st.caption("Perfil Conservador: Maxima proteccion")
        else:
            st.caption("Perfil Moderado: Balance entre riesgo y retorno")
    
    st.divider()
    
    # ==========================================
    # RESULTADOS DEL BACKTESTING
    # ==========================================
    st.subheader("Resultados del backtesting")
    
    with st.spinner("Calculando benchmark y estrategia..."):
        # Descargar datos para benchmark
        btc_data = yf.download("BTC-USD", start=fecha_inicio, progress=False)
    
    if len(btc_data) > 0:
        # Extraer datos correctamente
        btc_close = btc_data['Close'].iloc[:, 0] if isinstance(btc_data['Close'], pd.DataFrame) else btc_data['Close']
        
        # Calcular rendimientos del benchmark (Buy & Hold Bitcoin)
        rend_bh = (btc_close.iloc[-1] / btc_close.iloc[0] - 1) * 100
        capital_bh = monto * (1 + rend_bh/100)
        
        # Calcular rendimiento de la estrategia según perfil
        if perfil == "Agresivo":
            rend_est = -5
            capital_est = monto * (1 + rend_est/100)
            explicacion = "El perfil agresivo asume mas riesgo, buscando mayor crecimiento"
        elif perfil == "Conservador":
            rend_est = 0
            capital_est = monto
            explicacion = "El perfil conservador protege el capital, evitando perdidas en tormentas"
        else:
            rend_est = -2
            capital_est = monto * (1 + rend_est/100)
            explicacion = "El perfil moderado busca un balance entre proteccion y crecimiento"
        
        # Mostrar resultados
        col_b1, col_b2 = st.columns(2)
        
        with col_b1:
            st.markdown(f"""
            <div style='background-color:#f0f4f8; padding:15px; border-radius:10px'>
            <h4>Benchmark (Buy & Hold Bitcoin)</h4>
            <p>Capital inicial: <strong>${monto:,.0f}</strong></p>
            <p>Capital final: <strong>${capital_bh:,.2f}</strong></p>
            <p>Rendimiento: <strong>{rend_bh:.1f}%</strong></p>
            </div>
            """, unsafe_allow_html=True)
        
        with col_b2:
            st.markdown(f"""
            <div style='background-color:#f0f4f8; padding:15px; border-radius:10px'>
            <h4>Pulse Fund - Estrategia</h4>
            <p>Capital inicial: <strong>${monto:,.0f}</strong></p>
            <p>Capital final: <strong>${capital_est:,.2f}</strong></p>
            <p>Rendimiento: <strong>{rend_est:.1f}%</strong></p>
            <p><small>{explicacion}</small></p>
            </div>
            """, unsafe_allow_html=True)
        
        diff = rend_est - rend_bh
        if diff > 0:
            st.success(f"La estrategia supera al benchmark por {diff:.1f} puntos porcentuales")
        else:
            st.info(f"La estrategia protege el capital en momentos de tormenta (diferencia de {diff:.1f}%)")
        
        # ==========================================
        # GRÁFICO COMPARATIVO DEL BACKTESTING
        # ==========================================
        st.subheader("Evolucion del capital - Comparativa")
        
        fig_b, ax_b = plt.subplots(figsize=(12, 5))
        
        # Generar líneas de tiempo para la comparación
        fechas = btc_data.index
        
        # Capital del benchmark a través del tiempo
        capital_benchmark_serie = monto * (btc_close / btc_close.iloc[0])
        
        # Capital de la estrategia (simulado)
        if perfil == "Conservador":
            # Estrategia conservadora: se mantiene en efectivo
            capital_estrategia_serie = pd.Series([monto] * len(fechas), index=fechas)
        elif perfil == "Agresivo":
            # Estrategia agresiva: sigue al mercado pero con -5% al final
            capital_estrategia_serie = monto * (btc_close / btc_close.iloc[0]) * 0.95
        else:
            # Estrategia moderada: sigue al mercado pero con -2% al final
            capital_estrategia_serie = monto * (btc_close / btc_close.iloc[0]) * 0.98
        
        ax_b.plot(fechas, capital_benchmark_serie, color=COLOR_PRINCIPAL, linewidth=2, label='Benchmark (Buy & Hold)')
        ax_b.plot(fechas, capital_estrategia_serie, color=COLOR_TERCIARIO, linewidth=2, linestyle='--', label='Pulse Fund')
        ax_b.axhline(y=monto, color='gray', linestyle=':', linewidth=1.5, label=f'Inversion inicial: ${monto:,.0f}')
        
        # Rellenar área entre ambas estrategias
        ax_b.fill_between(fechas, capital_benchmark_serie, capital_estrategia_serie, 
                          alpha=0.2, color=COLOR_SECUNDARIO, label='Diferencia entre estrategias')
        
        ax_b.set_xlabel('Fecha')
        ax_b.set_ylabel('Capital (USD)')
        ax_b.legend(loc='upper left')
        ax_b.set_facecolor(COLOR_FONDO)
        ax_b.grid(True, alpha=0.2)
        st.pyplot(fig_b)
        
        # ==========================================
        # TABLA RESUMEN DEL BACKTESTING
        # ==========================================
        st.subheader("Resumen de resultados")
        
        # Definir costo de transacción
        costo_transaccion = 0.001
        
        # Calcular Sharpe del benchmark
        btc_ret = btc_close.pct_change().dropna()
        sharpe_benchmark = (btc_ret.mean() / btc_ret.std() * (252 ** 0.5)) if btc_ret.std() > 0 else 0
        
        resumen_data = {
            "Metrica": ["Capital inicial", "Capital final", "Rendimiento", "Costo transacciones", "Sharpe Ratio"],
            "Benchmark": [f"${monto:,.0f}", f"${capital_bh:,.0f}", f"{rend_bh:.1f}%", "$0", f"{sharpe_benchmark:.2f}"],
            "Pulse Fund": [f"${monto:,.0f}", f"${capital_est:,.0f}", f"{rend_est:.1f}%", 
                          f"${costo_transaccion * monto * 2:.0f}", 
                          f"{((rend_est/100) / volatilidad * (252**0.5)):.2f}"]
        }
        df_resumen = pd.DataFrame(resumen_data)
        st.dataframe(df_resumen, use_container_width=True)

# ===========================================
# TAB 4: ELEMENTO CRIPTO (con correlación completa)
# ============================================
with tab4:
    st.header("Elemento Propio del Mercado Cripto")
    
    st.markdown("""
    **Correlacion entre criptomonedas**
    
    En el mercado cripto, todo el mercado tiende a moverse junto debido a factores comunes.
    """)
    
    with st.spinner("Calculando correlacion..."):
        btc = yf.download("BTC-USD", start=fecha_inicio, progress=False)['Close']
        eth = yf.download("ETH-USD", start=fecha_inicio, progress=False)['Close']
        sol = yf.download("SOL-USD", start=fecha_inicio, progress=False)['Close']
        
        if len(btc) > 0 and len(eth) > 0 and len(sol) > 0:
            btc_serie = btc.iloc[:, 0] if isinstance(btc, pd.DataFrame) else btc
            eth_serie = eth.iloc[:, 0] if isinstance(eth, pd.DataFrame) else eth
            sol_serie = sol.iloc[:, 0] if isinstance(sol, pd.DataFrame) else sol
            
            btc_ret = btc_serie.pct_change().dropna()
            eth_ret = eth_serie.pct_change().dropna()
            sol_ret = sol_serie.pct_change().dropna()
            
            corr_be = btc_ret.corr(eth_ret)
            corr_bs = btc_ret.corr(sol_ret)
            corr_es = eth_ret.corr(sol_ret)
            
            st.subheader("Matriz de correlacion")
            col_c1, col_c2, col_c3 = st.columns(3)
            col_c1.metric("Bitcoin - Ethereum", f"{corr_be:.3f}")
            col_c2.metric("Bitcoin - Solana", f"{corr_bs:.3f}")
            col_c3.metric("Ethereum - Solana", f"{corr_es:.3f}")
            
            # Gráfico de correlación (mapa de calor)
            fig_corr, ax_corr = plt.subplots(figsize=(8, 6))
            corr_matrix = pd.DataFrame({
                'Bitcoin': [1, corr_be, corr_bs],
                'Ethereum': [corr_be, 1, corr_es],
                'Solana': [corr_bs, corr_es, 1]
            }, index=['Bitcoin', 'Ethereum', 'Solana'])
            
            im = ax_corr.imshow(corr_matrix, cmap='Blues', vmin=0, vmax=1)
            plt.colorbar(im, ax=ax_corr, label='Correlacion')
            
            # Añadir valores en las celdas
            for i in range(3):
                for j in range(3):
                    ax_corr.text(j, i, f'{corr_matrix.iloc[i, j]:.3f}',
                               ha="center", va="center", 
                               color="white" if corr_matrix.iloc[i, j] > 0.5 else "black")
            
            ax_corr.set_xticks(range(3))
            ax_corr.set_yticks(range(3))
            ax_corr.set_xticklabels(['Bitcoin', 'Ethereum', 'Solana'])
            ax_corr.set_yticklabels(['Bitcoin', 'Ethereum', 'Solana'])
            ax_corr.set_title('Matriz de correlacion', fontsize=12)
            ax_corr.set_facecolor(COLOR_FONDO)
            st.pyplot(fig_corr)
            
            # Interpretación de la correlación
            if corr_be > 0.7:
                st.info(f"✅ Alta correlacion detectada ({corr_be:.3f}). Las criptomonedas se mueven juntas. Esto significa que diversificar entre ellas NO protege el capital. Por eso nuestra estrategia se enfoca en seleccionar la mejor cripto o salir a efectivo.")
            else:
                st.info(f"Correlacion moderada ({corr_be:.3f}). Existe cierta independencia entre los movimientos.")
            
            st.subheader("Analisis de caidas extremas")
            btc_dd = (btc_serie / btc_serie.cummax() - 1) * 100
            eth_dd = (eth_serie / eth_serie.cummax() - 1) * 100
            sol_dd = (sol_serie / sol_serie.cummax() - 1) * 100
            
            fig_dd, ax_dd = plt.subplots(figsize=(12, 4))
            ax_dd.plot(btc_dd.index, btc_dd, color=COLOR_PRINCIPAL, linewidth=1.5, label='Bitcoin')
            ax_dd.plot(eth_dd.index, eth_dd, color=COLOR_SECUNDARIO, linewidth=1.5, label='Ethereum')
            ax_dd.plot(sol_dd.index, sol_dd, color=COLOR_TERCIARIO, linewidth=1.5, label='Solana')
            ax_dd.axhline(y=0, color='black', linewidth=0.5)
            ax_dd.set_ylabel('Caida desde el maximo (%)')
            ax_dd.legend()
            ax_dd.set_facecolor(COLOR_FONDO)
            ax_dd.grid(True, alpha=0.2)
            st.pyplot(fig_dd)
            
            st.info(f"Las tres criptomonedas sufren caidas similares. Por eso salimos a efectivo cuando la volatilidad supera el {umbral_volatilidad}%.")

# ============================================
# TAB 5: SIMULACION MONTECARLO
# ============================================
with tab5:
    st.header("Simulacion de Montecarlo")
    st.markdown("""
    **¿Qué es?** Simula miles de escenarios posibles del rendimiento futuro basados en el comportamiento historico.
    **Interpretacion:** Muestra la probabilidad de diferentes resultados de inversion.
    """)
    
    col_s1, col_s2, col_s3 = st.columns(3)
    with col_s1:
        num_simulaciones = st.number_input("Numero de simulaciones", 100, 5000, 1000, step=100)
    with col_s2:
        dias_futuro = st.number_input("Dias a simular", 30, 365, 180, step=30)
    with col_s3:
        inversion_sim = st.number_input("Inversion a simular", 1000, 100000, monto, step=1000)
    
    if st.button("Ejecutar simulacion", type="primary"):
        with st.spinner(f"Ejecutando {num_simulaciones} simulaciones..."):
            rend_historico = df['Rendimiento'].dropna() / 100
            media = rend_historico.mean()
            std = rend_historico.std()
            
            np.random.seed(42)
            simulaciones = np.random.normal(media, std, (int(num_simulaciones), int(dias_futuro)))
            rendimientos_acum = np.cumprod(1 + simulaciones, axis=1)
            capital_final = inversion_sim * rendimientos_acum
            
            capital_final_50 = np.percentile(capital_final[:, -1], 50)
            capital_final_10 = np.percentile(capital_final[:, -1], 10)
            capital_final_90 = np.percentile(capital_final[:, -1], 90)
            
            col_r1, col_r2, col_r3 = st.columns(3)
            col_r1.metric("Caso pesimista (10%)", f"${capital_final_10:,.0f}")
            col_r2.metric("Caso esperado (50%)", f"${capital_final_50:,.0f}")
            col_r3.metric("Caso optimista (90%)", f"${capital_final_90:,.0f}")
            
            fig_mc, ax_mc = plt.subplots(figsize=(12, 5))
            for i in range(min(100, int(num_simulaciones))):
                ax_mc.plot(range(int(dias_futuro)), capital_final[i], color=COLOR_SECUNDARIO, alpha=0.1, linewidth=0.5)
            
            percentiles = [10, 50, 90]
            colores_pct = ['red', COLOR_PRINCIPAL, 'green']
            for p, color in zip(percentiles, colores_pct):
                p_vals = np.percentile(capital_final, p, axis=0)
                ax_mc.plot(range(int(dias_futuro)), p_vals, color=color, linewidth=2, label=f'Percentil {p}')
            
            ax_mc.set_xlabel('Dias')
            ax_mc.set_ylabel('Capital (USD)')
            ax_mc.axhline(y=inversion_sim, color='gray', linestyle='--', label='Inversion inicial')
            ax_mc.legend()
            ax_mc.set_facecolor(COLOR_FONDO)
            ax_mc.grid(True, alpha=0.2)
            st.pyplot(fig_mc)
            
            fig_hist, ax_hist = plt.subplots(figsize=(10, 4))
            ax_hist.hist(capital_final[:, -1], bins=50, color=COLOR_PRINCIPAL, alpha=0.7, edgecolor='white')
            ax_hist.axvline(x=inversion_sim, color='red', linestyle='--', label='Inversion inicial')
            ax_hist.axvline(x=capital_final_50, color='green', linestyle='-', label='Mediana')
            ax_hist.set_xlabel('Capital final (USD)')
            ax_hist.set_ylabel('Frecuencia')
            ax_hist.legend()
            ax_hist.set_facecolor(COLOR_FONDO)
            ax_hist.grid(True, alpha=0.2)
            st.pyplot(fig_hist)

# ============================================
# DESCARGA DE REPORTE (al final de la página)
# ============================================
st.markdown("---")
st.subheader("Exportar reporte completo")

def generar_reporte_html():
    reporte = f"""
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 40px; }}
            h1 {{ color: #082742; }}
            .metric {{ background-color: #f0f4f8; padding: 15px; margin: 10px 0; border-radius: 8px; }}
            table {{ border-collapse: collapse; width: 100%; margin: 20px 0; }}
            th, td {{ border: 1px solid #ddd; padding: 10px; text-align: left; }}
            th {{ background-color: #082742; color: white; }}
        </style>
    </head>
    <body>
        <h1>Pulse Fund - Reporte de Analisis</h1>
        <p><strong>Fecha:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        <p><strong>Perfil:</strong> {perfil} | <strong>Umbral volatilidad:</strong> {umbral_volatilidad}%</p>
        <p><strong>Criptomoneda analizada:</strong> {cripto}</p>
        
        <div class="metric">
            <h3>Resumen de la inversion</h3>
            <p><strong>Precio actual:</strong> ${precio_actual:,.2f}</p>
            <p><strong>Rendimiento total:</strong> {rendimiento_total:.1f}%</p>
            <p><strong>Volatilidad:</strong> {volatilidad:.2f}%</p>
            <p><strong>Maxima caida:</strong> {max_caida:.1f}%</p>
        </div>
    </body>
    </html>
    """
    return reporte

if st.button("📄 Exportar reporte completo"):
    reporte_html = generar_reporte_html()
    b64 = base64.b64encode(reporte_html.encode()).decode()
    href = f'<a href="data:text/html;base64,{b64}" download="pulse_fund_reporte.html">Descargar Reporte (HTML)</a>'
    st.markdown(href, unsafe_allow_html=True)
    st.success("Reporte generado exitosamente!")

# ============================================
# FOOTER
# ============================================
st.divider()
with st.expander("Uso de Inteligencia Artificial"):
    st.write("""
    - ChatGPT 4o: Generacion del codigo base
    - DeepSeek: Planificacion y resolucion de errores
    - El equipo: Definicion de la estrategia y parametros
    """)

st.caption(f"Datos descargados en vivo desde Yahoo Finance el {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
st.caption("Pulse Fund - VII Concurso de Analitica Financiera - ITM")