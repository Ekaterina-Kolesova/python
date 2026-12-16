# модуль для сериализации JSON
import json
# модуль для работы с файлами
import os
from classes import Product, Customer, Order


class Storage:
    FILE = "shop_data.json"

    @staticmethod
    #Сохраняем данные
    def save(products, customers, orders):
        data = {
            "products": {str(k): v.to_dict() for k, v in products.items()},
            "customers": {str(k): v.to_dict() for k, v in customers.items()},
            "orders": [o.to_dict() for o in orders]
        }
        # записываем в файл shop_data.json, метод write,
        with open(Storage.FILE, "w", encoding="utf-8") as f:
            json.dump(data, f)

    @staticmethod
    # Выгрузка данных из файла
    def load():
        if not os.path.exists(Storage.FILE):
            return None
        try:
            with open(Storage.FILE, encoding="utf-8") as f:
                d = json.load(f)
            products = {
                int(k): Product(v["product_id"], v["name"], v["price"], v["quantity"], v["category"])
                for k, v in d["products"].items()
            }
            customers = {
                int(k): Customer(v["customer_id"], v["name"])
                for k, v in d["customers"].items()
            }
            orders = [
                Order(o["order_id"], o["customer_id"], o["items"], o["total"],
                      o["discount"], o["final"], o["date"])
                for o in d["orders"]
            ]
            return products, customers, orders
        except Exception as e:
            print("Ошибка чтения:", e)
            return None

    @staticmethod
    # Создание чека
    def export_txt(order, customer, products):
        fname = f"receipt_{order.order_id}.txt"
        with open(fname, "w", encoding="utf-8") as f:
            f.write(f"Чек №{order.order_id} | {order.date}\n")
            f.write(f"Покупатель: {customer.name}\n")
            for pid, q in order.items.items():
                p = products[pid]
                f.write(f"{p.name} x{q} = {p.price * q}\n")
            f.write(f"Сумма: {order.total} | Скидка: {order.discount} | Итого: {order.final}\n")
        return fname