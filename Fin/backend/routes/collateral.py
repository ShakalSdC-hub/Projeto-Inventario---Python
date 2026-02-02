from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from .. import crud, models, schemas
from ..database import get_db

router = APIRouter(
    prefix="/collaterals",
    tags=["collaterals"],
)

@router.post("/", response_model=schemas.Collateral)
def create_collateral(collateral: schemas.CollateralCreate, db: Session = Depends(get_db)):
    # Validate institution exists (where collateral is held/blocked)
    db_institution = crud.get_institution(db, institution_id=collateral.institution_id)
    if not db_institution:
        raise HTTPException(status_code=404, detail="Institution not found")
        
    return crud.create_collateral(db=db, collateral=collateral)

@router.get("/", response_model=List[schemas.Collateral])
def read_collaterals(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_collaterals(db, skip=skip, limit=limit)
