import unittest
from payment_service import PaymentService


class TestPaymentService(unittest.TestCase):
    def setUp(self) -> None:
        self.service = PaymentService()

    def test_calculate_total_with_tax_and_discount(self) -> None:
        total = self.service.calculate_total(subtotal=100.0, tax_rate=0.12, discount=10.0)
        self.assertEqual(total, 100.8)

    def test_calculate_total_rejects_invalid_discount(self) -> None:
        with self.assertRaises(ValueError):
            self.service.calculate_total(subtotal=50.0, discount=60.0)

    def test_process_payment_success(self) -> None:
        receipt = self.service.process_payment(amount=250.0, currency="php", card_last4="1234")
        self.assertEqual(receipt["status"], "APPROVED")
        self.assertEqual(receipt["currency"], "PHP")
        self.assertEqual(receipt["amount"], 250.0)

    def test_process_payment_rejects_unsupported_currency(self) -> None:
        with self.assertRaises(ValueError):
            self.service.process_payment(amount=100.0, currency="JPY", card_last4="4242")


if __name__ == "__main__":
    unittest.main()
