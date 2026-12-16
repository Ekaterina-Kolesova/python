import json
import os
import random
import unittest
from datetime import datetime

# ==============================================================================
# 1. МОДЕЛИ ДАННЫХ (models)
# ==============================================================================

class Product:
    def __init__(self, product_id, name, price, quantity, category):
        self.product_id = product_id
        self.name = name
        self.price = price
        self.quantity = quantity
        self.category = category

    def to_dict(self):
        return {
            "product_id": self.product_id, "name": self.name, "price": self.price,
            "quantity": self.quantity, "category": self.category
        }

    @classmethod
    def from_dict(cls, data):
        return cls(data["product_id"], data["name"], data["price"], 
                   data["quantity"], data["category"])

    def __str__(self):
        return f"[{self.product_id}] {self.name} | {self.category} | {self.price} руб. | В наличии: {self.quantity} шт."


class Customer:
    def __init__(self, customer_id, name, email):
        self.customer_id = customer_id
        self.name = name
        self.email = email
        self.history = []  # список ID заказов

    def to_dict(self):
        return {
            "customer_id": self.customer_id, "name": self.name, 
            "email": self.email, "history": self.history
        }

    @classmethod
    def from_dict(cls, data):
        customer = cls(data["customer_id"], data["name"], data["email"])
        customer.history = data.get("history", [])
        return customer


class Order:
    def __init__(self, order_id, customer_id, items, total, discount, final, date):
        self.order_id = order_id
        self.customer_id = customer_id
        self.items = items  # dict {product_id: quantity}
        self.total = total
        self.discount = discount
        self.final = final
        self.date = date

    def to_dict(self):
        return {
            "order_id": self.order_id, "customer_id": self.customer_id,
            "items": self.items, "total": self.total, 
            "discount": self.discount, "final": self.final, "date": self.date
        }

    @classmethod
    def from_dict(cls, data):
        return cls(data["order_id"], data["customer_id"], data["items"],
                   data["total"], data["discount"], data["final"], data["date"])


class Cart:
    def __init__(self):
        self.items = {}  # {product_id: quantity}

    def add_item(self, product_id, quantity=1):
        self.items[product_id] = self.items.get(product_id, 0) + quantity

    def remove_item(self, product_id):
        if product_id in self.items:
            del self.items[product_id]

    def update_quantity(self, product_id, quantity):
        if quantity <= 0:
            self.remove_item(product_id)
        else:
            self.items[product_id] = quantity

    def clear(self):
        self.items.clear()

# ==============================================================================
# 2. ХРАНИЛИЩЕ (storage)
# ==============================================================================

DATA_FILE = "shop_data.json"

def save_data(products, customers, orders):
    data = {
        "products": {str(k): v.to_dict() for k, v in products.items()},
        "customers": {str(k): v.to_dict() for k, v in customers.items()},
        "orders": [o.to_dict() for o in orders]
    }
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

def load_data():
    if not os.path.exists(DATA_FILE):
        return None
    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        products = {int(k): Product.from_dict(v) for k, v in data.get("products", {}).items()}
        customers = {int(k): Customer.from_dict(v) for k, v in data.get("customers", {}).items()}
        orders = [Order.from_dict(o) for o in data.get("orders", [])]
        return products, customers, orders
    except (json.JSONDecodeError, KeyError) as e:
        print(f"Ошибка чтения файла данных: {e}. Создан пустой магазин.")
        return None

def create_demo_data():
    products = {
        101: Product(101, "Ноутбук", 55000, 10, "Электроника"),
        102: Product(102, "Смартфон", 32000, 15, "Электроника"),
        103: Product(103, "Книга 'Python'", 1500, 50, "Книги"),
        104: Product(104, "Наушники", 4500, 20, "Электроника"),
        105: Product(105, "Кофеварка", 8500, 5, "Бытовая техника"),
        106: Product(106, "Рюкзак", 3000, 30, "Аксессуары"),
        107: Product(107, "Мышь", 1200, 40, "Электроника"),
    }
    customers = {
        1: Customer(1, "Иван Иванов", "ivan@mail.ru"),
        2: Customer(2, "Анна Смирнова", "anna@mail.ru"),
    }
    orders = []
    save_data(products, customers, orders)
    return products, customers, orders

