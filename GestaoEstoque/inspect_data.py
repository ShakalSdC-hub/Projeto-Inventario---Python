import pandas as pd
import os

BASE_DIR = r"c:\Users\lucas.ribeiro\OneDrive - IBRAC\Área de Trabalho\Python\Projetos Anty\GestaoEstoque\dados"
files = ["Inventario_janeiro_2025.xlsx", "PA_Inventario_2026.xlsx"]

for f in files:
    path = os.path.join(BASE_DIR, f)
    print(f"\n{'='*20}\nANALISANDO: {f}\n{'='*20}")
    try:
        # Ler apenas o cabeçalho
        df = pd.read_excel(path, nrows=3)
        print("COLUNAS:", list(df.columns))
        print("\nAMOSTRA DE DADOS:")
        print(df.head(3).to_string())
        print("\nTIPOS:")
        print(df.dtypes)
    except Exception as e:
        print(f"Erro ao ler {f}: {e}")
