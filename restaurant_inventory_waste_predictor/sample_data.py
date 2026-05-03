from datetime import date, timedelta

from data_models import IngredientCategory
from inventory_manager import InventoryManager


def generate_sample_data(manager: InventoryManager):
    today = date.today()
    
    sample_ingredients = [
        {
            "name": "生菜",
            "category": IngredientCategory.VEGETABLES,
            "purchase_quantity": 20.0,
            "unit": "kg",
            "purchase_date": today - timedelta(days=2),
            "shelf_life_days": 5,
            "daily_consumption_rate": 3.0,
            "waste_quantity": 2.0,
            "remaining_stock": 11.0
        },
        {
            "name": "西红柿",
            "category": IngredientCategory.VEGETABLES,
            "purchase_quantity": 15.0,
            "unit": "kg",
            "purchase_date": today - timedelta(days=4),
            "shelf_life_days": 7,
            "daily_consumption_rate": 2.5,
            "waste_quantity": 0.5,
            "remaining_stock": 4.5
        },
        {
            "name": "黄瓜",
            "category": IngredientCategory.VEGETABLES,
            "purchase_quantity": 10.0,
            "unit": "kg",
            "purchase_date": today - timedelta(days=3),
            "shelf_life_days": 5,
            "daily_consumption_rate": 2.0,
            "waste_quantity": 1.0,
            "remaining_stock": 3.0
        },
        {
            "name": "西兰花",
            "category": IngredientCategory.VEGETABLES,
            "purchase_quantity": 5.0,
            "unit": "kg",
            "purchase_date": today - timedelta(days=6),
            "shelf_life_days": 7,
            "daily_consumption_rate": 0.8,
            "waste_quantity": 0.5,
            "remaining_stock": 1.0
        },
        {
            "name": "菠菜",
            "category": IngredientCategory.VEGETABLES,
            "purchase_quantity": 3.0,
            "unit": "kg",
            "purchase_date": today - timedelta(days=8),
            "shelf_life_days": 5,
            "daily_consumption_rate": 0.5,
            "waste_quantity": 2.0,
            "remaining_stock": 0.5
        },
        {
            "name": "猪肉",
            "category": IngredientCategory.MEAT,
            "purchase_quantity": 10.0,
            "unit": "kg",
            "purchase_date": today - timedelta(days=1),
            "shelf_life_days": 5,
            "daily_consumption_rate": 2.0,
            "waste_quantity": 0.0,
            "remaining_stock": 8.0
        },
        {
            "name": "牛肉",
            "category": IngredientCategory.MEAT,
            "purchase_quantity": 8.0,
            "unit": "kg",
            "purchase_date": today - timedelta(days=3),
            "shelf_life_days": 7,
            "daily_consumption_rate": 1.5,
            "waste_quantity": 0.5,
            "remaining_stock": 3.0
        },
        {
            "name": "鸡肉",
            "category": IngredientCategory.MEAT,
            "purchase_quantity": 12.0,
            "unit": "kg",
            "purchase_date": today - timedelta(days=2),
            "shelf_life_days": 5,
            "daily_consumption_rate": 3.0,
            "waste_quantity": 0.3,
            "remaining_stock": 5.7
        },
        {
            "name": "虾",
            "category": IngredientCategory.SEAFOOD,
            "purchase_quantity": 5.0,
            "unit": "kg",
            "purchase_date": today - timedelta(days=1),
            "shelf_life_days": 3,
            "daily_consumption_rate": 1.0,
            "waste_quantity": 0.0,
            "remaining_stock": 4.0
        },
        {
            "name": "三文鱼",
            "category": IngredientCategory.SEAFOOD,
            "purchase_quantity": 3.0,
            "unit": "kg",
            "purchase_date": today - timedelta(days=4),
            "shelf_life_days": 5,
            "daily_consumption_rate": 0.6,
            "waste_quantity": 0.8,
            "remaining_stock": 0.4
        },
        {
            "name": "鸡蛋",
            "category": IngredientCategory.DAIRY,
            "purchase_quantity": 60.0,
            "unit": "个",
            "purchase_date": today - timedelta(days=10),
            "shelf_life_days": 30,
            "daily_consumption_rate": 5.0,
            "waste_quantity": 2.0,
            "remaining_stock": 48.0
        },
        {
            "name": "牛奶",
            "category": IngredientCategory.DAIRY,
            "purchase_quantity": 20.0,
            "unit": "升",
            "purchase_date": today - timedelta(days=5),
            "shelf_life_days": 7,
            "daily_consumption_rate": 3.0,
            "waste_quantity": 1.0,
            "remaining_stock": 4.0
        },
        {
            "name": "大米",
            "category": IngredientCategory.GRAINS,
            "purchase_quantity": 50.0,
            "unit": "kg",
            "purchase_date": today - timedelta(days=20),
            "shelf_life_days": 180,
            "daily_consumption_rate": 5.0,
            "waste_quantity": 0.0,
            "remaining_stock": 35.0
        },
        {
            "name": "面粉",
            "category": IngredientCategory.GRAINS,
            "purchase_quantity": 30.0,
            "unit": "kg",
            "purchase_date": today - timedelta(days=15),
            "shelf_life_days": 180,
            "daily_consumption_rate": 3.0,
            "waste_quantity": 0.0,
            "remaining_stock": 20.0
        },
        {
            "name": "酱油",
            "category": IngredientCategory.CONDIMENTS,
            "purchase_quantity": 10.0,
            "unit": "升",
            "purchase_date": today - timedelta(days=30),
            "shelf_life_days": 365,
            "daily_consumption_rate": 0.5,
            "waste_quantity": 0.0,
            "remaining_stock": 8.5
        },
        {
            "name": "醋",
            "category": IngredientCategory.CONDIMENTS,
            "purchase_quantity": 5.0,
            "unit": "升",
            "purchase_date": today - timedelta(days=25),
            "shelf_life_days": 365,
            "daily_consumption_rate": 0.3,
            "waste_quantity": 0.0,
            "remaining_stock": 4.2
        },
        {
            "name": "冷冻水饺",
            "category": IngredientCategory.FROZEN,
            "purchase_quantity": 15.0,
            "unit": "kg",
            "purchase_date": today - timedelta(days=60),
            "shelf_life_days": 180,
            "daily_consumption_rate": 1.0,
            "waste_quantity": 0.0,
            "remaining_stock": 10.0
        },
        {
            "name": "冰淇淋",
            "category": IngredientCategory.FROZEN,
            "purchase_quantity": 8.0,
            "unit": "盒",
            "purchase_date": today - timedelta(days=45),
            "shelf_life_days": 90,
            "daily_consumption_rate": 0.5,
            "waste_quantity": 0.0,
            "remaining_stock": 6.0
        },
        {
            "name": "苹果",
            "category": IngredientCategory.FRUITS,
            "purchase_quantity": 10.0,
            "unit": "kg",
            "purchase_date": today - timedelta(days=10),
            "shelf_life_days": 14,
            "daily_consumption_rate": 0.8,
            "waste_quantity": 1.5,
            "remaining_stock": 3.0
        },
        {
            "name": "香蕉",
            "category": IngredientCategory.FRUITS,
            "purchase_quantity": 8.0,
            "unit": "kg",
            "purchase_date": today - timedelta(days=5),
            "shelf_life_days": 7,
            "daily_consumption_rate": 1.0,
            "waste_quantity": 0.5,
            "remaining_stock": 3.0
        }
    ]
    
    for ingredient in sample_ingredients:
        manager.add_item(
            name=ingredient["name"],
            category=ingredient["category"],
            purchase_quantity=ingredient["purchase_quantity"],
            unit=ingredient["unit"],
            purchase_date=ingredient["purchase_date"],
            shelf_life_days=ingredient["shelf_life_days"],
            daily_consumption_rate=ingredient["daily_consumption_rate"],
            waste_quantity=ingredient["waste_quantity"],
            remaining_stock=ingredient["remaining_stock"]
        )
    
    return len(sample_ingredients)


def get_sample_data_description() -> str:
    return """
示例数据包含以下场景：

1. **高损耗食材**：
   - 菠菜：损耗率67%（进货3kg，报损2kg）
   - 三文鱼：损耗率27%（进货3kg，报损0.8kg）
   - 苹果：损耗率15%（进货10kg，报损1.5kg）

2. **临期食材**（距离过期≤3天）：
   - 西兰花：还有1天过期
   - 牛奶：还有2天过期
   - 香蕉：还有2天过期

3. **过期食材**：
   - 菠菜：已经过期3天

4. **库存即将耗尽**：
   - 三文鱼：剩余0.4kg，预计可用0.7天
   - 西兰花：剩余1.0kg，预计可用1.2天
   - 香蕉：剩余3.0kg，预计可用3.0天

5. **正常库存**：
   - 大米、面粉、调味品等，库存充足，保质期长
"""
