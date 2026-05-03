#!/usr/bin/env python
"""
系统测试脚本 - 验证餐饮门店库存损耗分析工具的所有功能
"""

import sys
from datetime import date, timedelta

from analytics import InventoryAnalytics
from data_models import InventoryItem, IngredientCategory
from inventory_manager import InventoryManager
from replenishment import ReplenishmentAdvisor
from sample_data import generate_sample_data


def test_data_models():
    print("🔍 测试数据模型...")
    
    test_item = InventoryItem(
        id="test_tomato",
        name="测试西红柿",
        category=IngredientCategory.VEGETABLES,
        purchase_quantity=10.0,
        unit="kg",
        purchase_date=date.today() - timedelta(days=3),
        shelf_life_days=7,
        daily_consumption_rate=1.5,
        waste_quantity=1.0,
        remaining_stock=6.0
    )
    
    assert test_item.expiration_date == date.today() + timedelta(days=4), "保质期计算错误"
    assert test_item.days_until_expiration == 4, "剩余天数计算错误"
    assert test_item.waste_rate == 0.1, "损耗率计算错误"
    assert abs(test_item.estimated_stock_days - 4.0) < 0.01, "库存天数计算错误"
    
    assert not test_item.is_expired, "不应判定为过期"
    assert test_item.is_near_expiration(threshold_days=5), "应判定为临期"
    
    item_dict = test_item.to_dict()
    assert "name" in item_dict, "to_dict 应包含 name"
    assert "waste_rate" in item_dict, "to_dict 应包含 waste_rate"
    assert "days_until_expiration" in item_dict, "to_dict 应包含 days_until_expiration"
    
    print("   ✅ 数据模型测试通过")


def test_inventory_manager():
    print("🔍 测试库存管理...")
    
    manager = InventoryManager()
    
    # 测试添加食材
    item = manager.add_item(
        name="测试黄瓜",
        category=IngredientCategory.VEGETABLES,
        purchase_quantity=5.0,
        unit="kg",
        purchase_date=date.today(),
        shelf_life_days=5,
        daily_consumption_rate=1.0
    )
    
    assert len(manager.get_all_items()) == 1, "应只有1个食材"
    assert item.remaining_stock == 5.0, "初始剩余库存应等于进货量"
    
    # 测试消耗
    assert manager.consume_item(item.id, 2.0), "消耗操作应成功"
    assert item.remaining_stock == 3.0, "消耗后剩余库存应减少"
    
    # 测试报损
    assert manager.record_waste(item.id, 1.0, "变质"), "报损操作应成功"
    assert item.remaining_stock == 2.0, "报损后剩余库存应减少"
    assert item.waste_quantity == 1.0, "报损量应增加"
    
    # 测试查询
    assert manager.get_item(item.id) is not None, "应能查询到食材"
    assert len(manager.get_items_by_category(IngredientCategory.VEGETABLES)) == 1, "分类查询应返回1个"
    assert len(manager.get_items_by_name("测试黄瓜")) == 1, "名称查询应返回1个"
    
    # 测试删除
    assert manager.remove_item(item.id), "删除操作应成功"
    assert len(manager.get_all_items()) == 0, "删除后应为空"
    
    print("   ✅ 库存管理测试通过")


def test_analytics():
    print("🔍 测试统计分析...")
    
    manager = InventoryManager()
    generate_sample_data(manager)
    
    analytics = InventoryAnalytics(manager)
    
    # 测试整体统计
    overview = analytics.get_overall_statistics()
    assert overview["total_items"] > 0, "应有食材数据"
    assert "overall_waste_rate" in overview, "应包含整体损耗率"
    
    # 测试分类统计
    category_stats = analytics.get_category_statistics()
    assert len(category_stats) > 0, "应有分类数据"
    assert "蔬菜" in category_stats, "应包含蔬菜分类"
    
    # 测试食材详细统计
    ingredient_stats = analytics.get_ingredient_statistics("生菜")
    assert ingredient_stats["total_batches"] > 0, "应包含生菜批次"
    assert "overall_waste_rate" in ingredient_stats, "应包含整体损耗率"
    
    # 测试过期预警
    expired = analytics.get_expired_items()
    print(f"   ℹ️ 已过期食材数量: {len(expired)}")
    
    near_expiration = analytics.get_near_expiration_items(threshold_days=3)
    print(f"   ℹ️ 临期食材数量: {len(near_expiration)}")
    
    # 测试高损耗
    high_waste = analytics.get_high_waste_items(threshold_rate=0.1)
    print(f"   ℹ️ 高损耗食材数量: {len(high_waste)}")
    
    # 测试异常报损
    abnormal = analytics.get_abnormal_waste_items(historical_waste_rate=0.05, threshold_multiplier=2.0)
    print(f"   ℹ️ 异常报损食材数量: {len(abnormal)}")
    
    print("   ✅ 统计分析测试通过")


