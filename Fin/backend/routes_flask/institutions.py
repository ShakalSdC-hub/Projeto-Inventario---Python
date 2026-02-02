from flask import Blueprint, request, jsonify
from backend.flask_db import get_db_session
from backend import crud, schemas
from backend.models import InstitutionSpecialty # and others if needed

bp = Blueprint('institutions', __name__, url_prefix='/institutions')

@bp.route('/', methods=['POST'])
def create_institution():
    data = request.get_json()
    # Pydantic validation manually
    try:
        inst_in = schemas.InstitutionCreate(**data)
    except Exception as e:
        return jsonify({"error": str(e)}), 400

    with get_db_session() as db:
        new_inst = crud.create_institution(db, inst_in)
        # Convert to dictionary (very basic serialization)
        # In prod, use marshmallow or similar
        return jsonify({
            "id": new_inst.id,
            "name": new_inst.name,
            "ispb_code": new_inst.ispb_code
        })

@bp.route('/', methods=['GET'])
def read_institutions():
    skip = request.args.get('skip', default=0, type=int)
    limit = request.args.get('limit', default=100, type=int)
    
    with get_db_session() as db:
        insts = crud.get_institutions(db, skip=skip, limit=limit)
        results = []
        for i in insts:
            results.append({
                "id": i.id,
                "name": i.name,
                "ispb_code": i.ispb_code,
                "internal_rating": i.internal_rating,
                "specialty": i.specialty,
                "is_fidc": i.is_fidc,
                "fidc_reserve_fund_percent": i.fidc_reserve_fund_percent
            })
        return jsonify(results)
