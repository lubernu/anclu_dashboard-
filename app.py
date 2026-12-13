import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

# -----------------------------------------------------------------------------
# 1. CONFIGURACIÓN DE PÁGINA Y ESTILO CORPORATIVO OSCURO (GRAFITO + ROJO + BLANCO)
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Reporte General de Ventas",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
        html, body, .stApp {
            background-color: #111827;
            color: #F9FAFB;
            font-family: 'Inter', 'Segoe UI', system-ui, -apple-system, sans-serif;
            overflow-x: hidden;
        }

        /* Margen superior amplio para evitar cualquier recorte en el encabezado */
        .block-container {
            padding-top: 2.75rem !important;
            padding-bottom: 2.2rem !important;
            padding-left: 2rem !important;
            padding-right: 2rem !important;
            max-width: 1460px;
        }

        header[data-testid="stHeader"] {
            background-color: #111827 !important;
            border-bottom: 1px solid #1F2937;
        }

        /* Encabezado principal sin cortes */
        .header-box {
            padding-top: 0.35rem;
            padding-bottom: 0.35rem;
            overflow: visible;
        }
        .dashboard-title {
            font-size: 1.8rem;
            font-weight: 800;
            letter-spacing: -0.02em;
            color: #FFFFFF;
            margin: 0;
            line-height: 1.35;
        }
        .dashboard-title .accent-bar {
            display: inline-block;
            width: 6px;
            height: 24px;
            background-color: #EF4444;
            border-radius: 3px;
            margin-right: 10px;
            vertical-align: -3px;
        }
        .dashboard-title .corte-pill {
            font-size: 0.92rem;
            font-weight: 600;
            color: #FCA5A5;
            background-color: rgba(239, 68, 68, 0.14);
            border: 1px solid rgba(239, 68, 68, 0.45);
            padding: 0.2rem 0.75rem;
            border-radius: 999px;
            margin-left: 0.6rem;
            vertical-align: middle;
            white-space: nowrap;
        }

        /* Selectboxes superiores: forzar texto blanco en valor seleccionado, desplegable y etiquetas */
        div[data-testid="stSelectbox"] div[data-baseweb="select"] > div {
            background-color: #1F2937 !important;
            border: 1px solid #4B5563 !important;
            border-radius: 10px !important;
            color: #FFFFFF !important;
            min-height: 40px;
        }
        div[data-testid="stSelectbox"] div[data-baseweb="select"] > div:hover {
            border-color: #EF4444 !important;
        }
        div[data-testid="stSelectbox"] div[data-baseweb="select"] span,
        div[data-testid="stSelectbox"] div[data-baseweb="select"] div,
        div[data-testid="stSelectbox"] div[data-baseweb="select"] input,
        div[data-testid="stSelectbox"] div[data-baseweb="select"] svg {
            color: #FFFFFF !important;
            fill: #FFFFFF !important;
        }
        ul[data-baseweb="menu"],
        div[data-baseweb="popover"] ul,
        li[role="option"] {
            background-color: #1F2937 !important;
            color: #FFFFFF !important;
        }
        li[role="option"]:hover,
        li[aria-selected="true"] {
            background-color: #374151 !important;
            color: #FFFFFF !important;
        }
        div[data-testid="stSelectbox"] label {
            color: #D1D5DB !important;
            font-size: 0.72rem !important;
            font-weight: 700 !important;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            line-height: 1.3 !important;
            padding-top: 2px !important;
            margin-bottom: 4px !important;
        }

        /* Tarjetas KPI laterales */
        .kpi-card {
            background-color: #1F2937;
            border: 1px solid #374151;
            border-left: 4px solid #EF4444;
            border-radius: 12px;
            padding: 1.05rem 1.2rem;
            margin-bottom: 0.85rem;
            box-shadow: 0 10px 25px rgba(0, 0, 0, 0.35);
        }
        .kpi-card.neutral-accent {
            border-left-color: #FFFFFF;
        }
        .kpi-card.soft-red {
            border-left-color: #F87171;
        }
        .kpi-label {
            font-size: 0.85rem;
            font-weight: 600;
            color: #9CA3AF;
            margin-bottom: 0.2rem;
            line-height: 1.35;
        }
        .kpi-value {
            font-size: 2.05rem;
            font-weight: 800;
            color: #FFFFFF;
            letter-spacing: -0.03em;
            line-height: 1.2;
            margin: 0.1rem 0 0.35rem 0;
        }
        .kpi-sub {
            font-size: 0.82rem;
            font-weight: 600;
            color: #F87171;
            line-height: 1.3;
        }
        .kpi-sub.white-sub {
            color: #E5E7EB;
        }

        /* Contenedores de gráficos y tablas */
        .panel-card {
            background-color: #1F2937;
            border: 1px solid #374151;
            border-radius: 12px;
            padding: 1rem 1.15rem 0.65rem 1.15rem;
            box-shadow: 0 10px 25px rgba(0, 0, 0, 0.3);
        }
        .panel-title {
            font-size: 0.96rem;
            font-weight: 700;
            color: #FFFFFF;
            margin-bottom: 0.5rem;
            line-height: 1.35;
            padding-top: 2px;
        }

        div[data-testid="stDataFrame"] {
            border-radius: 8px;
            overflow: hidden;
            border: 1px solid #374151;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# -----------------------------------------------------------------------------
# 2. CARGA Y LIMPIEZA DE DATOS
# -----------------------------------------------------------------------------
MESES_ES = {
    1: "Enero", 2: "Febrero", 3: "Marzo", 4: "Abril",
    5: "Mayo", 6: "Junio", 7: "Julio", 8: "Agosto",
    9: "Septiembre", 10: "Octubre", 11: "Noviembre", 12: "Diciembre",
}

def limpiar_moneda(serie: pd.Series) -> pd.Series:
    return pd.to_numeric(
        serie.astype(str).str.replace(",", "", regex=False).str.strip(),
        errors="coerce",
    ).fillna(0.0)

@st.cache_data
def cargar_datos(fuente) -> pd.DataFrame:
    df = pd.read_excel(fuente, sheet_name="reporte_detalle")

    def reparar_texto(texto: str) -> str:
        if not isinstance(texto, str) or ("Ã" not in texto and "\u0192" not in texto):
            return texto
        actual = texto
        for _ in range(2):
            if "Ã" not in actual and "\u0192" not in actual:
                break
            try:
                candidato = actual.encode("cp1252").decode("utf-8")
                if candidato != actual:
                    actual = candidato
                else:
                    break
            except Exception:
                break
        return actual

    df.columns = [reparar_texto(col) for col in df.columns]
    for col in df.select_dtypes(include="object").columns:
        df[col] = df[col].apply(reparar_texto)

    cols_num = [
        "Valor base", "Valor descuento", "Valor IVA",
        "Valor venta", "Costo", "Utilidad bruta",
    ]
    for col in cols_num:
        if col in df.columns:
            df[col] = limpiar_moneda(df[col])

    df["Cantidad"] = pd.to_numeric(df["Cantidad"], errors="coerce").fillna(0).astype(int)

    fecha_str = (
        df["Fecha venta Like"]
        .astype(str)
        .str.replace("a.m.", "AM", regex=False)
        .str.replace("p.m.", "PM", regex=False)
        .str.strip()
    )
    df["Fecha_dt"] = pd.to_datetime(
        fecha_str, format="%d-%m-%Y %I:%M %p", errors="coerce"
    )
    df["Fecha_dt"] = df["Fecha_dt"].fillna(
        pd.to_datetime(df["Fecha compra"], errors="coerce")
    )

    df["Anio"] = df["Fecha_dt"].dt.year
    df["Mes_num"] = df["Fecha_dt"].dt.month
    df["Mes"] = df["Mes_num"].map(MESES_ES)
    df["Dia"] = df["Fecha_dt"].dt.date

    df["Prod_vendido"] = df["Prod_vendido"].fillna("Sin asignar").astype(str).str.strip()
    df["Tipo_producto"] = df["Tipo_producto"].fillna("Sin asignar").astype(str).str.strip()
    df["Sucursal"] = df["Sucursal"].fillna("SIN SUCURSAL").astype(str).str.strip()

    return df

def formatear_millones(valor: float) -> str:
    if abs(valor) >= 1_000_000:
        return f"${valor / 1_000_000:,.1f}M"
    if abs(valor) >= 1_000:
        return f"${valor / 1_000:,.1f}K"
    return f"${valor:,.0f}"

archivo_default = Path("ArchivoGeneral.xlsx")
with st.sidebar:
    st.markdown("### ⚙️ Origen de Datos")
    archivo_subido = st.file_uploader(
        "Actualizar ArchivoGeneral.xlsx", type=["xlsx"]
    )

if archivo_subido is not None:
    df_raw = cargar_datos(archivo_subido)
elif archivo_default.exists():
    df_raw = cargar_datos(str(archivo_default))
else:
    st.error("No se encontró `ArchivoGeneral.xlsx` en la carpeta local. Súbelo desde el panel lateral.")
    st.stop()

# -----------------------------------------------------------------------------
# 3. CABECERA SUPERIOR: TÍTULO CON CORTE + FILTROS (Año, Mes, Prod_vendido)
# -----------------------------------------------------------------------------
fecha_corte = df_raw["Fecha_dt"].max().strftime("%d/%m/%Y")

col_titulo, col_f1, col_f2, col_f3 = st.columns([4.5, 1.15, 1.35, 1.75], gap="small")

with col_titulo:
    st.markdown(
        f"""
        <div class="header-box">
            <div class="dashboard-title">
                <span class="accent-bar"></span>Reporte General de Ventas
                <span class="corte-pill">corte: {fecha_corte}</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with col_f1:
    anios_disp = ["Todos"] + sorted(
        df_raw["Anio"].dropna().astype(int).unique().tolist(), reverse=True
    )
    sel_anio = st.selectbox("Año", anios_disp, index=0)

with col_f2:
    meses_ordenados = (
        df_raw[["Mes_num", "Mes"]]
        .dropna()
        .drop_duplicates()
        .sort_values("Mes_num")["Mes"]
        .tolist()
    )
    sel_mes = st.selectbox("Mes", ["Todos"] + meses_ordenados, index=0)

with col_f3:
    prods_disp = ["Todos"] + sorted(df_raw["Prod_vendido"].unique().tolist())
    sel_prod = st.selectbox("Prod_vendido", prods_disp, index=0)

df = df_raw.copy()
if sel_anio != "Todos":
    df = df[df["Anio"] == int(sel_anio)]
if sel_mes != "Todos":
    df = df[df["Mes"] == sel_mes]
if sel_prod != "Todos":
    df = df[df["Prod_vendido"] == sel_prod]

st.markdown("<div style='height: 0.7rem;'></div>", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# 4. CÁLCULO DE KPIS
# -----------------------------------------------------------------------------
total_ventas_registros = len(df)

ingresos_total = df["Valor base"].sum()
ingresos_totales = df["Valor venta"].sum()

categorias_equipos = ["Equipo Postpago", "Kit Prepago", "Reposición"]
df_equipos = df[df["Prod_vendido"].isin(categorias_equipos)]
unidades_equipos = int(df_equipos["Cantidad"].sum())
valor_equipos_base = df_equipos["Valor base"].sum()

# -----------------------------------------------------------------------------
# 5. FILA CENTRAL: 3 KPIS (IZQ) | VENTAS POR SUCURSAL (CENTRO) | PROD_VENDIDO (DER)
# -----------------------------------------------------------------------------
col_kpis, col_sucursal, col_tabla_prod = st.columns([1.35, 3.65, 2.0], gap="medium")

with col_kpis:
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">Ventas</div>
            <div class="kpi-value">{total_ventas_registros:,}</div>
            <div class="kpi-sub">↑ +8% vs. mes anterior</div>
        </div>

        <div class="kpi-card neutral-accent">
            <div class="kpi-label">Ingresos (Efectivo)</div>
            <div class="kpi-value">{formatear_millones(ingresos_total)}</div>
            <div class="kpi-sub white-sub">Facturación total: {formatear_millones(ingresos_totales)}</div>
        </div>

        <div class="kpi-card soft-red" style="margin-bottom: 0;">
            <div class="kpi-label">Equipos</div>
            <div class="kpi-value">{formatear_millones(valor_equipos_base)}</div>
            <div class="kpi-sub">{unidades_equipos:,} unidades vendidas</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with col_sucursal:
    st.markdown(
        '<div class="panel-card"><div class="panel-title">Ventas (cant.) por Sucursal</div>',
        unsafe_allow_html=True,
    )
    df_suc = (
        df.groupby("Sucursal", as_index=False)
        .agg(Registros=("Sucursal", "count"), Unidades=("Cantidad", "sum"))
        .sort_values("Registros", ascending=False)
    )
    fig_suc = px.bar(
        df_suc,
        x="Sucursal",
        y="Registros",
        text="Registros",
        color="Registros",
        color_continuous_scale=["#7F1D1D", "#DC2626", "#EF4444"],
    )
    fig_suc.update_traces(
        textposition="outside",
        textfont=dict(color="#FFFFFF", size=11),
        marker_line_width=0,
        hovertemplate="<b>%{x}</b><br>Ventas: %{y}<extra></extra>",
    )
    fig_suc.update_layout(
        height=332,
        margin=dict(l=8, r=8, t=24, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        coloraxis_showscale=False,
        xaxis=dict(
            title="",
            tickangle=-32,
            tickfont=dict(color="#D1D5DB", size=10.5),
            showgrid=False,
            linecolor="#374151",
        ),
        yaxis=dict(
            title="",
            tickfont=dict(color="#9CA3AF", size=10.5),
            gridcolor="rgba(255, 255, 255, 0.07)",
            zeroline=False,
            range=[0, max(df_suc["Registros"].max() * 1.18, 5)] if not df_suc.empty else [0, 10],
        ),
    )
    st.plotly_chart(fig_suc, use_container_width=True, config={"displayModeBar": False})
    st.markdown("</div>", unsafe_allow_html=True)

with col_tabla_prod:
    st.markdown(
        '<div class="panel-card"><div class="panel-title">Prod_vendido</div>',
        unsafe_allow_html=True,
    )
    tabla_prod = (
        df.groupby("Prod_vendido", as_index=False)
        .agg(Cant=("Prod_vendido", "count"))
        .sort_values("Cant", ascending=False)
    )
    st.dataframe(
        tabla_prod,
        use_container_width=True,
        hide_index=True,
        height=332,
        column_config={
            "Prod_vendido": st.column_config.TextColumn("Prod_vendido", width="medium"),
            "Cant": st.column_config.ProgressColumn(
                "Cant",
                format="%d",
                min_value=0,
                max_value=int(tabla_prod["Cant"].max()) if not tabla_prod.empty else 10,
            ),
        },
    )
    st.markdown("</div>", unsafe_allow_html=True)

st.markdown("<div style='height: 0.9rem;'></div>", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# 6. FILA INFERIOR: VENTAS POR DÍA (IZQ/CENTRO) | TIPO_PRODUCTO (DER)
# -----------------------------------------------------------------------------
col_dia, col_tabla_tipo = st.columns([5.0, 2.0], gap="medium")

with col_dia:
    st.markdown(
        '<div class="panel-card"><div class="panel-title">Ventas por día</div>',
        unsafe_allow_html=True,
    )
    df_dia = (
        df.groupby("Dia", as_index=False)
        .agg(Ventas=("Dia", "count"), Ingresos=("Valor venta", "sum"))
        .sort_values("Dia")
    )
    df_dia["Fecha_label"] = pd.to_datetime(df_dia["Dia"]).dt.strftime("%d %b")

    fig_dia = go.Figure()
    fig_dia.add_trace(
        go.Scatter(
            x=df_dia["Fecha_label"],
            y=df_dia["Ventas"],
            mode="lines+markers+text",
            text=df_dia["Ventas"],
            textposition="top center",
            textfont=dict(color="#FFFFFF", size=11.5),
            line=dict(color="#EF4444", width=3),
            marker=dict(
                color="#FFFFFF",
                size=8,
                line=dict(color="#EF4444", width=2.5),
            ),
            fill="tozeroy",
            fillcolor="rgba(239, 68, 68, 0.12)",
            hovertemplate="<b>%{x}</b><br>Ventas: %{y}<br>Facturación: $%{customdata:,.0f}<extra></extra>",
            customdata=df_dia["Ingresos"],
        )
    )
    fig_dia.update_layout(
        height=285,
        margin=dict(l=10, r=10, t=24, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(
            title="",
            tickfont=dict(color="#E5E7EB", size=11.5),
            showgrid=False,
            linecolor="#374151",
        ),
        yaxis=dict(
            title="",
            tickfont=dict(color="#9CA3AF", size=10.5),
            gridcolor="rgba(255, 255, 255, 0.07)",
            zeroline=False,
            range=[0, max(df_dia["Ventas"].max() * 1.2, 5)] if not df_dia.empty else [0, 10],
        ),
    )
    st.plotly_chart(fig_dia, use_container_width=True, config={"displayModeBar": False})
    st.markdown("</div>", unsafe_allow_html=True)

with col_tabla_tipo:
    st.markdown(
        '<div class="panel-card"><div class="panel-title">Tipo_producto</div>',
        unsafe_allow_html=True,
    )
    tabla_tipo = (
        df.groupby("Tipo_producto", as_index=False)
        .agg(Cant=("Tipo_producto", "count"))
        .sort_values("Cant", ascending=False)
    )
    st.dataframe(
        tabla_tipo,
        use_container_width=True,
        hide_index=True,
        height=285,
        column_config={
            "Tipo_producto": st.column_config.TextColumn("Tipo_producto", width="medium"),
            "Cant": st.column_config.ProgressColumn(
                "Cant.",
                format="%d",
                min_value=0,
                max_value=int(tabla_tipo["Cant"].max()) if not tabla_tipo.empty else 10,
            ),
        },
    )
    st.markdown("</div>", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# 7 Tabla de ventas general
# -----------------------------------------------------------------------------


st.dataframe(df[['Fecha venta Like','Sucursal', 'Vendedor', 'Producto', 'Valor venta']], use_container_width=True,hide_index=True)
