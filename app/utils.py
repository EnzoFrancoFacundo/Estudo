def format_currency(value: float) -> str:
    return f"R$ {value:,.2f}"

def validate_amount(amount: float) -> bool:
    return amount > 0
