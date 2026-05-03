from collections import defaultdict
from datetime import date, timedelta
from typing import Dict, List, Tuple

from data_models import InventoryItem, IngredientCategory
from inventory_manager import InventoryManager


class InventoryAnalytics:
    def __init__(self, manager: InventoryManager):
        self.manager = manager
    
    def get_overall_statistics(self) -> dict:
        items = self.manager.get_all_items()
        
        if not items:
            return {
                "total_items": 0,
                "total_purchase_value": 0,
                "total_waste_value": 0,
                "overall_waste_rate": 0.0,
                "expired_items_count": 0,
                "near_expiration_count": 0
            }
        
        total_purchase = sum(item.purchase_quantity for item in items)
        total_waste = sum(item.waste_quantity for item in items)
        expired_count = sum(1 for item in items if item.is_expired)
        near_expiration_count = sum(1 for item in items if item.is_near_expiration(3))
        
        overall_waste_rate = total_waste / total_purchase if total_purchase > 0 else 0.0
        
        return {
            "total_items": len(items),
            "total_purchase_quantity": round(total_purchase, 2),
            "total_waste_quantity": round(total_waste, 2),
            "overall_waste_rate": round(overall_waste_rate, 4),
            "expired_items_count": expired_count,
            "near_expiration_count": near_expiration_count
        }
    
    def get_category_statistics(self) -> Dict[str, dict]:
        items = self.manager.get_all_items()
        
        category_stats = defaultdict(lambda: {
            "items_count": 0,
            "total_purchase_quantity": 0.0,
            "total_waste_quantity": 0.0,
            "waste_rate": 0.0,
            "expired_count": 0,
            "near_expiration_count": 0
        })
        
        for item in items:
            category = item.category.value
            category_stats[category]["items_count"] += 1
            category_stats[category]["total_purchase_quantity"] += item.purchase_quantity
            category_stats[category]["total_waste_quantity"] += item.waste_quantity
            if item.is_expired:
                category_stats[category]["expired_count"] += 1
            if item.is_near_expiration(3):
                category_stats[category]["near_expiration_count"] += 1
        
        # Calculate waste rates
        for category, stats in category_stats.items():
            if stats["total_purchase_quantity"] > 0:
                stats["waste_rate"] = round(
                    stats["total_waste_quantity"] / stats["total_purchase_quantity"], 4
                )
            stats["total_purchase_quantity"] = round(stats["total_purchase_quantity"], 2)
            stats["total_waste_quantity"] = round(stats["total_waste_quantity"], 2)
        
        return dict(category_stats)
    
    def get_ingredient_statistics(self, name: str) -> dict:
        items = self.manager.get_items_by_name(name)
        
        if not items:
            return {
                "ingredient_name": name,
                "total_batches": 0,
                "total_purchased": 0.0,
                "total_wasted": 0.0,
                "total_remaining": 0.0,
                "overall_waste_rate": 0.0,
                "batches": []
            }
        
        total_purchased = sum(item.purchase_quantity for item in items)
        total_wasted = sum(item.waste_quantity for item in items)
        total_remaining = sum(item.remaining_stock for item in items)
        
        overall_waste_rate = total_wasted / total_purchased if total_purchased > 0 else 0.0
        
        batches = []
        for item in items:
            batches.append({
                "id": item.id,
                "purchase_date": item.purchase_date.strftime("%Y-%m-%d"),
                "quantity": item.purchase_quantity,
                "unit": item.unit,
                "expiration_date": item.expiration_date.strftime("%Y-%m-%d"),
                "days_until_expiration": item.days_until_expiration,
                "is_expired": item.is_expired,
                "is_near_expiration": item.is_near_expiration(3),
                "waste_rate": round(item.waste_rate, 4),
                "remaining_stock": item.remaining_stock
            })
        
        return {
            "ingredient_name": name,
            "total_batches": len(items),
            "total_purchased": round(total_purchased, 2),
            "total_wasted": round(total_wasted, 2),
            "total_remaining": round(total_remaining, 2),
            "overall_waste_rate": round(overall_waste_rate, 4),
            "batches": batches
        }
    
    def get_expired_items(self) -> List[dict]:
        items = self.manager.get_all_items()
        expired = [item for item in items if item.is_expired]
        return [item.to_dict() for item in expired]
    
    def get_near_expiration_items(self, threshold_days: int = 3) -> List[dict]:
        items = self.manager.get_all_items()
        near_expiration = [
            item for item in items 
            if not item.is_expired and item.is_near_expiration(threshold_days)
        ]
        return [item.to_dict() for item in near_expiration]
    
    def get_high_waste_items(self, threshold_rate: float = 0.1) -> List[dict]:
        items = self.manager.get_all_items()
        high_waste = [
            item for item in items 
            if item.waste_rate > threshold_rate
        ]
        return [item.to_dict() for item in high_waste]
    
    def get_abnormal_waste_items(self, 
                                  historical_waste_rate: float = 0.05,
                                  threshold_multiplier: float = 2.0) -> List[dict]:
        items = self.manager.get_all_items()
        
        if historical_waste_rate <= 0:
            historical_waste_rate = 0.05
        
        abnormal_waste = []
        for item in items:
            if item.waste_rate > historical_waste_rate * threshold_multiplier:
                item_dict = item.to_dict()
                item_dict["historical_comparison"] = {
                    "historical_rate": historical_waste_rate,
                    "current_rate": item.waste_rate,
                    "ratio": round(item.waste_rate / historical_waste_rate, 2)
                }
                abnormal_waste.append(item_dict)
        
        return abnormal_waste
    
    def get_waste_trend(self, days: int = 7) -> dict:
        today = date.today()
        trend_data = {
            "period": f"Last {days} days",
            "start_date": (today - timedelta(days=days)).strftime("%Y-%m-%d"),
            "end_date": today.strftime("%Y-%m-%d"),
            "daily_waste": []
        }
        
        items = self.manager.get_all_items()
        total_waste = sum(item.waste_quantity for item in items)
        total_purchase = sum(item.purchase_quantity for item in items)
        
        trend_data["total_waste_quantity"] = round(total_waste, 2)
        trend_data["total_purchase_quantity"] = round(total_purchase, 2)
        trend_data["overall_waste_rate"] = round(
            total_waste / total_purchase if total_purchase > 0 else 0.0, 4
        )
        
        return trend_data
