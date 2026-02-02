from datetime import date
from typing import Optional

def calculate_opportunity_cost(
    investment_amount: float,
    days: int,
    bank_rate_monthly: float,
    supplier_discount_percent: float
) -> dict:
    """
    Compares the cost of taking a loan vs the gain of a supplier discount.
    
    Args:
        investment_amount: Value to be paid.
        days: Period of the loan/cash gap.
        bank_rate_monthly: Monthly interest rate of the credit line (e.g. 1.2 for 1.2%).
        supplier_discount_percent: Discount offered by supplier for cash payment (e.g. 5.0 for 5%).
        
    Returns:
        Dictionary with calculation results and recommendation.
    """
    
    # Calculate Bank Cost
    # Simple compound interest for the period
    # rate_daily = (1 + rate_monthly/100)^(1/30) - 1
    
    monthly_factor = 1 + (bank_rate_monthly / 100)
    daily_factor = monthly_factor ** (1/30)
    total_factor = daily_factor ** days
    
    future_value_loan = investment_amount * total_factor
    cost_of_credit = future_value_loan - investment_amount
    
    # Calculate Discount Gain
    # If I pay cash, I pay (Amount * (1 - discount)). 
    # The "gain" is the discount amount.
    discount_amount = investment_amount * (supplier_discount_percent / 100)
    
    net_result = discount_amount - cost_of_credit
    recommendation = "TAKE_LOAN_AND_PAY_CASH" if net_result > 0 else "PAY_INSTALLMENTS"
    
    return {
        "cost_of_credit": round(cost_of_credit, 2),
        "discount_gained": round(discount_amount, 2),
        "net_saving": round(net_result, 2),
        "recommendation": recommendation,
        "details": f"Saving of {net_result:.2f} if you take the loan at {bank_rate_monthly}% pm to get {supplier_discount_percent}% discount."
    }
