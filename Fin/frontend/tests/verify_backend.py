import sys
import os

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from fastapi.testclient import TestClient
from backend.main import app

# Create a client
client = TestClient(app)

def test_read_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "IBRAC Financial System API is running"}
    print("ROOT: OK")

def test_create_institution():
    # Test Data
    inst_data = {
        "name": "Banco Teste",
        "ispb_code": "12345678",
        "internal_rating": "AAA",
        "is_fidc": False,
        "specialty": "geral"
    }
    response = client.post("/institutions/", json=inst_data)
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Banco Teste"
    print("CREATE INSTITUTION: OK")
    return data["id"]

def test_simulator():
    sim_data = {
        "investment_amount": 100000,
        "days": 30,
        "bank_rate_monthly": 1.0, 
        "supplier_discount_percent": 2.0 
    }
    # 1% cost < 2% gain -> Should take loan
    response = client.post("/simulator/opportunity-cost", json=sim_data)
    assert response.status_code == 200
    data = response.json()
    assert data["recommendation"] == "TAKE_LOAN_AND_PAY_CASH"
    print("SIMULATOR: OK")

def run_tests():
    print("Starting Verification...")
    try:
        test_read_root()
        inst_id = test_create_institution()
        test_simulator()
        print("\nALL BACKEND TESTS PASSED SUCCESSFULLY!")
    except Exception as e:
        print(f"\nTEST FAILED: {str(e)}")

if __name__ == "__main__":
    run_tests()
