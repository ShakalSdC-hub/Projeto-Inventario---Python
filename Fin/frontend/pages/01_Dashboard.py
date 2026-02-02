import streamlit as st
import pandas as pd
import plotly.express as px
from api_client import get_institutions, get_credit_lines

st.set_page_config(page_title="Dashboard - IBRAC", page_icon="📊", layout="wide")

st.title("📊 Dashboard Executivo")

# Metric placeholders
col1, col2, col3, col4 = st.columns(4)

# Load Data
institutions = get_institutions()
credit_lines = get_credit_lines()

# Calculations
total_debt = sum([c['current_balance'] for c in credit_lines])
total_contracts = len(credit_lines)
active_banks = len(set([c['institution_id'] for c in credit_lines]))
avg_rate = 1.2 # Mock avg

with col1:
    st.metric("Exposição Total (Dívida)", f"R$ {total_debt:,.2f}", "2.5%")
with col2:
    st.metric("Contratos Ativos", f"{total_contracts}")
with col3:
    st.metric("Bancos Parceiros", f"{active_banks}")
with col4:
    st.metric("Taxa Média Mensal", f"{avg_rate}%", "-0.1%")

st.markdown("---")

# Charts
c1, c2 = st.columns(2)

with c1:
    st.subheader("Dívida por Instituição (Share of Wallet)")
    if credit_lines:
        df_credit = pd.DataFrame(credit_lines)
        fig = px.pie(df_credit, values='current_balance', names='institution_id', title='Distribuição da Dívida')
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Nenhuma linha de crédito encontrada para exibir o gráfico.")

with c2:
    st.subheader("Vencimentos Próximos")
    st.info("Este gráfico mostrará o fluxo de caixa para os próximos 6 meses.")
