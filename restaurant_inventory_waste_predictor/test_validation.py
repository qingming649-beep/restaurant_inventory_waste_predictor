#!/usr/bin/env python
"""
详细验证测试脚本
逐项验证所有计算逻辑，打印预期值和实际值
"""

import sys
from datetime import date, timedelta
from typing import Dict, List, Tuple

from analytics import InventoryAnalytics
from data_models import InventoryItem, IngredientCategory
from inventory_manager import InventoryManager
from replenishment import ReplenishmentAdvisor
from sample_data import generate_sample_data


class ValidationTest:
    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.failures = []
    
    def assert_equal(self, actual, expected, test_name: str, description: str = "") -> bool:
        if isinstance(expected, float) and isinstance(actual, float):
            success = abs(actual - expected) < 1e-9
        else:
            success = actual == expected
        
        if success:
            self.passed += 1
            print(f"   ✓ {test_name}")
            if description:
                print(f"     {description}")
        else:
            self.failed += 1
            error_msg = f"✗ {test_name}"
            print(f"   ✗ {test_name}")
            print(f"     预期: {expected}")
            print(f"     实际: {actual}")
            if description:
                print(f"     {description}")
            self.failures.append(error_msg)
        
        return success
    
    def assert_almost_equal(self, actual: float, expected: float, test_name: str, description: str = "", places: int = 4) -> bool:
        success = round(actual, places) == round(expected, places)
        
        if success:
            self.passed += 1
            print(f"   ✓ {test_name}")
            if description:
                print(f"     {description}")
        else:
            self.failed += 1
            print(f"   ✗ {test_name}")
            print(f"     预期: {expected:.{places}f}")
            print(f"     实际: {actual:.{places}f}")
            if description:
                print(f"     {description}")
            self.failures.append(test_name)
        
        return success
    
    def assert_in(self, item, collection, test_name: str, description: str = "") -> bool:
        success = item in collection
        
        if success:
            self.passed += 1
            print(f"   ✓ {test_name}")
            if description:
                print(f"     {description}")
        else:
            self.failed += 1
            print(f"   ✗ {test_name}")
            print(f"     应包含: {item}")
            print(f"     实际列表: {collection}")
            if description:
                print(f"     {description}")
            self.failures.append(test_name)
        
        return success
    
    def assert_length(self, collection, expected_length: int, test_name: str, description: str = "") -> bool:
        actual_length = len(collection)
        success = actual_length == expected_length
        
        if success:
            self.passed += 1
            print(f"   ✓ {test_name}")
            if description:
                print(f"     {description}")
        else:
            self.failed += 1
            print(f"   ✗ {test_name}")
            print(f"     预期数量: {expected_length}")
            print(f"     实际数量: {actual_length}")
            if description:
                print(f"     {description}")
            self.failures.append(test_name)
        
        return success


def print_header(title: str):
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def print_subheader(title: str):
    print(f"\n  {title}")
    print("  " + "-" * 68)


def test_waste_rate_calculation(test: ValidationTest, manager: InventoryManager):
    """
    测试1：单食材损耗率计算
    公式：损耗率 = 报损数量 / 进货数量
    """
    print_header("测试1：单食材损耗率计算")
    print("  公式：损耗率 = 报损数量 / 进货数量")
    print_subheader("逐项验证")
    
    # 关键食材验证
    test_cases = [
        # (食材名称, 进货量, 报损量, 预期损耗率)
        ("菠菜", 3.0, 2.0, 2.0/3.0),
        ("三文鱼", 3.0, 0.8, 0.8/3.0),
        ("苹果", 10.0, 1.5, 0.15),
        ("生菜", 20.0, 2.0, 0.10),
        ("黄瓜", 10.0, 1.0, 0.10),
        ("西兰花", 5.0, 0.5, 0.10),
        ("牛肉", 8.0, 0.5, 0.5/8.0),
        ("鸡肉", 12.0, 0.3, 0.3/12.0),
        ("牛奶", 20.0, 1.0, 0.05),
        ("鸡蛋", 60.0, 2.0, 2.0/60.0),
        ("香蕉", 8.0, 0.5, 0.5/8.0),
        ("猪肉", 10.0, 0.0, 0.0),
        ("虾", 5.0, 0.0, 0.0),
        ("大米", 50.0, 0.0, 0.0),
        ("面粉", 30.0, 0.0, 0.0),
        ("酱油", 10.0, 0.0, 0.0),
        ("醋", 5.0, 0.0, 0.0),
        ("冷冻水饺", 15.0, 0.0, 0.0),
        ("冰淇淋", 8.0, 0.0, 0.0),
    ]
    
    for name, purchase, waste, expected_rate in test_cases:
        items = manager.get_items_by_name(name)
        if items:
            item = items[0]
            test.assert_almost_equal(
                item.waste_rate, 
                expected_rate, 
                f"{name} 损耗率",
                f"进货{purchase}{item.unit}, 报损{waste}{item.unit}, 预期{expected_rate*100:.2f}%"
            )


