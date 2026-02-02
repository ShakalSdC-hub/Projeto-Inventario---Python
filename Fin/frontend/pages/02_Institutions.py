import streamlit as st
import pandas as pd
from api_client import get_institutions, create_institution

st.set_page_config(page_title="Instituições - IBRAC", page_icon="🏦", layout="wide")

st.title("🏦 Gestão de Instituições Financeiras")

tab1, tab2 = st.tabs(["📋 Lista de Parceiros", "➕ Cadastrar Novo"])

with tab1:
    institutions = get_institutions()
    if institutions:
        df = pd.DataFrame(institutions)
        # Rename columns for display
        df = df.rename(columns={
            "name": "Nome", "ispb_code": "ISPB", "internal_rating": "Rating",
            "specialty": "Especialidade", "is_fidc": "É FIDC?",
            "fidc_reserve_fund_percent": "Fundo Reserva (%)"
        })
        st.dataframe(df, use_container_width=True)
    else:
        st.warning("Nenhuma instituição cadastrada ainda.")

with tab2:
    st.subheader("Cadastrar Novo Parceiro Financeiro")
    
    with st.form("new_inst_form"):
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("Nome da Instituição")
            ispb = st.text_input("Código ISPB")
            rating = st.selectbox("Rating Interno", ["AAA", "AA", "A", "B", "C"])
        
        with col2:
            specialty = st.selectbox("Especialidade", ["geral", "cambio", "capital_giro", "antecipacao"])
            is_fidc = st.checkbox("É um FIDC?", help="Marque se esta instituição for um Fundo de Investimento em Direitos Creditórios")
            
            fidc_reserve = 0.0
            fidc_discount = 0.0
            if is_fidc:
                fidc_reserve = st.number_input("Fundo de Reserva (%)", 0.0, 100.0, 5.0)
                fidc_discount = st.number_input("Taxa de Deságio (%)", 0.0, 100.0, 1.5)
        
        submitted = st.form_submit_button("Cadastrar Instituição")
        
        if submitted:
            payload = {
                "name": name,
                "ispb_code": ispb,
                "internal_rating": rating,
                "specialty": specialty,
                "is_fidc": is_fidc,
                "fidc_reserve_fund_percent": fidc_reserve if is_fidc else None,
                "fidc_discount_rate": fidc_discount if is_fidc else None
            }
            res = create_institution(payload)
            if res and res.status_code == 200:
                st.success(f"Instituição '{name}' cadastrada com sucesso!")
                st.balloons()
            else:
                st.error("Falha ao cadastrar. Verifique os dados.")
