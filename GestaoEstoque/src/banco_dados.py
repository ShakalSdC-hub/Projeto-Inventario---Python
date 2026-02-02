from typing import Optional
from sqlmodel import Field, SQLModel, create_engine, Session

# Definição das Tabelas

class ProdutoAcabado(SQLModel, table=True):
    __table_args__ = {"extend_existing": True}
    id: Optional[int] = Field(default=None, primary_key=True)
    codigo: str = Field(index=True)
    descricao: str
    local: Optional[str] = None
    filial: Optional[str] = None # SP ou MG
    quantidade: float
    preco_custo: float
    valor_total: float
    data_arquivo: str  # Para identificar a origem (ex: "2026_01")

class MateriaPrima(SQLModel, table=True):
    __table_args__ = {"extend_existing": True}
    id: Optional[int] = Field(default=None, primary_key=True)
    codigo: str = Field(index=True)
    descricao: str
    fornecedor: Optional[str] = None
    nota_fiscal: Optional[str] = None
    quantidade: float
    valor_total: float
    filial: str  # SP ou MG
    data_arquivo: str

class Classificacao(SQLModel, table=True):
    __table_args__ = {"extend_existing": True}
    codigo: str = Field(primary_key=True)
    classe_abc_fmr: str

class CustosFormacao(SQLModel, table=True):
    __table_args__ = {"extend_existing": True}
    codigo: str = Field(primary_key=True)
    data_referencia: str = Field(primary_key=True) # Ex: "2025_01"
    descricao: str
    custo_total: float
    cobre: float = 0.0
    pvc: float = 0.0
    aluminio: float = 0.0
    xlpe: float = 0.0
    hepr: float = 0.0
    pp: float = 0.0
    pe: float = 0.0
    tpv: float = 0.0
    pu: float = 0.0
    nylon: float = 0.0

# Configuração do Banco
sqlite_file_name = "banco/inventory_v2.db"
sqlite_url = f"sqlite:///{sqlite_file_name}"

engine = create_engine(sqlite_url)

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)

def get_session():
    return Session(engine)