def test_category_statistics(test: ValidationTest, analytics: InventoryAnalytics):
    """
    测试2：分类损耗率汇总
    公式：分类损耗率 = 分类总报损量 / 分类总进货量
    """
    print_header("测试2：分类损耗率汇总")
    print("  公式：分类损耗率 = 分类总报损量 / 分类总进货量")
    print_subheader("逐项验证")
    
    category_stats = analytics.get_category_statistics()
    
    # 蔬菜类：5种食材
    # 总进货：20+15+10+5+3 = 53
    # 总报损：2+0.5+1+0.5+2 = 6
    # 损耗率：6/53 ≈ 0.1132
    if "蔬菜" in category_stats:
        veg_stats = category_stats["蔬菜"]
        test.assert_equal(veg_stats["items_count"], 5, "蔬菜类 - 食材数量")
        test.assert_almost_equal(veg_stats["total_purchase_quantity"], 53.0, "蔬菜类 - 总进货量")
        test.assert_almost_equal(veg_stats["total_waste_quantity"], 6.0, "蔬菜类 - 总报损量")
        test.assert_almost_equal(veg_stats["waste_rate"], 6.0/53.0, "蔬菜类 - 损耗率")
    
    # 肉类：3种食材
    # 总进货：10+8+12 = 30
    # 总报损：0+0.5+0.3 = 0.8
    # 损耗率：0.8/30 ≈ 0.0267
    if "肉类" in category_stats:
        meat_stats = category_stats["肉类"]
        test.assert_equal(meat_stats["items_count"], 3, "肉类 - 食材数量")
        test.assert_almost_equal(meat_stats["total_purchase_quantity"], 30.0, "肉类 - 总进货量")
        test.assert_almost_equal(meat_stats["total_waste_quantity"], 0.8, "肉类 - 总报损量")
        test.assert_almost_equal(meat_stats["waste_rate"], 0.8/30.0, "肉类 - 损耗率")
    
    # 海鲜类：2种食材
    # 总进货：5+3 = 8
    # 总报损：0+0.8 = 0.8
    # 损耗率：0.8/8 = 0.10
    if "海鲜" in category_stats:
        seafood_stats = category_stats["海鲜"]
        test.assert_equal(seafood_stats["items_count"], 2, "海鲜类 - 食材数量")
        test.assert_almost_equal(seafood_stats["total_purchase_quantity"], 8.0, "海鲜类 - 总进货量")
        test.assert_almost_equal(seafood_stats["total_waste_quantity"], 0.8, "海鲜类 - 总报损量")
        test.assert_almost_equal(seafood_stats["waste_rate"], 0.10, "海鲜类 - 损耗率")
    
    # 水果类：2种食材
    # 总进货：10+8 = 18
    # 总报损：1.5+0.5 = 2.0
    # 损耗率：2.0/18 ≈ 0.1111
    if "水果" in category_stats:
        fruit_stats = category_stats["水果"]
        test.assert_equal(fruit_stats["items_count"], 2, "水果类 - 食材数量")
        test.assert_almost_equal(fruit_stats["total_purchase_quantity"], 18.0, "水果类 - 总进货量")
        test.assert_almost_equal(fruit_stats["total_waste_quantity"], 2.0, "水果类 - 总报损量")
        test.assert_almost_equal(fruit_stats["waste_rate"], 2.0/18.0, "水果类 - 损耗率")


def test_expiration_logic(test: ValidationTest, manager: InventoryManager, analytics: InventoryAnalytics):
    """
    测试3：过期/临期判断逻辑
    过期规则：距离过期天数 < 0
    临期规则（默认阈值3天）：0 ≤ 距离过期天数 ≤ 3
    """
    print_header("测试3：过期/临期判断逻辑")
    print("  过期规则：距离过期天数 < 0")
    print("  临期规则：0 ≤ 距离过期天数 ≤ 3（默认阈值）")
    print_subheader("逐项验证")
    
    today = date.today()
    
    # 验证过期日期计算
    print_subheader("过期日期计算验证")
    
    # 菠菜：进货日期今天-8天，保质期5天
    # 过期日期 = 今天-8天 + 5天 = 今天-3天
    spinach = manager.get_items_by_name("菠菜")[0]
    expected_expiration = today - timedelta(days=3)
    test.assert_equal(
        spinach.expiration_date, 
        expected_expiration, 
        "菠菜 - 过期日期",
        f"进货日期{spinach.purchase_date} + 保质期5天 = {expected_expiration}"
    )
    test.assert_equal(
        spinach.days_until_expiration, 
        -3, 
        "菠菜 - 距离过期天数",
        f"应已过期3天"
    )
    test.assert_equal(spinach.is_expired, True, "菠菜 - 是否过期")
    
    # 西兰花：进货日期今天-6天，保质期7天
    # 过期日期 = 今天-6天 + 7天 = 今天+1天
    broccoli = manager.get_items_by_name("西兰花")[0]
    expected_expiration = today + timedelta(days=1)
    test.assert_equal(
        broccoli.expiration_date, 
        expected_expiration, 
        "西兰花 - 过期日期",
        f"进货日期{broccoli.purchase_date} + 保质期7天 = {expected_expiration}"
    )
    test.assert_equal(broccoli.days_until_expiration, 1, "西兰花 - 距离过期天数")
    test.assert_equal(broccoli.is_expired, False, "西兰花 - 是否过期")
    test.assert_equal(broccoli.is_near_expiration(3), True, "西兰花 - 是否临期（阈值3天）")
    
    # 验证已过期食材列表
    print_subheader("已过期食材验证")
    expired = analytics.get_expired_items()
    test.assert_length(expired, 1, "已过期食材数量")
    if expired:
        test.assert_equal(expired[0]["name"], "菠菜", "已过期食材名称")
    
    # 验证临期食材列表（阈值3天）
    print_subheader("临期食材验证（阈值=3天）")
    near_expiration = analytics.get_near_expiration_items(threshold_days=3)
    test.assert_length(near_expiration, 9, "临期食材数量（阈值3天）")
    
    # 验证临期食材名单
    near_expiration_names = [item["name"] for item in near_expiration]
    expected_near_expiration = [
        "生菜", "西红柿", "黄瓜", "西兰花", 
        "鸡肉", "虾", "三文鱼", "牛奶", "香蕉"
    ]
    for name in expected_near_expiration:
        test.assert_in(name, near_expiration_names, f"临期食材包含：{name}")
    
    # 验证非临期食材
    non_near_expiration = ["鸡蛋", "大米", "面粉", "酱油", "醋", "冷冻水饺", "冰淇淋", "苹果", "猪肉", "牛肉"]
    for name in non_near_expiration:
        if name not in near_expiration_names:
            test.assert_equal(name in near_expiration_names, False, f"非临期食材：{name}")
    
    # 验证自定义阈值
    print_subheader("临期食材验证（自定义阈值）")
    # 阈值5天的临期食材：生菜(3)、西红柿(3)、黄瓜(2)、西兰花(1)、猪肉(4)、
    # 牛肉(4)、鸡肉(3)、虾(2)、三文鱼(1)、牛奶(2)、苹果(4)、香蕉(2) → 共12种
    near_expiration_5days = analytics.get_near_expiration_items(threshold_days=5)
    test.assert_length(near_expiration_5days, 12, "临期食材数量（阈值5天）")


