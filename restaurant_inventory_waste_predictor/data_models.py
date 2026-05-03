from dataclasses import dataclass
from datetime import date, timedelta
from enum import Enum
from typing import List, Optional


class IngredientCategory(str, Enum):
    VEGETABLES = "蔬菜"
    FRUITS = "水果"
    MEAT = "肉类"
    SEAFOOD = "海鲜"
    DAIRY = "乳制品"
    GRAINS = "谷物"
    CONDIMENTS = "调味品"
    FROZEN = "冷冻食品"
    OTHER = "其他"


@dataclass
class InventoryItem:
    id: str
    name: str
    category: IngredientCategory
    purchase_quantity: float
    unit: str
    purchase_date: date
    shelf_life_days: int
    daily_consumption_rate: float
    waste_quantity: float
    remaining_stock: float

    def __post_init__(self):
        if self.id is None or self.id == "":
            self.id = f"{self.name}_{self.purchase_date.strftime('%Y%m%d')}"

    @property
    def expiration_date(self) -> date:
        return self.purchase_date + timedelta(days=self.shelf_life_days)

    @property
    def days_until_expiration(self) -> int:
        today = date.today()
        return (self.expiration_date - today).days

    @property
    def is_expired(self) -> bool:
        return self.days_until_expiration < 0

    def is_near_expiration(self, threshold_days: int = 3) -> bool:
        return 0 <= self.days_until_expiration <= threshold_days

    @property
    def waste_rate(self) -> float:
        if self.purchase_quantity == 0:
            return 0.0
        return self.waste_quantity / self.purchase_quantity

    @property
    def estimated_stock_days(self) -> float:
        if self.daily_consumption_rate == 0:
            return float('inf')
        return self.remaining_stock / self.daily_consumption_rate

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "category": self.category.value,
            "purchase_quantity": self.purchase_quantity,
            "unit": self.unit,
            "purchase_date": self.purchase_date.strftime("%Y-%m-%d"),
            "shelf_life_days": self.shelf_life_days,
            "daily_consumption_rate": self.daily_consumption_rate,
            "waste_quantity": self.waste_quantity,
            "remaining_stock": self.remaining_stock,
            "expiration_date": self.expiration_date.strftime("%Y-%m-%d"),
            "days_until_expiration": self.days_until_expiration,
            "is_expired": self.is_expired,
            "is_near_expiration": self.is_near_expiration(),
            "waste_rate": round(self.waste_rate, 4),
            "estimated_stock_days": round(self.estimated_stock_days, 1)
        }
