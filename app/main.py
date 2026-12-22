from fastapi import FastAPI
from app.api.repayment import router as repayment_router
from app.api.customer import router as customer_router
from app.core.database import engine, Base
from app.models import customer
from app.models import loan
from app.models.repayment import Repayment
from app.api.loan import router as loan_router
from app.api.analytics import router as analytics_router

app = FastAPI(
    title="Loan Organization and Credit Risk Management",
    description="A loan management system with ML-based credit risk assessment",
    version="1.0.0"
)

# Create database tables
Base.metadata.create_all(bind=engine)

# Connect customer API
app.include_router(customer_router)
app.include_router(loan_router)
app.include_router(repayment_router)
app.include_router(analytics_router)

@app.get("/")
def home():
    return {
        "message": "Welcome to Loan Organization and Credit Risk Management System",
        "status": "Backend is running successfully"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }