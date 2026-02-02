from flask import Blueprint, request, jsonify
from backend.services import calculator

bp = Blueprint('simulator', __name__, url_prefix='/simulator')

@bp.route('/opportunity-cost', methods=['POST'])
def calculate():
    data = request.get_json()
    try:
        # data = {"investment_amount": ..., "days": ...}
        result = calculator.calculate_opportunity_cost(
            investment_amount=data.get('investment_amount'),
            days=data.get('days'),
            bank_rate_monthly=data.get('bank_rate_monthly'),
            supplier_discount_percent=data.get('supplier_discount_percent')
        )
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 400
