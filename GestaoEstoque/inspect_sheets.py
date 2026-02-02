import pandas as pd
import os

BASE_DIR = r"c:\Users\lucas.ribeiro\OneDrive - IBRAC\Área de Trabalho\Python\Projetos Anty\GestaoEstoque\dados"
f = "PA_Inventario_2026.xlsx"
path = os.path.join(BASE_DIR, f)

print(f"\n{'='*20}\nANALISANDO ABAS: {f}\n{'='*20}")
try:
    xl = pd.ExcelFile(path)
    print("ABAS ENCONTRADAS:", xl.sheet_names)
    
    for sheet in xl.sheet_names:
        print(f"\n--- ABA: {sheet} ---")
        df = pd.read_excel(path, sheet_name=sheet, nrows=5)
        if not df.empty:
            print("COLUNAS:", list(df.columns))
            print(df.head(3).to_string())
        else:
            print("(Aba vazia)")
except Exception as e:
    print(f"Erro ao ler {f}: {e}")
