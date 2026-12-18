
from pydantic import BaseModel, Field, ConfigDict
from datetime import date


# Schema for recording a repayment
class RepaymentCreate(BaseModel):
    loan_id: int = Field(..., gt=0)
    installment_number: int = Field(..., gt=0)
    amount_paid: float = Field(..., gt=0)
    payment_date: date


# Schema for returning a repayment record
class RepaymentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    loan_id: int
    installment_number: int
    amount_paid: float
    payment_date: date


# Schema for returning multiple repayments
class RepaymentListResponse(BaseModel):
    total_repayments: int
    repayments: list[RepaymentResponse]


# Schema for successful repayment registration
class RepaymentRegistrationResponse(BaseModel):
    message: str
    repayment: RepaymentResponse


# Schema for overall loan account summary
class LoanAccountSummaryResponse(BaseModel):
    loan_id: int
    total_scheduled_amount: float
    total_amount_paid: float
    remaining_amount: float
    total_installments: int
    paid_installments: int
    partially_paid_installments: int
    pending_installments: int
