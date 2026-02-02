import pandas as pd
import os

BASE_DIR = r"c:\Users\lucas.ribeiro\OneDrive - IBRAC\Área de Trabalho\Python\Projetos Anty\GestaoEstoque\dados"
inv = "Inventario_janeiro_2025.xlsx"
path = os.path.join(BASE_DIR, inv)

print(f"Lendo {inv}...")
try:
    xl = pd.ExcelFile(path)
    for sheet in ['MP_SP', 'MP_MG']:
        if sheet in xl.sheet_names:
            df = pd.read_excel(path, sheet_name=sheet, nrows=1)
            print(f"--- {sheet} ---")
            print(list(df.columns))
        else:
            print(f"Aba {sheet} não encontrada")
except Exception as e:
    print(e)