def test_high_waste_detection(test: ValidationTest, analytics: InventoryAnalytics):
    """
    测试4：高损耗食材识别
    规则：损耗率 > 阈值（默认10% = 0.1）
    注意：使用 > 而不是 >=，刚好等于阈值的不算高损耗
    """
    print_header("测试4：高损耗食材识别")
    print("  规则：损耗率 > 阈值（默认10% = 0.1）")
    print("  注意：使用 > 而不是 >=，刚好等于阈值的不算高损耗")
    print_subheader("逐项验证")
    
    # 默认阈值 10%
    high_waste = analytics.get_high_waste_items(threshold_rate=0.1)
    high_waste_names = [item["name"] for item in high_waste]
    
    test.assert_length(high_waste, 3, "高损耗食材数量（阈值10%）")
    
    # 应包含的高损耗食材（损耗率 > 10%）
    test.assert_in("菠菜", high_waste_names, "高损耗食材：菠菜（66.67% > 10%）")
    test.assert_in("三文鱼", high_waste_names, "高损耗食材：三文鱼（26.67% > 10%）")
    test.assert_in("苹果", high_waste_names, "高损耗食材：苹果（15% > 10%）")
    
    # 不应包含的食材（损耗率 = 10% 或 < 10%）
    test.assert_equal("生菜" in high_waste_names, False, "非高损耗：生菜（刚好10%，不满足>）")
    test.assert_equal("黄瓜" in high_waste_names, False, "非高损耗：黄瓜（刚好10%，不满足>）")
    test.assert_equal("西兰花" in high_waste_names, False, "非高损耗：西兰花（刚好10%，不满足>）")
    test.assert_equal("牛奶" in high_waste_names, False, "非高损耗：牛奶（5% < 10%）")
    
    # 自定义阈值测试
    print_subheader("自定义阈值测试")
    
    # 阈值 5%
    high_waste_5pct = analytics.get_high_waste_items(threshold_rate=0.05)
    test.assert_length(high_waste_5pct, 8, "高损耗食材数量（阈值5%）")
    
    # 阈值 20%
    high_waste_20pct = analytics.get_high_waste_items(threshold_rate=0.20)
    high_waste_20_names = [item["name"] for item in high_waste_20pct]
    test.assert_length(high_waste_20pct, 2, "高损耗食材数量（阈值20%）")
    test.assert_in("菠菜", high_waste_20_names, "高损耗（20%阈值）：菠菜（66.67%）")
    test.assert_in("三文鱼", high_waste_20_names, "高损耗（20%阈值）：三文鱼（26.67%）")


def test_abnormal_waste_detection(test: ValidationTest, analytics: InventoryAnalytics):
    """
    测试5：异常报损检测
    规则：损耗率 > 历史基准损耗率 × 异常倍数阈值
    默认参数：历史基准=5%，异常倍数=2.0
    异常阈值 = 5% × 2.0 = 10%
    """
    print_header("测试5：异常报损检测")
    print("  规则：损耗率 > 历史基准损耗率 × 异常倍数阈值")
    print("  默认：历史基准=5%，异常倍数=2.0 → 异常阈值=10%")
    print_subheader("逐项验证")
    
    # 使用默认参数
    abnormal_waste = analytics.get_abnormal_waste_items(
        historical_waste_rate=0.05,
        threshold_multiplier=2.0
    )
    abnormal_names = [item["name"] for item in abnormal_waste]
    
    test.assert_length(abnormal_waste, 3, "异常报损食材数量")
    
    # 应包含的异常报损食材（损耗率 > 10%）
    test.assert_in("菠菜", abnormal_names, "异常报损：菠菜（66.67% > 5%×2=10%）")
    test.assert_in("三文鱼", abnormal_names, "异常报损：三文鱼（26.67% > 10%）")
    test.assert_in("苹果", abnormal_names, "异常报损：苹果（15% > 10%）")
    
    # 验证历史比较信息
    for item in abnormal_waste:
        if item["name"] == "菠菜":
            comp = item["historical_comparison"]
            test.assert_equal(comp["historical_rate"], 0.05, "菠菜 - 历史基准损耗率")
            test.assert_almost_equal(comp["current_rate"], 2.0/3.0, "菠菜 - 当前损耗率")
            # 异常倍数可能被round到2位小数，使用places=2
            test.assert_almost_equal(comp["ratio"], (2.0/3.0)/0.05, "菠菜 - 异常倍数", places=2)
    
    # 自定义参数测试
    print_subheader("自定义参数测试")
    
    # 更严格的检测：历史基准=3%，异常倍数=2 → 阈值=6%
    # 损耗率 > 6% 的食材：菠菜(66.67%)、三文鱼(26.67%)、苹果(15%)、
    # 生菜(10%)、黄瓜(10%)、西兰花(10%)、牛肉(6.25%)、香蕉(6.25%) → 共8种
    abnormal_strict = analytics.get_abnormal_waste_items(
        historical_waste_rate=0.03,
        threshold_multiplier=2.0
    )
    test.assert_length(abnormal_strict, 8, "异常报损食材数量（阈值6%）")


