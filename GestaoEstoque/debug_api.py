import requests
import pandas as pd

try:
    print("Testando API /dados...")
    r = requests.get("http://127.0.0.1:8000/dados")
    data = r.json()
    
    if not isinstance(data, list):
        print(f"Erro: Resposta não é lista. Tipo: {type(data)}")
        exit()
        
    print(f"Total registros: {len(data)}")
    
    if len(data) > 0:
        item = data[0]
        print(f"Colunas no JSON: {list(item.keys())}")
        
        # Verificar cobre
        tem_cobre = any(i.get('cobre') is not None and i.get('cobre') > 0 for i in data)
        print(f"Algum item tem cobre > 0? {tem_cobre}")
        
        # Mostrar exemplo com cobre
        for i in data:
            if i.get('cobre') and i['cobre'] > 0:
                print(f"Exemplo item com cobre: {i['codigo']} - Qtd: {i['quantidade']} - Cobre: {i['cobre']}")
                break
    else:
        print("Dataset vazio.")
        
except Exception as e:
    print(f"Erro ao testar API: {e}")
