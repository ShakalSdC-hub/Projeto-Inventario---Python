import streamlit as st
import pandas as pd
from api_client import get_institutions, get_credit_lines, create_credit_line

st.set_page_config(page_title="Linhas de Crédito - IBRAC", page_icon="💳", layout="wide")

st.title("💳 Gestão de Linhas de Crédito")

tab1, tab2 = st.tabs(["📋 Contratos Ativos", "➕ Novo Contrato"])

with tab1:
    lines = get_credit_lines()
    if lines:
        df = pd.DataFrame(lines)
        df = df.rename(columns={
            "contract_amount": "Valor Contrato", "current_balance": "Saldo Devedor",
            "line_type": "Tipo", "indexer": "Indexador", "spread": "Spread (%)"
        })
        st.dataframe(df, use_container_width=True)
    else:
        st.info("Nenhuma linha de crédito ativa.")

with tab2:
    st.subheader("Registrar Nova Linha de Crédito")
    
    # Needs institutions to link
    insts = get_institutions()
    inst_options = {i['name']: i['id'] for i in insts} if insts else {}
    
    with st.form("new_credit_form"):
        selected_inst = st.selectbox("Instituição", list(inst_options.keys()) if inst_options else ["Nenhuma instituição cadastrada"])
        
        c1, c2 = st.columns(2)
        with c1:
            line_type = st.selectbox("Tipo", ["directed", "private"])
            amount = st.number_input("Valor do Contrato (R$)", min_value=0.0)
            balance = st.number_input("Saldo Devedor Atual (R$)", min_value=0.0)
            
        with c2:
            sig_date = st.date_input("Data de Assinatura")
            due_date = st.date_input("Data de Vencimento")
            indexer = st.selectbox("Indexador", ["cdi", "selic", "prefixed"])
            spread = st.number_input("Spread / Taxa (%)", 0.0, 100.0, 2.0)
        
        uploaded_ccb = st.file_uploader("Upload da CCB (PDF/Imagem)", type=["pdf", "png", "jpg"])
        
        submitted = st.form_submit_button("Registrar Contrato")
        
        if submitted and inst_options:
            payload = {
                "institution_id": inst_options[selected_inst],
                "line_type": line_type,
                "contract_amount": amount,
                "current_balance": balance,
                "signature_date": str(sig_date),
                "due_date": str(due_date),
                "indexer": indexer,
                "spread": spread,
                "ccb_document_path": uploaded_ccb.name if uploaded_ccb else None
            }
            res = create_credit_line(payload)
            if res and res.status_code == 200:
                st.success("Linha de Crédito registrada com sucesso!")
            else:
                st.error("Falha ao registrar. Verifique a conexão com o backend.")
