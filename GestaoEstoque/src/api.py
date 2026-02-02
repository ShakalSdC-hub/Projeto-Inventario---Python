from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from src.views import get_estoque_consolidado
import pandas as pd
import math

app = FastAPI()

# Configuração CORS (caso precise)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Servir arquivos estáticos (HTML, CSS, JS)
app.mount("/static", StaticFiles(directory="src/static"), name="static")

import numpy as np

import json

@app.get("/dados")
def listar_estoque():
    """Retorna o dataset completo em JSON"""
    try:
        df = get_estoque_consolidado()
        
        # Pandas to_json lida automaticamente com NaN -> null e Inf -> null
        result = df.to_json(orient="records")
        return json.loads(result)
    except Exception as e:
        print(f"Erro na API /dados: {e}") 
        return {"error": str(e)}

@app.get("/kpis")
def obter_kpis():
    """Retorna KPIs calculados para o Dashboard"""
    df = get_estoque_consolidado()
    
    # KPIs Gerais
    total_val = df['valuation_total'].sum()
    total_qtd = len(df)
    custo_med = df['custo_unitario_final'].mean()
    
    # KPIs de Commodities
    def calc_commodity(col):
        if col in df.columns:
            return (df['quantidade'] * df[col]).sum() / 1000
        return 0.0

    kpis = {
        "financeiro": {
            "valuation_total": total_val,
            "itens_total": total_qtd,
            "custo_medio": custo_med
        },
        "commodities": {
            "cobre": calc_commodity('cobre'),
            "aluminio": calc_commodity('aluminio'),
            "pvc": calc_commodity('pvc')
        },
        "filiais": df.groupby('filial')['valuation_total'].sum().to_dict() if 'filial' in df.columns else {},
        "classificacao": df.groupby('classe_abc_fmr')['valuation_total'].sum().to_dict() if 'classe_abc_fmr' in df.columns else {}
    }
    
    # Tratar valores float para evitar NaN no JSON
    return kpis

@app.get("/historico")
def obter_historico():
    """Retorna a evolução do Valuation por mês"""
    df = get_estoque_consolidado()
    
    if df.empty:
        return []
        
    # Agrupar por data_arquivo
    hist = df.groupby('data_arquivo')['valuation_total'].sum().reset_index()
    hist = hist.sort_values('data_arquivo')
    
    return hist.to_dict(orient='records')

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
