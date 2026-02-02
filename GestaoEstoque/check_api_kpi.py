import requests

try:
    print("Verificando endpoint /kpis...")
    r = requests.get("http://127.0.0.1:8000/kpis")
    data = r.json()
    
    print("Resposta /kpis:", data)
    
    if 'filiais' in data:
        mg_val = data['filiais'].get('MG')
        print(f"Valor MG na API: {mg_val}")
    else:
        print("Chave 'filiais' não encontrada na resposta.")

except Exception as e:
    print(f"Erro: {e}")