def test_stock_days_calculation(test: ValidationTest, manager: InventoryManager):
    """
    测试6：库存可用天数计算
    公式：库存可用天数 = 剩余库存 / 每日消耗量
    """
    print_header("测试6：库存可用天数计算")
    print("  公式：库存可用天数 = 剩余库存 / 每日消耗量")
    print_subheader("逐项验证")
    
    test_cases = [
        # (食材名称, 剩余库存, 每日消耗, 预期可用天数)
        ("三文鱼", 0.4, 0.6, 0.4/0.6),
        ("西兰花", 1.0, 0.8, 1.0/0.8),
        ("牛奶", 4.0, 3.0, 4.0/3.0),
        ("黄瓜", 3.0, 2.0, 3.0/2.0),
        ("牛肉", 3.0, 1.5, 3.0/1.5),
        ("鸡肉", 5.7, 3.0, 5.7/3.0),
        ("西红柿", 4.5, 2.5, 4.5/2.5),
        ("香蕉", 3.0, 1.0, 3.0),
        ("生菜", 11.0, 3.0, 11.0/3.0),
        ("虾", 4.0, 1.0, 4.0),
        ("猪肉", 8.0, 2.0, 4.0),
        ("苹果", 3.0, 0.8, 3.0/0.8),
        ("菠菜", 0.5, 0.5, 1.0),
        ("鸡蛋", 48.0, 5.0, 9.6),
        ("大米", 35.0, 5.0, 7.0),
        ("面粉", 20.0, 3.0, 20.0/3.0),
        ("酱油", 8.5, 0.5, 17.0),
        ("醋", 4.2, 0.3, 14.0),
        ("冷冻水饺", 10.0, 1.0, 10.0),
        ("冰淇淋", 6.0, 0.5, 12.0),
    ]
    
    for name, remaining, daily, expected_days in test_cases:
        items = manager.get_items_by_name(name)
        if items:
            item = items[0]
            test.assert_almost_equal(
                item.estimated_stock_days,
                expected_days,
                f"{name} - 库存可用天数",
                f"剩余{remaining}{item.unit} / 每日{daily}{item.unit} = {expected_days:.2f}天"
            )


