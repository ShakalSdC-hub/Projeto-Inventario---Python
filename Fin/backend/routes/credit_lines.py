from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from .. import crud, models, schemas
from ..database import get_db

router = APIRouter(
    prefix="/credit-lines",
    tags=["credit-lines"],
)

@router.post("/", response_model=schemas.CreditLine)
def create_credit_line(credit_line: schemas.CreditLineCreate, db: Session = Depends(get_db)):
    # Validate institution exists
    db_institution = crud.get_institution(db, institution_id=credit_line.institution_id)
    if not db_institution:
        raise HTTPException(status_code=404, detail="Institution not found")
    
    return crud.create_credit_line(db=db, credit_line=credit_line)

@router.get("/", response_model=List[schemas.CreditLine])
def read_credit_lines(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_credit_lines(db, skip=skip, limit=limit)
