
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


# Schema for an individual overdue installment
class OverdueInstallmentResponse(BaseModel):
    installment_number: int
    due_date: date
    scheduled_emi: float
    total_paid: float
    overdue_amount: float
    days_past_due: int


# Schema for overall loan delinquency information
class LoanDelinquencyResponse(BaseModel):
    loan_id: int
    as_of_date: date
    disbursement_date: date
    total_overdue_amount: float
    overdue_installment_count: int
    oldest_overdue_due_date: date | None
    days_past_due: int
    delinquency_status: str
    overdue_installments: list[OverdueInstallmentResponse]