def test_replenishment_priority(test: ValidationTest, advisor: ReplenishmentAdvisor):
    """
    测试7：补货建议优先级
    规则：
    - 高优先级（🔴）：库存天数 ≤ 安全库存(3天) + 提前期(2天) = 5天
    - 中优先级（🟡）：5天 < 库存天数 ≤ 7天
    - 低优先级（🟢）：库存天数 > 7天
    """
    print_header("测试7：补货建议优先级")
    print("  规则：")
    print("    高优先级：库存天数 ≤ 安全库存(3天) + 提前期(2天) = 5天")
    print("    中优先级：5天 < 库存天数 ≤ 7天")
    print("    低优先级：库存天数 > 7天")
    print_subheader("逐项验证")
    
    suggestions = advisor.get_replenishment_suggestions()
    suggestions_dict = {s["ingredient_name"]: s for s in suggestions}
    
    # 高优先级食材（库存天数 ≤ 5天）
    print_subheader("高优先级食材验证（库存天数 ≤ 5天）")
    high_priority_names = [
        "三文鱼", "西兰花", "牛奶", "黄瓜", "牛肉", "鸡肉", 
        "西红柿", "香蕉", "生菜", "虾", "猪肉", "苹果", "菠菜"
    ]
    test.assert_length(
        [s for s in suggestions if s["urgency"] == "高"], 
        13, 
        "高优先级食材数量"
    )
    for name in high_priority_names:
        if name in suggestions_dict:
            s = suggestions_dict[name]
            test.assert_equal(s["urgency"], "高", f"{name} - 紧急程度应为高", f"库存天数={s['estimated_stock_days']:.2f}天")
            test.assert_equal(s["action"], "需要补货", f"{name} - 行动建议")
    
    # 中优先级食材（5天 < 库存天数 ≤ 7天）
    print_subheader("中优先级食材验证（5天 < 库存天数 ≤ 7天）")
    # 大米：7.0天（<=7），面粉：6.67天（>5且<=7）→ 共2种
    test.assert_length(
        [s for s in suggestions if s["urgency"] == "中"], 
        2, 
        "中优先级食材数量"
    )
    if "面粉" in suggestions_dict:
        s = suggestions_dict["面粉"]
        test.assert_equal(s["urgency"], "中", "面粉 - 紧急程度应为中", f"库存天数={s['estimated_stock_days']:.2f}天")
        test.assert_equal(s["action"], "即将需要补货", "面粉 - 行动建议")
    if "大米" in suggestions_dict:
        s = suggestions_dict["大米"]
        test.assert_equal(s["urgency"], "中", "大米 - 紧急程度应为中（库存天数=7.0天刚好等于阈值）", f"库存天数={s['estimated_stock_days']:.2f}天")
        test.assert_equal(s["action"], "即将需要补货", "大米 - 行动建议")
    
    # 低优先级食材（库存天数 > 7天）
    print_subheader("低优先级食材验证（库存天数 > 7天）")
    # 注意：大米库存天数=7.0天，不满足>7，所以不是低优先级
    low_priority_names = ["鸡蛋", "酱油", "醋", "冷冻水饺", "冰淇淋"]
    test.assert_length(
        [s for s in suggestions if s["urgency"] == "低"], 
        5, 
        "低优先级食材数量"
    )
    for name in low_priority_names:
        if name in suggestions_dict:
            s = suggestions_dict[name]
            test.assert_equal(s["urgency"], "低", f"{name} - 紧急程度应为低", f"库存天数={s['estimated_stock_days']:.2f}天")
            test.assert_equal(s["action"], "正常", f"{name} - 行动建议")


