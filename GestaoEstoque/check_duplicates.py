import pandas as pd
import os

BASE_DIR = r"c:\Users\lucas.ribeiro\OneDrive - IBRAC\Área de Trabalho\Python\Projetos Anty\GestaoEstoque\dados"
f = "Inventario_janeiro_2025.xlsx"
path = os.path.join(BASE_DIR, f)

try:
    df = pd.read_excel(path, sheet_name="CUSTO SP")
    renomear = { 'Produto': 'codigo' }
    df = df.rename(columns=renomear)
    
    duplicados = df[df.duplicated('codigo', keep=False)]
    if not duplicados.empty:
        print(f"ENCONTRADOS {len(duplicados)} REGISTROS COM CODIGO DUPLICADO:")
        print(duplicados['codigo'].value_counts().head())
    else:
        print("Nenhum código duplicado encontrado.")
        
except Exception as e:
    print(f"Erro: {e}")
