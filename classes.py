
class Product:
    # Класс продукты: id, название, цена, количество в наличии, категория
    # Конструктор
    def __init__(self, product_id, name, price, quantity, category):
        self.product_id = product_id
        self.name = name
        self.price = price
        self.quantity = quantity
        self.category = category
    # Преобразование в словарь для JSON
    def to_dict(self):
        return {
            "product_id": self.product_id, "name": self.name, "price": self.price,
            "quantity": self.quantity, "category": self.category
        }
    # Преобразование в строку
    def __str__(self):
        return f"[{self.product_id}] {self.name}  {self.category}  {self.price} руб.  В наличии: {self.quantity} шт."


class Customer:
    # Класс покупатель: id, имя
    # Конструктор
    def __init__(self, customer_id, name):
        self.customer_id = customer_id
        self.name = name
        self.history = []  # список ID заказов

    # Преобразование в словарь для JSON
    def to_dict(self):
        return {
            "customer_id": self.customer_id, "name": self.name,
            "history": self.history
        }

class Order:
    # Класс Заказ: id, id покупателя, список товаров, сумма, скидка, финальная стоимость, время заказа
    # Конструктор
    def __init__(self, order_id, customer_id, items, total, discount, final, date):
        self.order_id = order_id
        self.customer_id = customer_id
        self.items = items  # dict {product_id: quantity}
        self.total = total
        self.discount = discount
        self.final = final
        self.date = date
    # Преобразование в словарь для JSON
    def to_dict(self):
        return {
            "order_id": self.order_id, "customer_id": self.customer_id,
            "items": self.items, "total": self.total,
            "discount": self.discount, "final": self.final, "date": self.date
        }

class Cart:
    #Класс корзины: список товаров - словарь: Ключ - Id товара, значение - количество
    #Конструктор
    def __init__(self):
        self.items = {}  # {product_id: quantity}
    # Метод добавления товара в корзину
    def add(self, product_id, quantity=1):
        self.items[product_id] = self.items.get(product_id, 0) + quantity
    # Метод удаления товара из корзины
    def remove(self, product_id):
        if product_id in self.items:
            del self.items[product_id]
    # Метод изменения количества товара
    def set_qty(self, product_id, quantity):
        # Если товар закончился, то удаляет его из корзины
        if quantity <= 0:
            self.remove(product_id)
        else:
            self.items[product_id] = quantity
    # Метод полного очищения корзины
    def clear(self):
        self.items.clear()
