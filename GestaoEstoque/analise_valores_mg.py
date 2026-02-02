
import pandas as pd
import os

FILE_PATH = r"c:\Users\lucas.ribeiro\OneDrive - IBRAC\Área de Trabalho\Python\Projetos Anty\GestaoEstoque\dados\Inventario_janeiro_2025.xlsx"

def analyze_values():
    print("--- Comparativo MG (Contábil) vs SP (Técnico) ---")
    
    # 1. Load PA MG
    # Note: Using 'PA_MG-' as identified earlier.
    df_mg = pd.read_excel(FILE_PATH, sheet_name='PA_MG-', header=0)
    col_cod = 'Codigo' if 'Codigo' in df_mg.columns else 'Código'
    df_mg['codigo_clean'] = df_mg[col_cod].astype(str).str.strip()
    
    # Clean values
    def clean_val(x):
        try:
             return float(str(x).replace('R$', '').replace('.', '').replace(',', '.').strip())
        except:
             return 0.0

    df_mg['preco_contabil'] = df_mg['Preço (Custo)'].apply(clean_val)
    df_mg['qtde'] = df_mg['QUANTIDADE'].apply(clean_val)
    
    print(f"MG Itens: {len(df_mg)}")
    print(f"Valuation Contábil Original MG: R$ {sum(df_mg['preco_contabil'] * df_mg['qtde']):,.2f}")

    # 2. Load CUSTO SP
    df_custo = pd.read_excel(FILE_PATH, sheet_name='CUSTO SP')
    # Locate code/cost cols
    col_cod_custo = 'Produto'
    col_val_custo = 'R$ Custo'
    
    df_custo['codigo_clean'] = df_custo[col_cod_custo].astype(str).str.strip()
    df_custo['preco_tecnico_sp'] = df_custo[col_val_custo].apply(clean_val)
    
    # Dict mapping
    custo_map = df_custo.set_index('codigo_clean')['preco_tecnico_sp'].to_dict()
    
    # 3. Compare
    df_mg['preco_tecnico'] = df_mg['codigo_clean'].map(custo_map)
    
    # Fill NA (fallback is accounting) - though we saw 100% match
    df_mg['preco_tecnico_final'] = df_mg['preco_tecnico'].fillna(df_mg['preco_contabil'])
    
    df_mg['valuation_tecnico'] = df_mg['preco_tecnico_final'] * df_mg['qtde']
    df_mg['diff_unit'] = df_mg['preco_tecnico_final'] - df_mg['preco_contabil']
    df_mg['diff_total'] = df_mg['diff_unit'] * df_mg['qtde']
    
    print(f"Valuation Técnico (Aplicando Tabela SP): R$ {sum(df_mg['valuation_tecnico']):,.2f}")
    
    diff_total = sum(df_mg['diff_total'])
    print(f"\nDivergência Total: R$ {diff_total:,.2f}")
    
    print("\n--- Top 10 Divergências (Positivas/Negativas) ---")
    df_mg_sorted = df_mg.sort_values(by='diff_total', key=abs, ascending=False).head(10)
    
    for _, row in df_mg_sorted.iterrows():
        print(f"Item {row['codigo_clean']}: Qtd {row['qtde']:.0f} | Unit Contábil R$ {row['preco_contabil']:.2f} vs SP R$ {row['preco_tecnico_final']:.2f} | Diff Total: R$ {row['diff_total']:.2f}")

if __name__ == "__main__":
    analyze_values()
