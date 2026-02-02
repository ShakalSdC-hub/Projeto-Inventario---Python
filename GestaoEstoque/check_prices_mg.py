from sqlmodel import Session, select
from src.banco_dados import engine, ProdutoAcabado, CustosFormacao

def check_prices():
    with Session(engine) as session:
        # Pegar itens de MG
        items_mg = session.exec(select(ProdutoAcabado).where(ProdutoAcabado.filial == 'MG')).all()
        
        diff_count = 0
        total_diff_val = 0
        
        print(f"Analisando {len(items_mg)} itens de MG...")
        
        for item in items_mg:
            # Buscar custo na tabela de referência
            custo_ref = session.exec(select(CustosFormacao).where(CustosFormacao.codigo == item.codigo)).first()
            
            if custo_ref:
                val_original = item.valor_total
                val_novo = item.quantidade * custo_ref.custo_total
                
                if abs(val_original - val_novo) > 0.01:
                    diff_count += 1
                    total_diff_val += (val_novo - val_original)
                    if diff_count <= 5:
                        print(f"Item {item.codigo}: Original={val_original:.2f} | Novo={val_novo:.2f} (Ref: {custo_ref.custo_total:.2f})")
        
        print(f"---")
        print(f"Itens com diferença de preço: {diff_count}")
        print(f"Diferença Total (Novo - Original): R$ {total_diff_val:,.2f}")

if __name__ == "__main__":
    check_prices()