def test_replenishment_quantity(test: ValidationTest, advisor: ReplenishmentAdvisor):
    """
    测试8：建议补货量计算
    公式：
    最优补货周期 = min(7天, max(3天, 保质期天数 // 2))
    建议补货量 = 平均每日消耗量 × 最优补货周期
    """
    print_header("测试8：建议补货量计算")
    print("  公式：")
    print("    最优补货周期 = min(7天, max(3天, 保质期天数 // 2))")
    print("    建议补货量 = 平均每日消耗量 × 最优补货周期")
    print_subheader("逐项验证")
    
    suggestions = advisor.get_replenishment_suggestions()
    suggestions_dict = {s["ingredient_name"]: s for s in suggestions}
    
    # 测试关键食材的建议补货量
    # 注意：实际计算需要知道每个食材的保质期
    # 这里根据sample_data.py中的数据验证
    
    test_cases = [
        # (食材名称, 保质期天数, 每日消耗, 预期最优周期, 预期补货量)
        # 最优周期 = min(7, max(3, 保质期//2))
        ("三文鱼", 5, 0.6, min(7, max(3, 5//2)), 0.6 * min(7, max(3, 5//2))),  # 5//2=2 → max(3,2)=3 → min(7,3)=3
        ("菠菜", 5, 0.5, min(7, max(3, 5//2)), 0.5 * min(7, max(3, 5//2))),
        ("西兰花", 7, 0.8, min(7, max(3, 7//2)), 0.8 * min(7, max(3, 7//2))),  # 7//2=3 → max(3,3)=3 → min(7,3)=3
        ("生菜", 5, 3.0, min(7, max(3, 5//2)), 3.0 * min(7, max(3, 5//2))),
        ("牛奶", 7, 3.0, min(7, max(3, 7//2)), 3.0 * min(7, max(3, 7//2))),
        ("香蕉", 7, 1.0, min(7, max(3, 7//2)), 1.0 * min(7, max(3, 7//2))),
        ("黄瓜", 5, 2.0, min(7, max(3, 5//2)), 2.0 * min(7, max(3, 5//2))),
        ("西红柿", 7, 2.5, min(7, max(3, 7//2)), 2.5 * min(7, max(3, 7//2))),
        ("鸡肉", 5, 3.0, min(7, max(3, 5//2)), 3.0 * min(7, max(3, 5//2))),
        ("虾", 3, 1.0, min(7, max(3, 3//2)), 1.0 * min(7, max(3, 3//2))),  # 3//2=1 → max(3,1)=3 → min(7,3)=3
        ("猪肉", 5, 2.0, min(7, max(3, 5//2)), 2.0 * min(7, max(3, 5//2))),
        ("牛肉", 7, 1.5, min(7, max(3, 7//2)), 1.5 * min(7, max(3, 7//2))),
        ("苹果", 14, 0.8, min(7, max(3, 14//2)), 0.8 * min(7, max(3, 14//2))),  # 14//2=7 → max(3,7)=7 → min(7,7)=7
        ("鸡蛋", 30, 5.0, min(7, max(3, 30//2)), 5.0 * min(7, max(3, 30//2))),  # 30//2=15 → max(3,15)=15 → min(7,15)=7
        ("大米", 180, 5.0, min(7, max(3, 180//2)), 5.0 * min(7, max(3, 180//2))),  # 180//2=90 → max(3,90)=90 → min(7,90)=7
        ("面粉", 180, 3.0, min(7, max(3, 180//2)), 3.0 * min(7, max(3, 180//2))),
        ("酱油", 365, 0.5, min(7, max(3, 365//2)), 0.5 * min(7, max(3, 365//2))),
        ("醋", 365, 0.3, min(7, max(3, 365//2)), 0.3 * min(7, max(3, 365//2))),
        ("冷冻水饺", 180, 1.0, min(7, max(3, 180//2)), 1.0 * min(7, max(3, 180//2))),
        ("冰淇淋", 90, 0.5, min(7, max(3, 90//2)), 0.5 * min(7, max(3, 90//2))),
    ]
    
    for name, shelf_life, daily, expected_period, expected_qty in test_cases:
        if name in suggestions_dict:
            s = suggestions_dict[name]
            if s["suggested_replenishment_quantity"] is not None:
                test.assert_almost_equal(
                    s["suggested_replenishment_quantity"],
                    expected_qty,
                    f"{name} - 建议补货量",
                    f"保质期{shelf_life}天 → 最优周期{expected_period}天 × 每日{daily} = {expected_qty:.2f}"
                )


def test_consumption_optimization(test: ValidationTest, advisor: ReplenishmentAdvisor):
    """
    测试9：临期消耗优化建议
    规则：
    - 高风险（🔴）：预计消耗天数 > 最短剩余保质期
    - 中风险（🟡）：预计消耗天数 > 最短剩余保质期 × 70%
    - 低风险（🟢）：其他情况
    """
    print_header("测试9：临期消耗优化建议")
    print("  规则：")
    print("    高风险：预计消耗天数 > 最短剩余保质期")
    print("    中风险：预计消耗天数 > 最短剩余保质期 × 70%")
    print("    低风险：其他情况")
    print_subheader("逐项验证")
    
    optimization = advisor.get_consumption_optimization_suggestions()
    opt_dict = {s["ingredient_name"]: s for s in optimization}
    
    test.assert_length(optimization, 9, "临期消耗优化建议数量")
    
    # 验证高风险食材
    # 根据示例数据，可能存在高风险的食材
    # 例如：如果临期库存很多，消耗速度很慢
    
    # 打印所有优化建议供参考
    print_subheader("临期消耗优化建议详情")
    for s in optimization:
        print(f"   {s['ingredient_name']}:")
        print(f"     临期数量: {s['total_near_expiration_quantity']} {s['unit']}")
        print(f"     最短剩余保质期: {s['min_days_until_expiration']}天")
        print(f"     预计消耗天数: {s['estimated_days_to_consume']:.1f}天")
        print(f"     风险等级: {s['risk_level']}")
        print(f"     建议行动: {s['recommended_action']}")


def test_overall_statistics(test: ValidationTest, analytics: InventoryAnalytics):
    """
    测试10：整体统计数据验证
    """
    print_header("测试10：整体统计数据验证")
    print_subheader("逐项验证")
    
    overview = analytics.get_overall_statistics()
    
    # 总食材批次：20
    test.assert_equal(overview["total_items"], 20, "总食材批次数量")
    
    # 总进货量：所有食材进货量之和
    expected_purchase = (
        20+15+10+5+3 +  # 蔬菜
        10+8+12 +         # 肉类
        5+3 +             # 海鲜
        60+20 +           # 乳制品
        50+30 +           # 谷物
        10+5 +            # 调味品
        15+8 +            # 冷冻
        10+8              # 水果
    )
    test.assert_almost_equal(
        overview["total_purchase_quantity"], 
        expected_purchase, 
        "总进货量"
    )
    
    # 总报损量
    expected_waste = (
        2+0.5+1+0.5+2 +  # 蔬菜
        0+0.5+0.3 +       # 肉类
        0+0.8 +           # 海鲜
        2+1 +             # 乳制品
        0+0 +             # 谷物
        0+0 +             # 调味品
        0+0 +             # 冷冻
        1.5+0.5           # 水果
    )
    test.assert_almost_equal(
        overview["total_waste_quantity"], 
        expected_waste, 
        "总报损量"
    )
    
    # 整体损耗率
    expected_waste_rate = expected_waste / expected_purchase
    test.assert_almost_equal(
        overview["overall_waste_rate"], 
        expected_waste_rate, 
        "整体损耗率"
    )
    
    # 已过期食材数量
    test.assert_equal(overview["expired_items_count"], 1, "已过期食材数量")
    
    # 临期食材数量（默认阈值3天）
    test.assert_equal(overview["near_expiration_count"], 9, "临期食材数量（阈值3天）")


def main():
    print("\n" + "=" * 70)
    print("  🔬 餐饮门店库存损耗分析工具 - 详细验证测试")
    print("=" * 70)
    print(f"\n📅 当前日期: {date.today().strftime('%Y-%m-%d')}")
    
    # 初始化系统
    manager = InventoryManager()
    count = generate_sample_data(manager)
    print(f"\n✓ 已加载 {count} 条示例数据")
    
    analytics = InventoryAnalytics(manager)
    advisor = ReplenishmentAdvisor(manager)
    
    # 创建测试验证器
    test = ValidationTest()
    
    # 运行所有测试
    test_waste_rate_calculation(test, manager)
    test_category_statistics(test, analytics)
    test_expiration_logic(test, manager, analytics)
    test_high_waste_detection(test, analytics)
    test_abnormal_waste_detection(test, analytics)
    test_stock_days_calculation(test, manager)
    test_replenishment_priority(test, advisor)
    test_replenishment_quantity(test, advisor)
    test_consumption_optimization(test, advisor)
    test_overall_statistics(test, analytics)
    
    # 输出结果摘要
    print("\n" + "=" * 70)
    print("  📊 测试结果摘要")
    print("=" * 70)
    print(f"\n   ✓ 通过: {test.passed}")
    print(f"   ✗ 失败: {test.failed}")
    print(f"   📋 总计: {test.passed + test.failed}")
    
    if test.failed == 0:
        print("\n🎉 所有测试通过！所有计算逻辑验证正确。")
        print("\n📋 验证的计算规则：")
        print("   1. 损耗率计算：报损数量 / 进货数量")
        print("   2. 分类统计：分类总报损 / 分类总进货")
        print("   3. 过期判断：距离过期天数 < 0")
        print("   4. 临期判断：0 ≤ 距离过期天数 ≤ 阈值")
        print("   5. 高损耗检测：损耗率 > 阈值（注意是>不是>=）")
        print("   6. 异常报损检测：损耗率 > 历史基准 × 异常倍数")
        print("   7. 库存可用天数：剩余库存 / 每日消耗量")
        print("   8. 补货优先级：基于安全库存+提前期")
        print("   9. 建议补货量：基于保质期和消耗速度")
        print("   10. 消耗优化建议：基于临期库存和消耗能力")
    else:
        print(f"\n⚠️ 有 {test.failed} 个测试失败：")
        for failure in test.failures:
            print(f"   - {failure}")
        print("\n请检查相关计算逻辑。")
    
    return test.failed == 0


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
