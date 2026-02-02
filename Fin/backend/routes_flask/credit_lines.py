from flask import Blueprint, request, jsonify
from backend.flask_db import get_db_session
from backend import crud, schemas

bp = Blueprint('credit_lines', __name__, url_prefix='/credit-lines')

@bp.route('/', methods=['POST'])
def create_credit_line():
    data = request.get_json()
    try:
        credit_in = schemas.CreditLineCreate(**data)
    except Exception as e:
        return jsonify({"error": str(e)}), 400

    with get_db_session() as db:
        # Check institution
        inst = crud.get_institution(db, credit_in.institution_id)
        if not inst:
            return jsonify({"error": "Institution not found"}), 404
            
        new_line = crud.create_credit_line(db, credit_in)
        return jsonify({"id": new_line.id, "status": "created"})

@bp.route('/', methods=['GET'])
def read_credit_lines():
    skip = request.args.get('skip', default=0, type=int)
    limit = request.args.get('limit', default=100, type=int)
    
    with get_db_session() as db:
        lines = crud.get_credit_lines(db, skip, limit)
        results = []
        for l in lines:
            results.append({
                "id": l.id,
                "institution_id": l.institution_id,
                "line_type": l.line_type,
                "contract_amount": l.contract_amount,
                "current_balance": l.current_balance,
                "indexer": l.indexer,
                "spread": l.spread
            })
        return jsonify(results)
