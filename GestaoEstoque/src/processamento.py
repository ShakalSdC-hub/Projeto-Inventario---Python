import pandas as pd
import os
from datetime import datetime
from sqlmodel import Session, select, delete
from src.banco_dados import engine, create_db_and_tables, ProdutoAcabado, MateriaPrima, Classificacao, CustosFormacao

def limpar_valor(val):
    """Auxiliar para converter valores monetários/numéricos"""
    if pd.isna(val):
        return 0.0
    if isinstance(val, (int, float)):
        return float(val)
    try:
        # Tenta converter string removendo simbolos
        return float(str(val).replace('R$', '').replace('.', '').replace(',', '.').strip())
    except:
        return 0.0

def processar_pa(caminho_arquivo, data_ref="2025_01"):
    """Processa o arquivo de Produto Acabado (PA_SP e PA_MG-)"""
    print(f"Processando PA: {caminho_arquivo}")
    
    abas_filiais = {
        'PA_SP': {'nome': 'SP', 'header': 4},
        'PA_MG-': {'nome': 'MG', 'header': 0}
    }
    
    try:
        xl = pd.ExcelFile(caminho_arquivo)
        registros = []
        
        with Session(engine) as session:
            # Limpa dados anteriores
            session.exec(delete(ProdutoAcabado).where(ProdutoAcabado.data_arquivo == data_ref))
            
            for aba, config in abas_filiais.items():
                if aba not in xl.sheet_names:
                    print(f"Aba {aba} não encontrada.")
                    continue
                    
                print(f"  Lendo aba {aba} (header={config['header']})...")
                df = pd.read_excel(caminho_arquivo, sheet_name=aba, header=config['header'])
                
                # Normalizar nomes de colunas
                df.columns = [str(c).strip() for c in df.columns]
                print(f"  Colunas em {aba}: {list(df.columns)}")
                
                for _, row in df.iterrows():
                    # Busca coluna de código (pode variar o nome)
                    # PA_SP usa 'Código', PA_MG usa 'Codigo'
                    codigo = str(row.get('Codigo', row.get('Código', ''))).strip()
                    if not codigo or codigo == 'nan': continue
                    
                    desc = str(row.get('Descrição do Produto (automático)', row.get('Descrição', '')))
                    
                    item = ProdutoAcabado(
                        codigo=codigo,
                        descricao=desc,
                        local=str(row.get('Local', '')),
                        filial=config['nome'],
                        quantidade=limpar_valor(row.get('QUANTIDADE', 0)),
                        preco_custo=limpar_valor(row.get('Preço (Custo)', 0)),
                        valor_total=limpar_valor(row.get('Total (R$', 0)),
                        data_arquivo=data_ref
                    )
                    registros.append(item)
            
            session.add_all(registros)
            session.commit()
        print(f"PA: {len(registros)} itens importados.")
        
    except Exception as e:
        print(f"Erro ao processar PA: {e}")

def processar_mp(caminho_arquivo, data_ref="2025_01"):
    """Processa o arquivo de Matéria Prima (abas MP_SP e MP_MG)"""
    print(f"Processando MP: {caminho_arquivo}")
    
    abas_filiais = {
        'MP_SP': 'SP',
        'MP_MG': 'MG'
        # Adicionar outras se houver
    }
    
    with Session(engine) as session:
        # Limpa dados anteriores
        session.exec(delete(MateriaPrima).where(MateriaPrima.data_arquivo == data_ref))
        
        xl = pd.ExcelFile(caminho_arquivo)
        for aba, filial in abas_filiais.items():
            if aba not in xl.sheet_names:
                print(f"Aba {aba} não encontrada.")
                continue
                
            print(f"  Lendo aba {aba}...")
            df = pd.read_excel(caminho_arquivo, sheet_name=aba)
            
            registros = []
            for _, row in df.iterrows():
                # Mapeamento MP: 'Fornecedor', 'Nota Fiscal', 'Código', 'Descrição...', 'QUANTIDADE', 'Totais'
                codigo = str(row.get('Código', '')).strip()
                if not codigo or codigo == 'nan': continue
                
                # Às vezes o total vem na coluna 'Totais', às vezes em outra.
                # No MP_SP e MP_MG vimos 'Totais'.
                
                item = MateriaPrima(
                    codigo=codigo,
                    descricao=str(row.get('Descrição do Produto (automático)', '')),
                    fornecedor=str(row.get('Fornecedor', '')),
                    nota_fiscal=str(row.get('Nota Fiscal', '')),
                    quantidade=limpar_valor(row.get('QUANTIDADE', 0)),
                    valor_total=limpar_valor(row.get('Totais', 0)),
                    filial=filial,
                    data_arquivo=data_ref
                )
                registros.append(item)
            
            session.add_all(registros)
            print(f"  {aba}: {len(registros)} itens.")
        
        session.commit()

