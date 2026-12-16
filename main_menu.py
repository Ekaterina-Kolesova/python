from shop import Shop


class ConsoleMenu:
    def __init__(self):
        self.shop = Shop()

    def run(self):
        while True:
            print("\n1.Вход 2.Каталог 3.Поиск 4.Сортировка 5.Корзина 6.Заказ 7.История 0.Выход")
            c = input("> ")
            try:
                self.handle(c)
            except ValueError as e:
                print("Ошибка:", e)
            except KeyError:
                print("Не найден ID")


    def handle(self, c):
        s = self.shop
        if c == "1":
            s.user = s.customers[int(input("ID (1-Екатерина,2-Татьяна): "))]
        elif c == "2":
            for p in s.search():
                print(p)
        elif c == "3":
            for p in s.search(input("Поиск: ")):
                print(p)
        elif c == "4":
            for p in s.search(sort=input("Выберите сортировку: price/name: ")):
                print(p)
        elif c == "5":
            print("\n--- Корзина ---")
            if not s.cart.items:
                print("Корзина пуста.")
            else:
                total = 0
                for pid, q in s.cart.items.items():
                    p = s.products[pid]
                    cost = p.price * q
                    total += cost
                    print(f"[{pid}] {p.name} x{q} = {cost} руб.")
                    disc = s.discount(total)
                    print(f"Сумма: {total} | Скидка: {disc} | Итого: {total - disc}")
            act = input("1-добавить 2-изменить 3-удалить 0-назад: ")
            if act == "1":
                s.add_to_cart(int(input("ID товара: ")), int(input("Кол-во: ")))
                print("Добавлено.")
            elif act == "2":
                s.cart.set_qty(int(input("ID товара: ")), int(input("Новое кол-во: ")))
            elif act == "3":
                s.cart.remove(int(input("ID товара: ")))
        elif c == "6":
            o = s.checkout()
            print("Итого:", o.final)
        elif c == "7":
            for oid in (s.user.history if s.user else []):
                o = next((x for x in s.orders if x.order_id == oid), None)
                if o:
                    print(o.order_id, o.date, o.final)
        elif c == "0":
            raise SystemExit