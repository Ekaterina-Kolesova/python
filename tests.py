import unittest
from classes import Product, Customer, Cart
from shop import Shop


class TestShop(unittest.TestCase):
    # Данные, с которыми работают тесты
    def setUp(self):
        self.s = Shop()
        self.s.products = {1: Product(1, "T", 100, 5, "C")}
        self.s.customers = {1: Customer(1, "U")}
        self.s.user = self.s.customers[1]
        self.s.cart = Cart()
# Проверка работы скидки при различных суммах заказа
    def test_discount(self):
        self.assertEqual(self.s.discount(10000), 0)
        self.assertEqual(self.s.discount(25000), 1250)
        self.assertEqual(self.s.discount(60000), 6000)
# Корректность добавления карточки
    def test_add_cart(self):
        self.s.add_to_cart(1, 3)
        self.assertEqual(self.s.cart.items[1], 3)
#Несуществующий товар
    def test_bad_add(self):
        with self.assertRaises(ValueError):
            self.s.add_to_cart(99, 1)
# Попытка заказать больше, чем есть
    def test_low_stock(self):
        with self.assertRaises(ValueError):
            self.s.add_to_cart(1, 6)
# Оформление заказа
    def test_checkout_ok(self):
        self.s.add_to_cart(1, 2)
        o = self.s.checkout()
        self.assertEqual(o.final, 200)
        self.assertEqual(self.s.products[1].quantity, 3)


if __name__ == "__main__":
    unittest.main()