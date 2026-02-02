from sqlalchemy.orm import Session
from . import models, schemas

# Institutions
def get_institution(db: Session, institution_id: int):
    return db.query(models.Institution).filter(models.Institution.id == institution_id).first()

def get_institutions(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Institution).offset(skip).limit(limit).all()

def create_institution(db: Session, institution: schemas.InstitutionCreate):
    db_institution = models.Institution(**institution.dict())
    db.add(db_institution)
    db.commit()
    db.refresh(db_institution)
    return db_institution

# Credit Lines
def get_credit_lines(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.CreditLine).offset(skip).limit(limit).all()

def create_credit_line(db: Session, credit_line: schemas.CreditLineCreate):
    db_credit_line = models.CreditLine(**credit_line.dict())
    db.add(db_credit_line)
    db.commit()
    db.refresh(db_credit_line)
    return db_credit_line

# Collateral
def get_collaterals(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Collateral).offset(skip).limit(limit).all()

def create_collateral(db: Session, collateral: schemas.CollateralCreate):
    db_collateral = models.Collateral(**collateral.dict())
    db.add(db_collateral)
    db.commit()
    db.refresh(db_collateral)
    return db_collateral