def export_receipt_txt(order, customer, products):
    filename = f"receipt_{order.order_id}.txt"
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(f"=== ЧЕК № {order.order_id} ===\n")
        f.write(f"Дата: {order.date}\n")
        f.write(f"Покупатель: {customer.name}\n")
        f.write("-" * 30 + "\n")
        for pid, qty in order.items.items():
            p = products[pid]
            f.write(f"{p.name} x{qty} = {p.price * qty} руб.\n")
        f.write("-" * 30 + "\n")
        f.write(f"Сумма без скидки: {order.total} руб.\n")
        f.write(f"Скидка: {order.discount} руб.\n")
        f.write(f"ИТОГО К ОПЛАТЕ: {order.final} руб.\n")
    return filename

# ==============================================================================
# 3. ЛОГИКА МАГАЗИНА (shop)
# ==============================================================================

class Shop:
    def __init__(self):
        data = load_data()
        if data is None:
            print("Файл данных не найден. Создание демонстрационных данных...")
            self.products, self.customers, self.orders = create_demo_data()
        else:
            self.products, self.customers, self.orders = data
        
        self.current_customer = None
        self.cart = Cart()

    def save(self):
        save_data(self.products, self.customers, self.orders)

    def get_discount(self, total):
        if total > 50000: return total * 0.10
        if total > 20000: return total * 0.05
        return 0

    def login(self, customer_id):
        if customer_id in self.customers:
            self.current_customer = self.customers[customer_id]
            return True
        return False

    def show_catalog(self, sort_by=None, search_query=None):
        prods = list(self.products.values())
        if search_query:
            q = search_query.lower()
            prods = [p for p in prods if q in p.name.lower() or q in p.category.lower()]
        
        if sort_by == 'price_asc':
            prods.sort(key=lambda x: x.price)
        elif sort_by == 'price_desc':
            prods.sort(key=lambda x: x.price, reverse=True)
        elif sort_by == 'name':
            prods.sort(key=lambda x: x.name)
        return prods

    def add_to_cart(self, product_id, quantity):
        if product_id not in self.products:
            raise ValueError("Товара с таким ID не существует.")
        if quantity <= 0:
            raise ValueError("Количество должно быть больше 0.")
        self.cart.add_item(product_id, quantity)

    def checkout(self):
        if not self.cart.items:
            raise ValueError("Корзина пуста.")
        if not self.current_customer:
            raise ValueError("Необходимо авторизоваться.")

        for pid, qty in self.cart.items.items():
            if self.products[pid].quantity < qty:
                raise ValueError(f"Товара '{self.products[pid].name}' недостаточно. Остаток: {self.products[pid].quantity}")

        total = sum(self.products[pid].price * qty for pid, qty in self.cart.items.items())
        discount = self.get_discount(total)
        final = total - discount

        for pid, qty in self.cart.items.items():
            self.products[pid].quantity -= qty

        order_id = random.randint(1000, 9999)
        date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        order = Order(order_id, self.current_customer.customer_id, self.cart.items.copy(), total, discount, final, date)
        self.orders.append(order)
        self.current_customer.history.append(order_id)
        
        self.save()
        filename = export_receipt_txt(order, self.current_customer, self.products)
        self.cart.clear()
        return order, filename

# ==============================================================================
# 4. КОНСОЛЬНЫЙ ИНТЕРФЕЙС (main)
# ==============================================================================

