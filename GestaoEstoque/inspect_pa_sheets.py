import pandas as pd
import os

BASE_DIR = r"c:\Users\lucas.ribeiro\OneDrive - IBRAC\Área de Trabalho\Python\Projetos Anty\GestaoEstoque\dados"
f = "Inventario_janeiro_2025.xlsx"
path = os.path.join(BASE_DIR, f)

print(f"Lendo {f}...")
try:
    xl = pd.ExcelFile(path)
    for sheet in ['PA_SP', 'PA_MG', 'PA_MG-']:
        if sheet in xl.sheet_names:
            df = pd.read_excel(path, sheet_name=sheet, nrows=2)
            print(f"\n--- {sheet} ---")
            print(list(df.columns))
            print(df.head().to_string())
        else:
            print(f"Aba {sheet} não encontrada")
except Exception as e:
    print(e)
