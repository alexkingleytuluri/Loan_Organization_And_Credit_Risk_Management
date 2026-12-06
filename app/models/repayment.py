
from sqlalchemy import Column, Integer, Float, Date, ForeignKey
from app.core.database import Base


class Repayment(Base):
    __tablename__ = "repayments"

    id = Column(Integer, primary_key=True, index=True)

    loan_id = Column(
        Integer,
        ForeignKey("loans.id"),
        nullable=False,
        index=True
    )

    installment_number = Column(Integer, nullable=False)

    amount_paid = Column(Float, nullable=False)

    payment_date = Column(Date, nullable=False)
