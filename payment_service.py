def calculate_total(amount: float, tax_rate: float = 0.12, discount: float = 0.0) -> float:
    """Calculate final payment total after discount and tax."""
    if amount < 0:
        raise ValueError("Amount cannot be negative.")
    if not (0.0 <= tax_rate <= 1.0):
        raise ValueError("Tax rate must be between 0.0 and 1.0.")
    if discount < 0 or discount > amount:
        raise ValueError("Invalid discount amount.")

    subtotal = amount - discount
    return round(subtotal * (1 + tax_rate), 2)