def processar_classificacao(caminho_arquivo):
    """Importa a classificação ABC/FMR"""
    print(f"Processando Classificação: {caminho_arquivo}")
    try:
        df = pd.read_excel(caminho_arquivo)
        # Colunas: 'Cdigo Produto', 'Classificao ABC/FMR'
        
        registros = []
        with Session(engine) as session:
            session.exec(delete(Classificacao)) # Reset total da classificação
            
            for _, row in df.iterrows():
                cod = str(row.get('Código Produto', '')).strip()
                classe = str(row.get('Classificação ABC/FMR', '')).strip()
                
                if cod and cod != 'nan':
                    registros.append(Classificacao(codigo=cod, classe_abc_fmr=classe))
            
            session.add_all(registros)
            session.commit()
        print(f"Classificação: {len(registros)} itens importados.")
        
    except Exception as e:
        print(f"Erro ao processar Classificação: {e}")

def processar_custos(caminho_arquivo, data_ref="2025_01"):
    """Importa custos de formação da aba CUSTO SP"""
    print(f"Processando Custos ({data_ref}): {caminho_arquivo}")
    try:
        # Tenta ler colunas exatas. Algumas podem ter acentos estranhos.
        # Colunas esperadas: 'Produto', 'DescriÃ§Ã£o', 'R$ Custo', 'Cobre', 'PVC', 'AlumÃ\xadnio', 'HEPR'
        # Vamos ler e mapear dinamicamente se possível ou usar 'Produto' como chave
        
        df = pd.read_excel(caminho_arquivo, sheet_name="CUSTO SP")
        
        # Mapa de colunas para normalizar nomes
        # Acentos quebrados detectados: 'DescriÃ§Ã£o', 'AlumÃ\xadnio'
        renomear = {
            'Produto': 'codigo',
            'DescriÃ§Ã£o': 'descricao',
            'R$ Custo': 'custo_total',
            'AlumÃ\xadnio': 'aluminio',
            'Alumínio': 'aluminio', # Caso o excel esteja correto em outro ambiente
            'Cobre': 'cobre',
            'PVC': 'pvc',
            'HEPR': 'hepr',
            'XLPE': 'xlpe',
            'PP': 'pp',
            'PE': 'pe',
            'TPV': 'tpv',
            'PU': 'pu',
            'Nylon': 'nylon'
        }
        
        # Encontra colunas que contenham parte do nome (ajuste para encoding quebrado)
        cols_atuais = list(df.columns)
        mapa_final = {}
        for col_real in cols_atuais:
            for k, v in renomear.items():
                if k in col_real: # match parcial pode ser perigoso, mas para 'AlumÃ' serve
                     mapa_final[col_real] = v
        
        # Priorizar match exato do renomear se houver
        for k, v in renomear.items():
            if k in cols_atuais:
                mapa_final[k] = v
                
        df = df.rename(columns=mapa_final)
        
        # Remover duplicatas de código para evitar erro de PK
        n_antes = len(df)
        df = df.drop_duplicates(subset=['codigo'], keep='first')
        n_depois = len(df)
        if n_antes > n_depois:
            print(f"  Removidos {n_antes - n_depois} registros duplicados de Custos.")
        
        registros = []
        with Session(engine) as session:
            # Limpa dados apenas desta referência
            session.exec(delete(CustosFormacao).where(CustosFormacao.data_referencia == data_ref))
            
            for _, row in df.iterrows():
                cod = str(row.get('codigo', '')).strip()
                if not cod or cod == 'nan': continue
                
                # Para colunas de composição, se não existir no excel, assume 0.0
                def get_float(col):
                    return limpar_valor(row.get(col, 0.0))
                
                item = CustosFormacao(
                    codigo=cod,
                    data_referencia=data_ref, 
                    descricao=str(row.get('descricao', '')),
                    custo_total=get_float('custo_total'),
                    cobre=get_float('cobre'),
                    pvc=get_float('pvc'),
                    aluminio=get_float('aluminio'),
                    hepr=get_float('hepr'),
                    # Outros materiais se existirem colunas. No momento só vimos esses.
                )
                registros.append(item)
            
            session.add_all(registros)
            session.commit()
            
        print(f"Custos: {len(registros)} itens importados.")
        
    except Exception as e:
        print(f"Erro ao processar Custos: {e}")

def executar_carga_inicial():
    BASE_DIR = r"c:\Users\lucas.ribeiro\OneDrive - IBRAC\Área de Trabalho\Python\Projetos Anty\GestaoEstoque\dados"
    
    # Criar banco e tabelas
    create_db_and_tables()
    
    # Processar PA
    # Processar PA (No mesmo arquivo de MP agora)
    f_mp = os.path.join(BASE_DIR, "Inventario_janeiro_2025.xlsx")
    if os.path.exists(f_mp):
        processar_pa(f_mp)
    
    # Processar MP
    f_mp = os.path.join(BASE_DIR, "Inventario_janeiro_2025.xlsx")
    if os.path.exists(f_mp):
        processar_mp(f_mp)

    # Processar Classificação
    f_cls = os.path.join(BASE_DIR, "Classificação ABC_FMR.xlsx")
    if os.path.exists(f_cls):
        processar_classificacao(f_cls)

    # Processar Custos (mesmo arquivo de MP)
    if os.path.exists(f_mp):
        # Assumindo Jan/2025 para a carga inicial
        processar_custos(f_mp, data_ref="2025_01")

if __name__ == "__main__":
    executar_carga_inicial()
