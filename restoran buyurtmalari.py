from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List


class OrderStatus(str, Enum):
    NEW = "Yangi"
    PREPARING = "Tayyorlanmoqda"
    SERVED = "Yetkazildi"
    PAID = "To'landi"
    CANCELLED = "Bekor qilindi"


@dataclass
class MenuItem:
    item_id: int
    name: str
    price: float
    category: str
    available: bool = True


@dataclass
class OrderLine:
    item: MenuItem
    quantity: int

    @property
    def subtotal(self) -> float:
        return self.item.price * self.quantity


@dataclass
class Order:
    order_id: int
    table_number: int
    lines: List[OrderLine] = field(default_factory=list)
    status: OrderStatus = OrderStatus.NEW
    created_at: datetime = field(default_factory=datetime.now)

    def add_item(self, item: MenuItem, quantity: int = 1) -> None:
        if not item.available:
            raise ValueError(f"'{item.name}' hozircha mavjud emas.")
        if quantity <= 0:
            raise ValueError("Miqdor 0 dan katta bo'lishi kerak.")

        for line in self.lines:
            if line.item.item_id == item.item_id:
                line.quantity += quantity
                return
        self.lines.append(OrderLine(item=item, quantity=quantity))

    def total_amount(self) -> float:
        return sum(line.subtotal for line in self.lines)

    def set_status(self, new_status: OrderStatus) -> None:
        if self.status == OrderStatus.PAID and new_status != OrderStatus.PAID:
            raise ValueError("To'langan buyurtma holatini o'zgartirib bo'lmaydi.")
        self.status = new_status

    def print_receipt(self) -> str:
        lines_str = [
            f"=== CHEK | Buyurtma #{self.order_id} | Stol #{self.table_number} ===",
            f"Vaqt: {self.created_at.strftime('%Y-%m-%d %H:%M')}",
            f"Holat: {self.status.value}",
            "-" * 45,
        ]
        for line in self.lines:
            lines_str.append(
                f"{line.item.name:<22} x{line.quantity:<2} = {line.subtotal:,.0f} so'm"
            )
        lines_str.append("-" * 45)
        lines_str.append(f"JAMI: {self.total_amount():,.0f} so'm")
        return "\n".join(lines_str)


class RestaurantSystem:
    def __init__(self, name: str) -> None:
        self.name = name
        self.menu: Dict[int, MenuItem] = {}
        self.orders: Dict[int, Order] = {}
        self._next_order_id = 1

    def add_menu_item(self, item_id: int, name: str, price: float, category: str) -> None:
        self.menu[item_id] = MenuItem(item_id=item_id, name=name, price=price, category=category)

    def show_menu(self) -> None:
        print(f"\n--- {self.name} MENYUSI ---")
        for item in self.menu.values():
            status = "Mavjud" if item.available else "Tugagan"
            print(f"[{item.item_id}] {item.name} ({item.category}) - {item.price:,.0f} so'm [{status}]")

    def create_order(self, table_number: int) -> Order:
        order = Order(order_id=self._next_order_id, table_number=table_number)
        self.orders[order.order_id] = order
        self._next_order_id += 1
        return order

    def total_revenue(self) -> float:
        return sum(
            order.total_amount()
            for order in self.orders.values()
            if order.status == OrderStatus.PAID
        )


# --- Namuna ishga tushirish ---
if __name__ == "__main__":
    pos = RestaurantSystem("Baxtli Qozon")

    # Menyu to'ldirish
    pos.add_menu_item(1, "Osh (1 porsiya)", 32000, "Asosiy taom")
    pos.add_menu_item(2, "Lag'mon", 28000, "Asosiy taom")
    pos.add_menu_item(3, "Achchiq-chuchuk", 12000, "Salat")
    pos.add_menu_item(4, "Ko'k choy", 6000, "Ichimlik")

    pos.show_menu()

    # Buyurtma yaratish
    order1 = pos.create_order(table_number=5)
    order1.add_item(pos.menu[1], 2)
    order1.add_item(pos.menu[3], 1)
    order1.add_item(pos.menu[4], 2)

    order1.set_status(OrderStatus.PREPARING)
    order1.set_status(OrderStatus.SERVED)
    order1.set_status(OrderStatus.PAID)

    print("\n" + order1.print_receipt())
    print(f"\nUmumiy tushum: {pos.total_revenue():,.0f} so'm")