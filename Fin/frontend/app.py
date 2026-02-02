
import streamlit as st

st.set_page_config(
    page_title="Sistema Financeiro IBRAC",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.title("💰 Sistema de Gestão Financeira IBRAC")

st.markdown("""
Bem-vindo ao Sistema de Gestão Financeira da **Santos Soluções Digitais**.

### Visão Geral
Este sistema foi desenhado para oferecer controle executivo sobre operações financeiras, linhas de crédito e ferramentas de negociação para suprimentos.

### Módulos disponíveis na barra lateral:
- **📊 Dashboard**: Resumo executivo de KPIs (Dívida, Caixa, Alertas).
- **🏦 Instituições**: Gestão de Bancos e FIDCs.
- **💳 Linhas de Crédito**: Controle de contratos, taxas e upload de CCBs.
- **📄 Garantias**: Monitoramento de garantias e datas de revalidação.
- **🧮 Simulador**: Calculadora de Custo de Oportunidade para Suprimentos.
""")

st.info("Selecione um módulo na barra lateral para começar.")
