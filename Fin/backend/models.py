from sqlalchemy import Column, Integer, String, Boolean, Float, Date, ForeignKey, Enum, Text
from sqlalchemy.orm import relationship
import enum
from .database import Base

class UserRole(str, enum.Enum):
    ADMIN = "admin" # Finance
    VIEWER_PLUS = "viewer_plus" # Director
    STRATEGIC = "strategic" # Supply

class InstitutionSpecialty(str, enum.Enum):
    CAMBIO = "cambio"
    CAPITAL_GIRO = "capital_giro"
    ANTECIPACAO = "antecipacao"
    GERAL = "geral"

class CreditLineType(str, enum.Enum):
    DIRECTED = "directed" # BNDES etc
    PRIVATE = "private"

class IndexerType(str, enum.Enum):
    CDI = "cdi"
    SELIC = "selic"
    PREFIXED = "prefixed"

class CollateralType(str, enum.Enum):
    IMOVEL = "imovel"
    MAQUINA = "maquina"
    RECEBIVEL = "recebivel"
    AVAL = "aval"
    ALIENACAO = "alienacao"

class Institution(Base):
    __tablename__ = "institutions"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    ispb_code = Column(String)
    internal_rating = Column(String) # AAA, A, B...
    contact_info = Column(Text) # JSON or text blob for manager contacts
    
    # FIDC specifics
    is_fidc = Column(Boolean, default=False)
    fidc_reserve_fund_percent = Column(Float, nullable=True)
    fidc_discount_rate = Column(Float, nullable=True)
    
    specialty = Column(String, default=InstitutionSpecialty.GERAL) # Stored as string or comma-sep

    credit_lines = relationship("CreditLine", back_populates="institution")
    collaterals = relationship("Collateral", back_populates="institution")

class CreditLine(Base):
    __tablename__ = "credit_lines"

    id = Column(Integer, primary_key=True, index=True)
    institution_id = Column(Integer, ForeignKey("institutions.id"))
    
    line_type = Column(String) # Directed vs Private
    contract_amount = Column(Float)
    current_balance = Column(Float)
    
    signature_date = Column(Date)
    due_date = Column(Date)
    grace_period_end = Column(Date, nullable=True)
    
    indexer = Column(String) # CDI, Selic...
    spread = Column(Float)
    
    ccb_document_path = Column(String, nullable=True)

    institution = relationship("Institution", back_populates="credit_lines")

class Collateral(Base):
    __tablename__ = "collaterals"

    id = Column(Integer, primary_key=True, index=True)
    institution_id = Column(Integer, ForeignKey("institutions.id"))
    
    collateral_type = Column(String) # Imovel, Maquina...
    description = Column(String)
    
    market_value = Column(Float)
    forced_liquidation_value = Column(Float)
    
    validation_date = Column(Date)
    revalidation_alert_date = Column(Date)

    institution = relationship("Institution", back_populates="collaterals")

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    role = Column(String, default=UserRole.VIEWER_PLUS)
    is_active = Column(Boolean, default=True)

class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    action = Column(String)
    entity = Column(String) # e.g., "CreditLine"
    entity_id = Column(Integer)
    timestamp = Column(Date) # Should be DateTime in full impl
    details = Column(Text)
