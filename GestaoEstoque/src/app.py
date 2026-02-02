import streamlit as st
import pandas as pd
import plotly.express as px
from src.views import get_estoque_consolidado

# Configuração da Página (Modo Wide + Título)
st.set_page_config(
    page_title="IBRAC | Gestão de Estoque",
    page_icon="🏭",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Estilo CSS Personalizado (Opcional, para dar um toque mais 'clean')
st.markdown("""
<style>
    .block-container {padding-top: 1rem; padding-bottom: 2rem;}
    h1 {color: #0f52ba;} 
    h3 {color: #444;}
    [data-testid="stMetricValue"] {font-size: 1.8rem; color: #0f52ba;}
</style>
""", unsafe_allow_html=True)

# Título Principal
st.title("🏭 IBRAC - Dashboard Executivo de Estoque")
st.markdown("---")

# Carregar Dados (com cache)
@st.cache_data
def load_data():
    return get_estoque_consolidado()

try:
    df = load_data()
except Exception as e:
    st.error(f"Erro de conexão com dados: {e}")
    st.stop()

# --- SIDEBAR: Filtros Globais ---
with st.sidebar:
    st.header("🔍 Filtros Globais")
    
    if st.button("🔄 Atualizar Base de Dados", use_container_width=True):
        st.cache_data.clear()
        st.rerun()
        
    st.divider()
    
    # Filtro: Filial
    if 'filial' in df.columns:
        filiais = sorted(df['filial'].dropna().unique())
        sel_filial = st.multiselect("Filial", options=filiais, default=filiais)
        if sel_filial:
            df = df[df['filial'].isin(sel_filial)]
            
    # Filtro: Classificação
    if 'classe_abc_fmr' in df.columns:
        classes = sorted(df['classe_abc_fmr'].dropna().unique())
        sel_classe = st.multiselect("Classificação ABC/FMR", options=classes, default=classes)
        if sel_classe:
            df = df[df['classe_abc_fmr'].isin(sel_classe)]

# --- PREPARAÇÃO DE DADOS ---
# KPIs Gerais
total_val = df['valuation_total'].sum()
total_qtd = len(df)
custo_med = df['custo_unitario_final'].mean()

# KPIs Commodities
peso_cobre = (df['quantidade'] * df.get('cobre', 0)).sum() / 1000 if 'cobre' in df.columns else 0
peso_aluminio = (df['quantidade'] * df.get('aluminio', 0)).sum() / 1000 if 'aluminio' in df.columns else 0
peso_pvc = (df['quantidade'] * df.get('pvc', 0)).sum() / 1000 if 'pvc' in df.columns else 0

# --- LAYOUT EM ABAS ---
tab1, tab2, tab3 = st.tabs(["📊 Visão Executiva", "🧱 Metais & Commodities", "📋 Base Analítica"])

# === ABA 1: VISÃO EXECUTIVA ===
with tab1:
    st.subheader("Indicadores Financeiros e de Estoque")
    
    # Linha de KPIs
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Valuation Total", f"R$ {total_val:,.2f}")
    c2.metric("Itens (SKUs)", f"{total_qtd}")
    c3.metric("Ticket Médio (Custo)", f"R$ {custo_med:,.2f}")
    c4.metric("Cobre Disponível", f"{peso_cobre:,.2f} t", delta_color="off")
    
    st.divider()

    g1, g2 = st.columns([1.5, 1])
    
    with g1:
        st.markdown("**Valuation por Classificação ABC/FMR**")
        if 'classe_abc_fmr' in df.columns:
            df_g1 = df.groupby('classe_abc_fmr')['valuation_total'].sum().reset_index()
            fig1 = px.bar(
                df_g1, x='classe_abc_fmr', y='valuation_total',
                text_auto='.2s',
                color_discrete_sequence=['#0f52ba'],
                labels={'valuation_total': 'Valor (R$)', 'classe_abc_fmr': 'Classe'}
            )
            fig1.update_layout(xaxis_title=None, yaxis_title=None, template="plotly_white")
            st.plotly_chart(fig1, use_container_width=True)
            
    with g2:
        st.markdown("**Comparativo SP vs MG (Financeiro)**")
        if 'filial' in df.columns:
            df_g2 = df.groupby('filial')['valuation_total'].sum().reset_index()
            fig2 = px.pie(
                df_g2, names='filial', values='valuation_total',
                hole=0.5,
                color_discrete_sequence=px.colors.sequential.RdBu
            )
            fig2.update_layout(template="plotly_white")
            st.plotly_chart(fig2, use_container_width=True)

# === ABA 2: METAIS & COMMODITIES ===
with tab2:
    st.subheader("Análise de Matéria-Prima (Composição)")
    
    k1, k2, k3 = st.columns(3)
    k1.metric("⚖️ Cobre Total", f"{peso_cobre:,.2f} t", help="Peso total calculado com base na composição técnica.")
    k2.metric("⚖️ Alumínio Total", f"{peso_aluminio:,.2f} t")
    k3.metric("⚖️ PVC Total", f"{peso_pvc:,.2f} t")
    
    st.info("Obs: Os valores acima são estimativas baseadas na ficha técnica (composição) de cada produto multiplicado pelo estoque atual.")
    
    # Gráfico de Distribuição
    st.markdown("### Top 15 Itens com Maior Volume de Cobre")
    if 'cobre' in df.columns:
        df['peso_cobre_total'] = df['quantidade'] * df['cobre']
        top_cobre = df.nlargest(15, 'peso_cobre_total')
        
        fig3 = px.bar(
            top_cobre, y='codigo', x='peso_cobre_total', 
            orientation='h',
            text_auto='.2s',
            title="Peso de Cobre (kg) por Produto",
            labels={'peso_cobre_total': 'Peso Cobre (kg)', 'codigo': 'Produto'},
            color='peso_cobre_total',
            color_continuous_scale='Oranges'
        )
        fig3.update_layout(template="plotly_white", yaxis={'categoryorder':'total ascending'})
        st.plotly_chart(fig3, use_container_width=True)

# === ABA 3: ANALÍTICO ===
with tab3:
    st.subheader("Detalhamento de Itens")
    
    # Seleção de Colunas
    cols_padrao = ['codigo', 'descricao', 'filial', 'quantidade', 'custo_unitario_final', 'valuation_total', 'classe_abc_fmr', 'local']
    cols_existentes = [c for c in cols_padrao if c in df.columns]
    
    st.dataframe(
        df[cols_existentes].sort_values(by='valuation_total', ascending=False),
        use_container_width=True,
        column_config={
            "valuation_total": st.column_config.NumberColumn("Valuation (R$)", format="R$ %.2f"),
            "custo_unitario_final": st.column_config.NumberColumn("Custo Unit. (R$)", format="R$ %.2f"),
        }
    )
    
    with st.expander("📥 Exportar Dados"):
        csv = df.to_csv(index=False).encode('utf-8')
        st.download_button("Baixar CSV Completo", data=csv, file_name="estoque_ibrac.csv", mime="text/csv")
