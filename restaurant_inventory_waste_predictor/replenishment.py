from collections import defaultdict
from datetime import date
from typing import Dict, List, Optional

from data_models import InventoryItem, IngredientCategory
from inventory_manager import InventoryManager


class ReplenishmentAdvisor:
    def __init__(self, manager: InventoryManager):
        self.manager = manager
    
    def get_replenishment_suggestions(self, 
                                       safety_stock_days: int = 3,
                                       lead_time_days: int = 2) -> List[dict]:
        suggestions = []
        
        # Group items by name
        items_by_name = defaultdict(list)
        for item in self.manager.get_all_items():
            items_by_name[item.name].append(item)
        
        for name, items in items_by_name.items():
            total_remaining = sum(item.remaining_stock for item in items)
            avg_daily_consumption = sum(item.daily_consumption_rate for item in items) / len(items)
            avg_shelf_life = sum(item.shelf_life_days for item in items) / len(items)
            
            # Calculate stock days
            stock_days = total_remaining / avg_daily_consumption if avg_daily_consumption > 0 else float('inf')
            
            # Determine action
            action = "正常"
            suggested_quantity = 0
            urgency = "低"
            
            # Check for near expiration items
            near_expiration_items = [
                item for item in items 
                if not item.is_expired and item.is_near_expiration(3)
            ]
            expired_items = [item for item in items if item.is_expired]
            
            if stock_days <= safety_stock_days + lead_time_days:
                action = "需要补货"
                urgency = "高"
                
                # Calculate suggested quantity (3-7 days of consumption based on shelf life)
                optimal_days = min(7, max(3, avg_shelf_life // 2))
                suggested_quantity = avg_daily_consumption * optimal_days
            elif stock_days <= safety_stock_days + lead_time_days + 2:
                action = "即将需要补货"
                urgency = "中"
                optimal_days = min(7, max(3, avg_shelf_life // 2))
                suggested_quantity = avg_daily_consumption * optimal_days
            
            # Get unit from first item
            unit = items[0].unit if items else ""
            category = items[0].category.value if items else ""
            
            suggestion = {
                "ingredient_name": name,
                "category": category,
                "total_remaining_stock": round(total_remaining, 2),
                "unit": unit,
                "avg_daily_consumption": round(avg_daily_consumption, 2),
                "estimated_stock_days": round(stock_days, 1),
                "near_expiration_batches": len(near_expiration_items),
                "expired_batches": len(expired_items),
                "action": action,
                "urgency": urgency,
                "suggested_replenishment_quantity": round(suggested_quantity, 2) if suggested_quantity > 0 else None
            }
            
            suggestions.append(suggestion)
        
        # Sort by urgency (high first)
        urgency_order = {"高": 0, "中": 1, "低": 2}
        suggestions.sort(key=lambda x: (
            urgency_order[x["urgency"]], 
            x["estimated_stock_days"]
        ))
        
        return suggestions
    
    def get_urgent_replenishments(self) -> List[dict]:
        suggestions = self.get_replenishment_suggestions()
        return [s for s in suggestions if s["urgency"] == "高"]
    
    def get_stock_status_summary(self) -> dict:
        suggestions = self.get_replenishment_suggestions()
        
        urgent = [s for s in suggestions if s["urgency"] == "高"]
        medium = [s for s in suggestions if s["urgency"] == "中"]
        normal = [s for s in suggestions if s["urgency"] == "低"]
        
        return {
            "total_ingredients": len(suggestions),
            "urgent_replenishment": len(urgent),
            "medium_priority": len(medium),
            "normal_status": len(normal),
            "urgent_items": [
                {
                    "name": s["ingredient_name"],
                    "remaining": s["total_remaining_stock"],
                    "unit": s["unit"],
                    "days_left": s["estimated_stock_days"]
                }
                for s in urgent
            ]
        }
    
    def get_consumption_optimization_suggestions(self) -> List[dict]:
        suggestions = []
        
        # Group items by name
        items_by_name = defaultdict(list)
        for item in self.manager.get_all_items():
            items_by_name[item.name].append(item)
        
        for name, items in items_by_name.items():
            near_expiration_items = [
                item for item in items 
                if not item.is_expired and item.is_near_expiration(3)
            ]
            
            if near_expiration_items:
                total_near_expiration = sum(item.remaining_stock for item in near_expiration_items)
                avg_daily_consumption = sum(item.daily_consumption_rate for item in items) / len(items)
                
                # Can we consume this before expiration?
                days_needed = total_near_expiration / avg_daily_consumption if avg_daily_consumption > 0 else float('inf')
                min_days_left = min(item.days_until_expiration for item in near_expiration_items)
                
                risk = "低"
                action = "正常消耗"
                
                if days_needed > min_days_left:
                    risk = "高"
                    action = "建议促销或调整菜单"
                elif days_needed > min_days_left * 0.7:
                    risk = "中"
                    action = "建议加快消耗"
                
                suggestion = {
                    "ingredient_name": name,
                    "category": items[0].category.value,
                    "total_near_expiration_quantity": round(total_near_expiration, 2),
                    "unit": items[0].unit,
                    "min_days_until_expiration": min_days_left,
                    "estimated_days_to_consume": round(days_needed, 1),
                    "risk_level": risk,
                    "recommended_action": action
                }
                
                suggestions.append(suggestion)
        
        # Sort by risk level
        risk_order = {"高": 0, "中": 1, "低": 2}
        suggestions.sort(key=lambda x: risk_order[x["risk_level"]])
        
        return suggestions
