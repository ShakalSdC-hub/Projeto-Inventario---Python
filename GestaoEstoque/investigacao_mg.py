
import pandas as pd
import os
from sqlalchemy import create_engine
from sqlmodel import Session, select
from src.banco_dados import engine, ProdutoAcabado, CustosFormacao

# Caminho do Arquivo
FILE_PATH = r"c:\Users\lucas.ribeiro\OneDrive - IBRAC\Área de Trabalho\Python\Projetos Anty\GestaoEstoque\dados\Inventario_janeiro_2025.xlsx"

def analisar_mg():
    print(f"--- Investigação MG ---")
    print(f"Arquivo: {FILE_PATH}")
    
    # 1. Verificar Abas Existentes
    xl = pd.ExcelFile(FILE_PATH)
    print(f"Abas encontradas: {xl.sheet_names}")
    
    # 2. Carregar PA MG
    if 'PA_MG-' in xl.sheet_names:
        df_mg = pd.read_excel(FILE_PATH, sheet_name='PA_MG-', header=0)
        print(f"\nCarregado PA_MG-: {len(df_mg)} linhas")
        print(f"Colunas MG: {df_mg.columns.tolist()}")
        
        # Padronizar Codigo
        # Verifica qual coluna é codigo
        col_cod = 'Codigo' if 'Codigo' in df_mg.columns else 'Código'
        if col_cod not in df_mg.columns:
            print("ERRO: Coluna de código não encontrada em MG")
            return
            
        df_mg['codigo_clean'] = df_mg[col_cod].astype(str).str.strip()
        codigos_mg = set(df_mg['codigo_clean'])
        print(f"Códigos únicos em MG: {len(codigos_mg)}")
    else:
        print("Aba PA_MG- não encontrada.")
        return

    # 3. Carregar CUSTO SP (Que é a fonte de custos)
    if 'CUSTO SP' in xl.sheet_names:
        df_custo = pd.read_excel(FILE_PATH, sheet_name='CUSTO SP')
        # Tenta achar codigo
        col_cod_custo = 'Produto' # Padrão observado
        if col_cod_custo not in df_custo.columns:
             # Tente procurar
             for c in df_custo.columns:
                 if 'Prod' in c or 'Cod' in c:
                     col_cod_custo = c
                     break
        
        print(f"\nCarregado CUSTO SP, usando coluna '{col_cod_custo}' como chave.")
        df_custo['codigo_clean'] = df_custo[col_cod_custo].astype(str).str.strip()
        codigos_custo = set(df_custo['codigo_clean'])
        print(f"Códigos únicos em Custos SP: {len(codigos_custo)}")
        
        # 4. Verificar Interseção
        em_comum = codigos_mg.intersection(codigos_custo)
        faltantes = codigos_mg - codigos_custo
        
        print(f"\n--- Resultado Interseção ---")
        print(f"Itens MG com Custo Formado (Match SP): {len(em_comum)} ({len(em_comum)/len(codigos_mg):.1%})")
        print(f"Itens MG SEM Custo Formado (Fallback Contábil): {len(faltantes)} ({len(faltantes)/len(codigos_mg):.1%})")
        
        print(f"\nExemplo de itens MG sem custo formado (Top 10):")
        ex_faltantes = df_mg[df_mg['codigo_clean'].isin(list(faltantes)[:10])]
        for _, row in ex_faltantes.iterrows():
            print(f" - Cod: {row[col_cod]} | Desc: {row.get('Descrição', row.get('Descrição do Produto (automático)', ''))}")

    else:
        print("Aba CUSTO SP não encontrada.")

    # 5. checar banco
    print("\n--- Checando Banco de Dados (Final) ---")
    with Session(engine) as session:
        # Contar total MG
        itens_mg_db = session.exec(select(ProdutoAcabado).where(ProdutoAcabado.filial == 'MG')).all()
        print(f"Itens MG no Banco: {len(itens_mg_db)}")
        
        # Verificar quantos tem Custo Formado associado via View (Logica)
        # Como custo nao esta no modelo ProdutoAcabado direto (é join), simulamos aqui
        custos_db = session.exec(select(CustosFormacao).where(CustosFormacao.data_referencia == "2025_01")).all()
        codigos_custo_db = {c.codigo for c in custos_db}
        
        match_db = 0
        for item in itens_mg_db:
            if item.codigo in codigos_custo_db:
                match_db += 1
        
        print(f"Match no Banco (Simulado Python): {match_db} de {len(itens_mg_db)}")

if __name__ == "__main__":
    analisar_mg()
