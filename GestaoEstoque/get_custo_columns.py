import pandas as pd
import os

BASE_DIR = r"c:\Users\lucas.ribeiro\OneDrive - IBRAC\Área de Trabalho\Python\Projetos Anty\GestaoEstoque\dados"
f = "Inventario_janeiro_2025.xlsx"
path = os.path.join(BASE_DIR, f)

try:
    df = pd.read_excel(path, sheet_name="CUSTO SP", nrows=1)
    print("COLUNAS_POSSIVEIS:", list(df.columns))
except Exception as e:
    print(f"Erro: {e}")
