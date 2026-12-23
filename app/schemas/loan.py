from pydantic import BaseModel, Field, ConfigDict
from enum import Enum
from datetime import date


# Allowed loan statuses
class LoanStatus(str, Enum):
    PENDING = "Pending"
    APPROVED = "Approved"
    REJECTED = "Rejected"

# Loan creation schema
class LoanCreate(BaseModel):
    customer_id: int = Field(..., gt=0)
    loan_amount: float = Field(..., gt=0)
    interest_rate: float = Field(..., ge=0, le=100)
    loan_duration: int = Field(..., gt=0, le=360)


# Loan response schema
class LoanResponse(BaseModel):
    id: int
    customer_id: int
    loan_amount: float
    interest_rate: float
    loan_duration: int
    loan_status: str
    disbursement_date: date | None = None

    model_config = ConfigDict(from_attributes=True)


# Loan list response schema
class LoanListResponse(BaseModel):
    total_loans: int
    loans: list[LoanResponse]


# Loan registration response schema
class LoanRegistrationResponse(BaseModel):
    message: str
    loan: LoanResponse

# Loan update schema
class LoanUpdate(BaseModel):
    loan_amount: float = Field(..., gt=0)
    interest_rate: float = Field(..., ge=0, le=100)
    loan_duration: int = Field(..., gt=0, le=360)

# Loan status update schema
class LoanStatusUpdate(BaseModel):
    loan_status: LoanStatus


# Loan eligibility result schema
class EligibilityResult(BaseModel):
    eligible: bool
    reasons: list[str]
    maximum_loan_amount: float


# Loan eligibility response schema
class EligibilityResponse(BaseModel):
    loan_id: int
    customer_id: int
    eligibility: EligibilityResult

# Loan disbursement request schema
class LoanDisbursementRequest(BaseModel):
    disbursement_date: date