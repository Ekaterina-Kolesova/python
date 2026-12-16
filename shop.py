# модуль для рандомных значений
import random
# модуль для времени
from datetime import datetime
from classes import Product, Customer, Cart, Order
from serialize import Storage

#Основная логика
class Shop:
    #Конструктор
    def __init__(self):
        # Достаем данные из Json файла
        loaded = Storage.load()
        # Если в файле нет никаких данных, или нет файла, то
        # создаём дефолтные данные
        if loaded is None:
            self.products = {
                1: Product(1, "Ноутбук", 55000, 10, "Электро"),
                2: Product(2, "Книга", 1500, 50, "Книги"),
                3: Product(3, "Мышь", 1200, 40, "Электро")
            }
            self.customers = {1: Customer(1, "Екатерина"),
                              2: Customer(2, "Татьяна")}
            self.orders = []
            # Сохраняем полученные значения для JSON Файла
            Storage.save(self.products, self.customers, self.orders)
        else:
            self.products, self.customers, self.orders = loaded

        self.cart = Cart()
        self.user = None
    # Метод создания скидки
    def discount(self, total):
        if total > 50000:
            return total * 0.10
        if total > 20000:
            return total * 0.05
        return 0
    #Метод поиска по имени или категории
    #Сортировка по цене или имени
    def search(self, q="", sort=None):
        res = [p for p in self.products.values()
               if q.lower() in p.name.lower() or q.lower() in p.category.lower()]
        if sort == "price":
            res.sort(key=lambda x: x.price)
        elif sort == "name":
            res.sort(key=lambda x: x.name)
        return res
    #Метод добавления товара в корзину
    def add_to_cart(self, pid, qty):
        if pid not in self.products:
            raise ValueError("Товара с таким ID не существует")
        if qty <= 0:
            raise ValueError("Количество должно быть больше 0")
        p = self.products[pid]
        current = self.cart.items.get(pid, 0)
        if current + qty > p.quantity:
            raise ValueError(f"Недостаточно '{p.name}'. В наличии: {p.quantity}, в корзине: {current}")
        self.cart.add(pid, qty)
    # Оформление заказа
    def checkout(self):
        #Пользователь не авторизован
        if not self.user:
            raise ValueError("Войдите")
        # Корзина пуста
        if not self.cart.items:
            raise ValueError("Корзина пуста")
        # Нет достаточного кол-ва товара
        for pid, q in self.cart.items.items():
            if self.products[pid].quantity < q:
                raise ValueError(f"Мало {self.products[pid].name}")
        # расчёты итоговой стоимости корзины
        total = sum(self.products[pid].price * q for pid, q in self.cart.items.items())
        disc = self.discount(total)
        final = total - disc
        # при заказе уменьшить кол-во товара
        for pid, q in self.cart.items.items():
            self.products[pid].quantity -= q
        #Рандомный номер заказа
        oid = random.randint(1000, 9999)
        #Передаём данные в класс Order
        order = Order(oid, self.user.customer_id, self.cart.items.copy(), total, disc, final,
                      datetime.now().strftime("%Y-%m-%d %H:%M"))
        # Добавляем в список заказов новый
        self.orders.append(order)
        # Клиенту добавляем в историю этот заказ
        self.user.history.append(oid)
        # Сохраняем и экспортируем данные для хранения в файле
        Storage.save(self.products, self.customers, self.orders)
        Storage.export_txt(order, self.user, self.products)
        self.cart.clear()
        return order