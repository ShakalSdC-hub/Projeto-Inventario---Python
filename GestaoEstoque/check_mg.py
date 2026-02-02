from sqlmodel import Session, select, func
from src.banco_dados import engine, ProdutoAcabado

def check_mg_total():
    with Session(engine) as session:
        statement = select(func.sum(ProdutoAcabado.valor_total)).where(ProdutoAcabado.filial == 'MG')
        result = session.exec(statement).first()
        print(f"Total MG no Banco de Dados: R$ {result:,.2f}")
        
        # Contagem de itens
        count_stmt = select(func.count(ProdutoAcabado.id)).where(ProdutoAcabado.filial == 'MG')
        count = session.exec(count_stmt).first()
        print(f"Total de Itens MG: {count}")

if __name__ == "__main__":
    check_mg_total()
