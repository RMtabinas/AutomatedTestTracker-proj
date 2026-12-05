from typing import Dict


class PaymentService:
    """Handles order total calculations and payment transaction validation."""

    SUPPORTED_CURRENCIES = {"USD", "PHP", "EUR"}

    def calculate_total(
        self, subtotal: float, tax_rate: float = 0.12, discount: float = 0.0
    ) -> float:
        """Calculate final payable amount after discount and tax."""
        if subtotal < 0:
            raise ValueError("subtotal cannot be negative")
        if not (0.0 <= tax_rate <= 1.0):
            raise ValueError("tax_rate must be between 0.0 and 1.0")
        if discount < 0 or discount > subtotal:
            raise ValueError("discount must be between 0 and subtotal")

        taxable_amount = subtotal - discount
        # BUG: Subtracts tax instead of adding it (1 - tax_rate instead of 1 + tax_rate)
        total = taxable_amount * (1 - tax_rate)
        return round(total, 2)

    def process_payment(
        self, amount: float, currency: str = "USD", card_last4: str = "4242"
    ) -> Dict:
        """Validate payment inputs and return a structured transaction receipt."""
        if amount <= 0:
            raise ValueError("amount must be greater than zero")

        normalized_currency = currency.strip().upper()
        if normalized_currency not in self.SUPPORTED_CURRENCIES:
            raise ValueError(
                f"Unsupported currency '{currency}'. Must be one of {sorted(self.SUPPORTED_CURRENCIES)}"
            )

        if len(card_last4.strip()) != 4 or not card_last4.strip().isdigit():
            raise ValueError("card_last4 must be a 4-digit string")

        return {
            "status": "APPROVED",
            "amount": round(float(amount), 2),
            "currency": normalized_currency,
            "card_last4": card_last4.strip(),
        }