def main():
    app = Shop()
    
    while True:
        print("\n" + "="*40)
        if not app.current_customer:
            print("1. Войти в систему")
            print("2. Просмотреть каталог (гость)")
            print("0. Выход")
            choice = input("Выберите действие: ")
            
            if choice == '1':
                try:
                    cid = int(input("Введите ID покупателя (1-Иван, 2-Анна): "))
                    if app.login(cid):
                        print(f"Добро пожаловать, {app.current_customer.name}!")
                    else:
                        print("Покупатель не найден.")
                except ValueError:
                    print("Ошибка ввода ID.")
            elif choice == '2':
                for p in app.show_catalog():
                    print(p)
            elif choice == '0':
                break
        else:
            print(f"Пользователь: {app.current_customer.name} | В корзине: {sum(app.cart.items.values())} шт.")
            print("1. Каталог")
            print("2. Поиск")
            print("3. Сортировка")
            print("4. Добавить в корзину")
            print("5. Корзина")
            print("6. Оформить заказ")
            print("7. История покупок")
            print("8. Выйти из аккаунта")
            print("0. Выход")
            choice = input("Выберите действие: ")
            
            try:
                if choice == '1':
                    for p in app.show_catalog(): print(p)
                elif choice == '2':
                    q = input("Введите запрос: ")
                    for p in app.show_catalog(search_query=q): print(p)
                elif choice == '3':
                    s = input("1-цена(возр), 2-цена(убыв), 3-название: ")
                    smap = {'1': 'price_asc', '2': 'price_desc', '3': 'name'}
                    for p in app.show_catalog(sort_by=smap.get(s)): print(p)
                elif choice == '4':
                    pid = int(input("ID товара: "))
                    qty = int(input("Количество: "))
                    app.add_to_cart(pid, qty)
                    print("Добавлено.")
                elif choice == '5':
                    for pid, qty in app.cart.items.items():
                        p = app.products[pid]
                        print(f"[{pid}] {p.name} x{qty} = {p.price*qty} руб.")
                    if app.cart.items:
                        act = input("1-Изменить кол-во, 2-Удалить, 0-Назад: ")
                        if act == '1':
                            pid = int(input("ID: ")); qty = int(input("Новое кол-во: "))
                            app.cart.update_quantity(pid, qty)
                        elif act == '2':
                            pid = int(input("ID: ")); app.cart.remove_item(pid)
                elif choice == '6':
                    order, file = app.checkout()
                    print(f"Заказ №{order.order_id} оформлен. Чек сохранен: {file}")
                elif choice == '7':
                    if not app.current_customer.history:
                        print("История пуста.")
                    else:
                        for oid in app.current_customer.history:
                            o = next((x for x in app.orders if x.order_id == oid), None)
                            if o: print(f"Заказ {o.order_id} от {o.date} на сумму {o.final} руб.")
                elif choice == '8':
                    app.current_customer = None
                    app.cart.clear()
                elif choice == '0':
                    break
            except ValueError as e:
                print(f"Ошибка: {e}")

# ==============================================================================
# 5. АВТОТЕСТЫ (test_project)
# ==============================================================================

class TestShop(unittest.TestCase):
    def setUp(self):
        self.shop = Shop()
        # Очистка перед тестом
        self.shop.products = {1: Product(1, "Test Product", 100, 5, "TestCat")}
        self.shop.customers = {1: Customer(1, "Test User", "test@test.ru")}
        self.shop.login(1) 

    def test_discount_calculation(self):
        self.assertEqual(self.shop.get_discount(10000), 0)
        self.assertEqual(self.shop.get_discount(25000), 1250) # 5%
        self.assertEqual(self.shop.get_discount(60000), 6000) # 10%

    def test_add_to_cart(self):
        self.shop.add_to_cart(1, 3)
        self.assertEqual(self.shop.cart.items[1], 3)

    def test_invalid_product_add(self):
        with self.assertRaises(ValueError):
            self.shop.add_to_cart(999, 1)

    def test_checkout_out_of_stock(self):
        self.shop.add_to_cart(1, 6) # В наличии 5
        with self.assertRaises(ValueError):
            self.shop.checkout()

    def test_successful_checkout(self):
        self.shop.add_to_cart(1, 2)
        order, _ = self.shop.checkout()
        self.assertEqual(self.shop.products[1].quantity, 3) # Списание
        self.assertEqual(order.final, 200)

if __name__ == '__main__':
    # При запуске файла напрямую запускаются тесты, чтобы проверить работоспособность
    print("Запуск автотестов...")
    unittest.main(argv=['first-arg-is-ignored'], exit=False)
    
    print("\nЗапуск консольного интерфейса...")
    main()