import pandas as pd
from sqlmodel import Session, select
from src.banco_dados import engine, ProdutoAcabado, Classificacao, CustosFormacao

def get_estoque_consolidado():
    """
    Retorna um DataFrame consolidado com:
    - Dados de Produto Acabado (Quantidade, Local)
    - Classificação ABC/FMR
    - Custos de Formação (Custo unitário e composição)
    - Valuation calculado (Qtde * Custo)
    """
    with Session(engine) as session:
        # Carregar tabelas para DataFrames
        df_pa = pd.read_sql(select(ProdutoAcabado), engine)
        df_class = pd.read_sql(select(Classificacao), engine)
        df_custo = pd.read_sql(select(CustosFormacao), engine)

    # 1. Join PA + Classificação
    # Left join para manter PAs mesmo sem classificação
    df_merged = pd.merge(df_pa, df_class, on='codigo', how='left')
    
    # 2. Join + Custos (Agora considerando a data para reprecificação histórica)
    # PA tem 'data_arquivo', Custos tem 'data_referencia'
    df_merged = pd.merge(
        df_merged, 
        df_custo, 
        left_on=['codigo', 'data_arquivo'], 
        right_on=['codigo', 'data_referencia'], 
        how='left', 
        suffixes=('', '_custo')
    )
    
    # Se houver colunas duplicadas de descrição, resolvemos:
    if 'descricao_custo' in df_merged.columns:
        # Priorizar descrição do PA, se vazia usar do Custo? 
        # Por enquanto mantemos a do PA e removemos a auxiliar
        df_merged = df_merged.drop(columns=['descricao_custo'])

    # 3. Regra de Negócio: Custo Unitário (Reprecificação)
    # Correção (Step 996): MG deve usar SEMPRE o custo contábil (Original), pois a tabela de custos é só SP.
    # SP usa Custo Formado (se existir) ou fallback para Contábil.
    
    # Inicializa com o Contábil (Default)
    df_merged['custo_unitario_final'] = df_merged['preco_custo']
    
    # Aplica Custo Formado apenas para NÃO-MG (ou seja, SP) e onde existe custo formado
    # Assumindo que filial vem como 'MG' ou 'SP' do banco
    mask_reprecificar = (df_merged['filial'] != 'MG') & (df_merged['custo_total'].notna())
    df_merged.loc[mask_reprecificar, 'custo_unitario_final'] = df_merged.loc[mask_reprecificar, 'custo_total']
    
    # 4. Cálculo de Valuation Reprecificado
    # Valuation = Quantidade * Custo (Tabela de Custos ou Original)
    df_merged['valuation_total'] = df_merged['quantidade'] * df_merged['custo_unitario_final']

    # (Opcional) Guardar o Valuation Contábil original para comparação
    df_merged['valuation_contabil'] = df_merged['valor_total']
    
    # Preencher NaN de composição com 0
    cols_composicao = ['cobre', 'pvc', 'aluminio', 'xlpe', 'hepr', 'pp', 'pe', 'tpv', 'pu', 'nylon']
    for col in cols_composicao:
        if col in df_merged.columns:
            df_merged[col] = df_merged[col].fillna(0.0)
            
    return df_merged
