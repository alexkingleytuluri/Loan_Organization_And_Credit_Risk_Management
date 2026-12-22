
from pydantic import BaseModel


class PortfolioSummaryResponse(BaseModel):
    total_loan_applications: int
    total_approved_loans: int
    total_pending_loans: int
    total_rejected_loans: int

    total_approved_loan_amount: float
    total_repayments_received: float
    total_remaining_scheduled_repayment: float

    loan_approval_rate: float
