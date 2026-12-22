
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.analytics import PortfolioSummaryResponse
from app.services.analytics_service import calculate_portfolio_summary


router = APIRouter(
    prefix="/analytics",
    tags=["Portfolio Analytics"]
)


# Get overall loan portfolio analytics
@router.get(
    "/portfolio-summary",
    response_model=PortfolioSummaryResponse
)
def get_portfolio_summary(
    db: Session = Depends(get_db)
):
    # Calculate portfolio statistics
    summary = calculate_portfolio_summary(db)

    return summary
