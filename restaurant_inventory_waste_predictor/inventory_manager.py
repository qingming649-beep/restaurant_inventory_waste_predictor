from datetime import date
from typing import Dict, List, Optional

from data_models import InventoryItem, IngredientCategory


class InventoryManager:
    def __init__(self):
        self.items: Dict[str, InventoryItem] = {}
        self.transaction_history: List[dict] = []

    def add_item(self, 
                 name: str, 
                 category: IngredientCategory, 
                 purchase_quantity: float, 
                 unit: str, 
                 purchase_date: date, 
                 shelf_life_days: int,
                 daily_consumption_rate: float,
                 waste_quantity: float = 0.0,
                 remaining_stock: Optional[float] = None) -> InventoryItem:
        
        if remaining_stock is None:
            remaining_stock = purchase_quantity - waste_quantity
        
        item_id = f"{name}_{purchase_date.strftime('%Y%m%d')}"
        
        # Check if item with same name and purchase date already exists
        if item_id in self.items:
            existing_item = self.items[item_id]
            # Update quantities
            existing_item.purchase_quantity += purchase_quantity
            existing_item.waste_quantity += waste_quantity
            existing_item.remaining_stock += remaining_stock
            # Update daily consumption rate (take average)
            existing_item.daily_consumption_rate = (
                existing_item.daily_consumption_rate + daily_consumption_rate
            ) / 2
            item = existing_item
        else:
            item = InventoryItem(
                id=item_id,
                name=name,
                category=category,
                purchase_quantity=purchase_quantity,
                unit=unit,
                purchase_date=purchase_date,
                shelf_life_days=shelf_life_days,
                daily_consumption_rate=daily_consumption_rate,
                waste_quantity=waste_quantity,
                remaining_stock=remaining_stock
            )
            self.items[item_id] = item
        
        # Record transaction
        self.transaction_history.append({
            "date": date.today().strftime("%Y-%m-%d"),
            "type": "add",
            "item_id": item_id,
            "item_name": name,
            "quantity": purchase_quantity,
            "unit": unit
        })
        
        return item

    def consume_item(self, item_id: str, quantity: float) -> bool:
        if item_id not in self.items:
            return False
        
        item = self.items[item_id]
        if item.remaining_stock < quantity:
            return False
        
        item.remaining_stock -= quantity
        
        # Record transaction
        self.transaction_history.append({
            "date": date.today().strftime("%Y-%m-%d"),
            "type": "consume",
            "item_id": item_id,
            "item_name": item.name,
            "quantity": quantity,
            "unit": item.unit
        })
        
        return True

    def record_waste(self, item_id: str, quantity: float, reason: str = "") -> bool:
        if item_id not in self.items:
            return False
        
        item = self.items[item_id]
        if item.remaining_stock < quantity:
            return False
        
        item.remaining_stock -= quantity
        item.waste_quantity += quantity
        
        # Record transaction
        self.transaction_history.append({
            "date": date.today().strftime("%Y-%m-%d"),
            "type": "waste",
            "item_id": item_id,
            "item_name": item.name,
            "quantity": quantity,
            "unit": item.unit,
            "reason": reason
        })
        
        return True

    def get_item(self, item_id: str) -> Optional[InventoryItem]:
        return self.items.get(item_id)

    def get_all_items(self) -> List[InventoryItem]:
        return list(self.items.values())

    def get_items_by_category(self, category: IngredientCategory) -> List[InventoryItem]:
        return [item for item in self.items.values() if item.category == category]

    def get_items_by_name(self, name: str) -> List[InventoryItem]:
        return [item for item in self.items.values() if item.name == name]

    def remove_item(self, item_id: str) -> bool:
        if item_id in self.items:
            del self.items[item_id]
            return True
        return False

    def get_transaction_history(self) -> List[dict]:
        return self.transaction_history

    def clear_all(self):
        self.items.clear()
        self.transaction_history.clear()
