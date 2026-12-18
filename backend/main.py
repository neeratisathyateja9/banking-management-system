import os
from datetime import datetime
from decimal import Decimal
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy import create_engine, String, DateTime, Numeric, ForeignKey
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, sessionmaker, Session

DATABASE_URL = os.getenv("DATABASE_URL") or "sqlite:///./banking_demo.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {})
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

class Base(DeclarativeBase): pass

class Account(Base):
    __tablename__ = "accounts"
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    customer_name: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(150), unique=True, index=True)
    balance: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0.00"))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    transactions = relationship("Transaction", back_populates="account", cascade="all, delete-orphan")

class Transaction(Base):
    __tablename__ = "transactions"
    id: Mapped[int] = mapped_column(primary_key=True)
    account_id: Mapped[int] = mapped_column(ForeignKey("accounts.id"))
    kind: Mapped[str] = mapped_column(String(20))
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    account = relationship("Account", back_populates="transactions")

Base.metadata.create_all(bind=engine)
app = FastAPI(title="Banking Management Demo API")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

class AccountCreate(BaseModel):
    customer_name: str = Field(min_length=2, max_length=100)
    email: str

class MoneyRequest(BaseModel):
    amount: Decimal = Field(gt=0, max_digits=10, decimal_places=2)

def get_db():
    db = SessionLocal()
    try: yield db
    finally: db.close()

@app.get("/")
def home(): return {"message":"Banking Management Demo API","docs":"/docs"}

@app.post("/api/accounts", status_code=201)
def create_account(payload: AccountCreate, db: Session = Depends(get_db)):
    existing = db.query(Account).filter_by(email=payload.email).first()
    if existing: raise HTTPException(409, "An account with this email already exists")
    account = Account(customer_name=payload.customer_name, email=payload.email, balance=Decimal("0.00"))
    db.add(account); db.commit(); db.refresh(account)
    return account

@app.get("/api/accounts")
def list_accounts(db: Session = Depends(get_db)):
    return db.query(Account).order_by(Account.id.desc()).all()

def apply_transaction(account_id: int, amount: Decimal, kind: str, db: Session):
    account = db.get(Account, account_id)
    if not account: raise HTTPException(404, "Account not found")
    if kind == "withdrawal" and account.balance < amount:
        raise HTTPException(400, "Insufficient demo balance")
    account.balance = account.balance + amount if kind == "deposit" else account.balance - amount
    transaction = Transaction(account_id=account_id, kind=kind, amount=amount)
    db.add(transaction); db.commit(); db.refresh(account)
    return {"account_id": account.id, "balance": account.balance, "transaction": transaction}

@app.post("/api/accounts/{account_id}/deposit")
def deposit(account_id: int, payload: MoneyRequest, db: Session = Depends(get_db)):
    return apply_transaction(account_id, payload.amount, "deposit", db)

@app.post("/api/accounts/{account_id}/withdraw")
def withdraw(account_id: int, payload: MoneyRequest, db: Session = Depends(get_db)):
    return apply_transaction(account_id, payload.amount, "withdrawal", db)

@app.get("/api/accounts/{account_id}/transactions")
def transactions(account_id: int, db: Session = Depends(get_db)):
    if not db.get(Account, account_id): raise HTTPException(404, "Account not found")
    return db.query(Transaction).filter_by(account_id=account_id).order_by(Transaction.created_at.desc()).all()