def test_replenishment():
    print("🔍 测试补货建议...")
    
    manager = InventoryManager()
    generate_sample_data(manager)
    
    advisor = ReplenishmentAdvisor(manager)
    
    # 测试补货建议
    suggestions = advisor.get_replenishment_suggestions()
    assert len(suggestions) > 0, "应有补货建议"
    print(f"   ℹ️ 补货建议数量: {len(suggestions)}")
    
    # 测试紧急补货
    urgent = advisor.get_urgent_replenishments()
    print(f"   ℹ️ 紧急补货数量: {len(urgent)}")
    
    # 测试库存状态摘要
    summary = advisor.get_stock_status_summary()
    assert "total_ingredients" in summary, "应包含总食材数"
    assert "urgent_replenishment" in summary, "应包含紧急补货数"
    print(f"   ℹ️ 库存状态: 总食材 {summary['total_ingredients']}, 紧急补货 {summary['urgent_replenishment']}")
    
    # 测试消耗优化建议
    optimization = advisor.get_consumption_optimization_suggestions()
    print(f"   ℹ️ 消耗优化建议数量: {len(optimization)}")
    
    print("   ✅ 补货建议测试通过")


def test_sample_data():
    print("🔍 测试示例数据...")
    
    manager = InventoryManager()
    count = generate_sample_data(manager)
    
    print(f"   ℹ️ 加载了 {count} 条示例数据")
    assert count == 20, "应加载20条示例数据"
    
    items = manager.get_all_items()
    assert len(items) == 20, "应有20个食材批次"
    
    # 验证特定食材存在
    ingredient_names = [item.name for item in items]
    expected_ingredients = ["生菜", "西红柿", "黄瓜", "西兰花", "菠菜", "猪肉", "牛肉", "鸡肉", 
                            "虾", "三文鱼", "鸡蛋", "牛奶", "大米", "面粉", "酱油", "醋", 
                            "冷冻水饺", "冰淇淋", "苹果", "香蕉"]
    
    for expected in expected_ingredients:
        assert expected in ingredient_names, f"应包含食材: {expected}"
    
    print("   ✅ 示例数据测试通过")


def main():
    print("=" * 60)
    print("  🧪 餐饮门店库存损耗分析工具 - 系统测试")
    print("=" * 60)
    print(f"\n📅 当前日期: {date.today().strftime('%Y-%m-%d')}")
    print("\n" + "-" * 60 + "\n")
    
    tests = [
        ("数据模型", test_data_models),
        ("库存管理", test_inventory_manager),
        ("示例数据", test_sample_data),
        ("统计分析", test_analytics),
        ("补货建议", test_replenishment),
    ]
    
    passed = 0
    failed = 0
    
    for name, test_func in tests:
        try:
            test_func()
            passed += 1
        except Exception as e:
            print(f"   ❌ 测试失败: {e}")
            import traceback
            traceback.print_exc()
            failed += 1
        print()
    
    print("-" * 60)
    print(f"\n📊 测试结果:")
    print(f"   ✅ 通过: {passed}")
    print(f"   ❌ 失败: {failed}")
    print(f"   📋 总计: {passed + failed}")
    
    if failed == 0:
        print("\n🎉 所有测试通过！系统运行正常。")
        print("\n💡 提示: 运行 `python main.py` 启动交互式菜单")
    else:
        print(f"\n⚠️ 有 {failed} 个测试失败，请检查代码。")
    
    return failed == 0


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
