import unittest
from payment_service import calculate_total


class TestPaymentService(unittest.TestCase):
    def test_standard_payment_with_tax(self):
        self.assertEqual(calculate_total(100.0, tax_rate=0.12), 112.0)

    def test_payment_with_discount(self):
        self.assertEqual(calculate_total(200.0, tax_rate=0.10, discount=50.0), 165.0)

    def test_negative_amount_raises(self):
        with self.assertRaises(ValueError):
            calculate_total(-10.0)

    def test_discount_exceeding_amount_raises(self):
        with self.assertRaises(ValueError):
            calculate_total(50.0, discount=60.0)


if __name__ == "__main__":
    unittest.main()
