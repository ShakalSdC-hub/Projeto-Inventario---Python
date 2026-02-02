import streamlit as st
from api_client import calculate_opportunity_cost

st.set_page_config(page_title="Simulador - IBRAC", page_icon="🧮", layout="wide")

st.title("🧮 Simulador de Custo de Oportunidade")
st.markdown("### Apoio à Decisão: Tomar Crédito vs Pagar à Vista com Desconto")

col1, col2 = st.columns([1, 2])

with col1:
    st.subheader("Parâmetros")
    with st.form("sim_form"):
        inv_amount = st.number_input("Valor do Pagamento (R$)", value=100000.0)
        days = st.number_input("Período (Dias)", value=30, step=1)
        bank_rate = st.number_input("Taxa de Juros do Banco (% a.m.)", value=1.0, step=0.1)
        supplier_disc = st.number_input("Desconto do Fornecedor à vista (%)", value=2.0, step=0.1)
        
        calc_btn = st.form_submit_button("Calcular Melhor Opção")

with col2:
    st.subheader("Resultado da Análise")
    if calc_btn:
        payload = {
            "investment_amount": inv_amount,
            "days": days,
            "bank_rate_monthly": bank_rate,
            "supplier_discount_percent": supplier_disc
        }
        result = calculate_opportunity_cost(payload)
        
        if result:
            rec = result.get("recommendation")
            
            # Translate recommendation
            if rec == "TAKE_LOAN_AND_PAY_CASH":
                rec_pt = "TOMAR CRÉDITO E PAGAR À VISTA"
                color = "green"
            else:
                rec_pt = "PAGAR PARCELADO / NÃO TOMAR CRÉDITO"
                color = "red"
            
            st.markdown(f"### Recomendação: :{color}[{rec_pt}]")
            st.metric("Economia Financeira Líquida", f"R$ {result['net_saving']:,.2f}")
            
            st.markdown("#### Detalhes do Cálculo:")
            st.write(f"- Custo do Crédito: R$ {result['cost_of_credit']:,.2f}")
            st.write(f"- Ganho com Desconto: R$ {result['discount_gained']:,.2f}")
            
        else:
            st.error("Serviço de cálculo indisponível.")
    else:
        st.info("Insira os parâmetros e clique em Calcular para ver a análise.")
