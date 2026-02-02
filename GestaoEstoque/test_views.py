import pandas as pd
from src.views import get_estoque_consolidado

print("Gerando estoque consolidado...")
try:
    df = get_estoque_consolidado()
    print("Shape:", df.shape)
    print("Colunas:", list(df.columns))
    print("\nExemplo de Valuation (Top 5):")
    print(df[['codigo', 'quantidade', 'custo_total', 'custo_unitario_final', 'valuation_total', 'classe_abc_fmr']].head().to_string())
    
    # Verifica se custos foram mesclados
    with_custo = df[df['custo_total'].notna()]
    print(f"\nRegistros com Custo de Formação encontrado: {len(with_custo)}")
    
except Exception as e:
    print(f"Erro: {e}")
