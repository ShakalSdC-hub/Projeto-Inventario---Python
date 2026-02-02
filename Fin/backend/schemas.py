from pydantic import BaseModel
from typing import Optional, List
from datetime import date
from enum import Enum

# Enums
class InstitutionSpecialty(str, Enum):
    CAMBIO = "cambio"
    CAPITAL_GIRO = "capital_giro"
    ANTECIPACAO = "antecipacao"
    GERAL = "geral"

class CreditLineType(str, Enum):
    DIRECTED = "directed"
    PRIVATE = "private"

class IndexerType(str, Enum):
    CDI = "cdi"
    SELIC = "selic"
    PREFIXED = "prefixed"

class CollateralType(str, Enum):
    IMOVEL = "imovel"
    MAQUINA = "maquina"
    RECEBIVEL = "recebivel"
    AVAL = "aval"
    ALIENACAO = "alienacao"

# Institution Schemas
class InstitutionBase(BaseModel):
    name: str
    ispb_code: str
    internal_rating: str
    contact_info: Optional[str] = None
    is_fidc: bool = False
    fidc_reserve_fund_percent: Optional[float] = None
    fidc_discount_rate: Optional[float] = None
    specialty: InstitutionSpecialty = InstitutionSpecialty.GERAL

class InstitutionCreate(InstitutionBase):
    pass

class Institution(InstitutionBase):
    id: int
    
    class Config:
        from_attributes = True

# CreditLine Schemas
class CreditLineBase(BaseModel):
    institution_id: int
    line_type: CreditLineType
    contract_amount: float
    current_balance: float
    signature_date: date
    due_date: date
    grace_period_end: Optional[date] = None
    indexer: str
    spread: float
    ccb_document_path: Optional[str] = None

class CreditLineCreate(CreditLineBase):
    pass

class CreditLine(CreditLineBase):
    id: int
    
    class Config:
        from_attributes = True

# Collateral Schemas
class CollateralBase(BaseModel):
    institution_id: int
    collateral_type: CollateralType
    description: str
    market_value: float
    forced_liquidation_value: float
    validation_date: date
    revalidation_alert_date: date

class CollateralCreate(CollateralBase):
    pass

class Collateral(CollateralBase):
    id: int
    
    class Config:
        from_attributes = True
