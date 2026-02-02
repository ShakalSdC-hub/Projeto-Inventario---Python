from sqlmodel import Session, select, func
from src.banco_dados import engine, ProdutoAcabado

with Session(engine) as session:
    results = session.exec(select(ProdutoAcabado.filial, func.count(ProdutoAcabado.codigo)).group_by(ProdutoAcabado.filial)).all()
    print("Contagem por Filial:")
    for row in results:
        print(row)
        
    total = session.exec(select(func.count(ProdutoAcabado.codigo))).one()
    print(f"Total: {total}")
