import sys
from datetime import date

from analytics import InventoryAnalytics
from data_models import IngredientCategory
from inventory_manager import InventoryManager
from replenishment import ReplenishmentAdvisor
from sample_data import generate_sample_data, get_sample_data_description


def print_header(title: str):
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)


def print_separator():
    print("-" * 60)


def display_overview(manager: InventoryManager, analytics: InventoryAnalytics):
    print_header("📊 库存概览")
    
    stats = analytics.get_overall_statistics()
    
    print(f"\n📦 总食材批次: {stats['total_items']}")
    print(f"🛒 总进货量: {stats['total_purchase_quantity']} 单位")
    print(f"🗑️ 总报损量: {stats['total_waste_quantity']} 单位")
    print(f"📉 整体损耗率: {stats['overall_waste_rate'] * 100:.2f}%")
    print(f"⚠️ 已过期食材: {stats['expired_items_count']} 批次")
    print(f"⏰ 临期食材 (3天内): {stats['near_expiration_count']} 批次")


def display_category_stats(analytics: InventoryAnalytics):
    print_header("📂 分类统计")
    
    category_stats = analytics.get_category_statistics()
    
    if not category_stats:
        print("\n暂无数据")
        return
    
    print(f"\n{'分类':<12} {'批次':<6} {'进货量':<12} {'报损量':<12} {'损耗率':<10} {'过期':<6} {'临期':<6}")
    print_separator()
    
    for category, stats in category_stats.items():
        print(f"{category:<12} {stats['items_count']:<6} {stats['total_purchase_quantity']:<12.2f} "
              f"{stats['total_waste_quantity']:<12.2f} {stats['waste_rate']*100:<9.2f}% "
              f"{stats['expired_count']:<6} {stats['near_expiration_count']:<6}")


def display_waste_analysis(analytics: InventoryAnalytics):
    print_header("🚨 损耗分析")
    
    # 高损耗食材
    high_waste = analytics.get_high_waste_items(threshold_rate=0.1)
    
    if high_waste:
        print(f"\n📉 高损耗食材 (损耗率 > 10%):")
        print(f"\n{'食材名称':<15} {'分类':<8} {'损耗率':<10} {'进货量':<10} {'报损量':<10}")
        print_separator()
        for item in high_waste:
            print(f"{item['name']:<15} {item['category']:<8} {item['waste_rate']*100:<9.2f}% "
                  f"{item['purchase_quantity']:<10.2f} {item['waste_quantity']:<10.2f}")
    else:
        print("\n✅ 没有高损耗食材 (损耗率均 ≤ 10%)")
    
    # 异常报损
    abnormal_waste = analytics.get_abnormal_waste_items(
        historical_waste_rate=0.05, 
        threshold_multiplier=2.0
    )
    
    if abnormal_waste:
        print(f"\n⚠️ 异常报损食材 (损耗率 > 历史平均值的2倍):")
        print(f"\n{'食材名称':<15} {'当前损耗率':<12} {'历史基准':<12} {'倍数':<8}")
        print_separator()
        for item in abnormal_waste:
            comp = item['historical_comparison']
            print(f"{item['name']:<15} {item['waste_rate']*100:<11.2f}% "
                  f"{comp['historical_rate']*100:<11.2f}% {comp['ratio']:<8.1f}x")
    else:
        print("\n✅ 无异常报损情况")


def display_expiration_alerts(analytics: InventoryAnalytics):
    print_header("⏰ 保质期预警")
    
    # 已过期
    expired = analytics.get_expired_items()
    
    if expired:
        print(f"\n🚫 已过期食材:")
        print(f"\n{'食材名称':<15} {'分类':<8} {'进货日期':<12} {'过期天数':<10} {'剩余库存':<10}")
        print_separator()
        for item in expired:
            days_past = abs(item['days_until_expiration'])
            print(f"{item['name']:<15} {item['category']:<8} {item['purchase_date']:<12} "
                  f"已过期{days_past}天{'':<5} {item['remaining_stock']:<10.2f} {item['unit']}")
    else:
        print("\n✅ 没有已过期食材")
    
    # 临期
    near_expiration = analytics.get_near_expiration_items(threshold_days=3)
    
    if near_expiration:
        print(f"\n⚠️ 临期食材 (3天内过期):")
        print(f"\n{'食材名称':<15} {'分类':<8} {'进货日期':<12} {'剩余天数':<10} {'剩余库存':<10}")
        print_separator()
        for item in near_expiration:
            print(f"{item['name']:<15} {item['category']:<8} {item['purchase_date']:<12} "
                  f"{item['days_until_expiration']}天{'':<6} {item['remaining_stock']:<10.2f} {item['unit']}")
    else:
        print("\n✅ 没有3天内即将过期的食材")


def display_replenishment_advisor(advisor: ReplenishmentAdvisor):
    print_header("🛒 补货建议")
    
    suggestions = advisor.get_replenishment_suggestions()
    
    if not suggestions:
        print("\n暂无数据")
        return
    
    print(f"\n{'食材名称':<15} {'分类':<8} {'剩余库存':<12} {'可用天数':<10} {'临期批次':<8} {'紧急程度':<8} {'建议补货量'}")
    print_separator()
    
    for suggestion in suggestions:
        urgency_display = f"{'🔴' if suggestion['urgency'] == '高' else '🟡' if suggestion['urgency'] == '中' else '🟢'} {suggestion['urgency']}"
        replenish = f"{suggestion['suggested_replenishment_quantity']:.2f} {suggestion['unit']}" if suggestion['suggested_replenishment_quantity'] else "-"
        print(f"{suggestion['ingredient_name']:<15} {suggestion['category']:<8} "
              f"{suggestion['total_remaining_stock']:.2f} {suggestion['unit']:<7} "
              f"{suggestion['estimated_stock_days']:.1f}天{'':<5} "
              f"{suggestion['near_expiration_batches'] + suggestion['expired_batches']:<8} "
              f"{urgency_display:<12} {replenish}")
    
    # 消耗优化建议
    optimization = advisor.get_consumption_optimization_suggestions()
    if optimization:
        print(f"\n\n💡 临期食材消耗建议:")
        print(f"\n{'食材名称':<15} {'临期数量':<15} {'可消耗天数':<12} {'风险等级':<8} {'建议行动'}")
        print_separator()
        for item in optimization:
            risk_display = f"{'🔴' if item['risk_level'] == '高' else '🟡' if item['risk_level'] == '中' else '🟢'} {item['risk_level']}"
            print(f"{item['ingredient_name']:<15} {item['total_near_expiration_quantity']:.2f} {item['unit']:<10} "
                  f"{item['estimated_days_to_consume']:.1f}天{'':<5} "
                  f"{risk_display:<12} {item['recommended_action']}")


def display_detailed_ingredient(manager: InventoryManager, analytics: InventoryAnalytics):
    print_header("🔍 食材详细查询")
    
    # 显示所有食材名称
    items = manager.get_all_items()
    if not items:
        print("\n暂无库存数据")
        return
    
    unique_names = sorted(set(item.name for item in items))
    print(f"\n可用食材: {', '.join(unique_names)}")
    
    ingredient_name = input("\n请输入要查询的食材名称: ").strip()
    
    if not ingredient_name:
        print("未输入食材名称，返回主菜单")
        return
    
    stats = analytics.get_ingredient_statistics(ingredient_name)
    
    if stats['total_batches'] == 0:
        print(f"\n❌ 未找到食材: {ingredient_name}")
        return
    
    print(f"\n📊 {ingredient_name} 详细统计:")
    print(f"   总批次: {stats['total_batches']}")
    print(f"   总进货: {stats['total_purchased']} {stats['batches'][0]['unit'] if stats['batches'] else ''}")
    print(f"   总报损: {stats['total_wasted']}")
    print(f"   总剩余: {stats['total_remaining']}")
    print(f"   整体损耗率: {stats['overall_waste_rate'] * 100:.2f}%")
    
    if stats['batches']:
        print(f"\n📦 批次详情:")
        print(f"\n{'批次ID':<25} {'进货日期':<12} {'数量':<10} {'过期日期':<12} {'剩余天数':<10} {'状态':<10} {'损耗率':<10}")
        print_separator()
        for batch in stats['batches']:
            status = "已过期" if batch['is_expired'] else "临期" if batch['is_near_expiration'] else "正常"
            status_display = f"{'🔴' if batch['is_expired'] else '🟡' if batch['is_near_expiration'] else '🟢'} {status}"
            days_display = f"已过期{abs(batch['days_until_expiration'])}天" if batch['is_expired'] else f"{batch['days_until_expiration']}天"
            print(f"{batch['id']:<25} {batch['purchase_date']:<12} {batch['quantity']:.2f}{batch['unit']:<5} "
                  f"{batch['expiration_date']:<12} {days_display:<10} {status_display:<12} "
                  f"{batch['waste_rate']*100:.2f}%")


def display_menu():
    print_header("🍽️ 餐饮门店库存损耗分析工具")
    print(f"\n📅 当前日期: {date.today().strftime('%Y-%m-%d')}")
    print(get_sample_data_description())
    
    print("\n" + "=" * 60)
    print("  主菜单")
    print("=" * 60)
    print("\n📊 1. 库存概览")
    print("📂 2. 分类统计")
    print("🚨 3. 损耗分析 (高损耗/异常报损)")
    print("⏰ 4. 保质期预警 (过期/临期)")
    print("🛒 5. 补货建议")
    print("🔍 6. 食材详细查询")
    print("📋 7. 查看所有库存")
    print("❌ 8. 退出程序")
    print("\n" + "=" * 60)


def display_all_inventory(manager: InventoryManager):
    print_header("📋 所有库存列表")
    
    items = manager.get_all_items()
    
    if not items:
        print("\n暂无库存数据")
        return
    
    print(f"\n{'食材名称':<15} {'分类':<8} {'进货量':<10} {'剩余库存':<12} {'每日消耗':<10} {'可用天数':<10} {'过期日期':<12} {'状态'}")
    print_separator()
    
    for item in items:
        status = "🔴 已过期" if item.is_expired else "🟡 临期" if item.is_near_expiration(3) else "🟢 正常"
        days_display = f"已过期{abs(item.days_until_expiration)}天" if item.is_expired else f"{item.days_until_expiration}天"
        print(f"{item.name:<15} {item.category.value:<8} {item.purchase_quantity:.2f}{item.unit:<5} "
              f"{item.remaining_stock:.2f}{item.unit:<5} {item.daily_consumption_rate:.2f}{item.unit:<5} "
              f"{item.estimated_stock_days:.1f}天{'':<5} {item.expiration_date.strftime('%Y-%m-%d'):<12} {status}")


def main():
    # 初始化系统
    manager = InventoryManager()
    
    # 加载示例数据
    print("正在加载示例数据...")
    count = generate_sample_data(manager)
    print(f"✓ 已加载 {count} 条示例库存数据\n")
    
    # 初始化分析和建议模块
    analytics = InventoryAnalytics(manager)
    advisor = ReplenishmentAdvisor(manager)
    
    # 主循环
    while True:
        display_menu()
        
        try:
            choice = input("\n请选择操作 (1-8): ").strip()
            
            if choice == '1':
                display_overview(manager, analytics)
            elif choice == '2':
                display_category_stats(analytics)
            elif choice == '3':
                display_waste_analysis(analytics)
            elif choice == '4':
                display_expiration_alerts(analytics)
            elif choice == '5':
                display_replenishment_advisor(advisor)
            elif choice == '6':
                display_detailed_ingredient(manager, analytics)
            elif choice == '7':
                display_all_inventory(manager)
            elif choice == '8':
                print("\n👋 感谢使用餐饮门店库存损耗分析工具，再见！")
                sys.exit(0)
            else:
                print("\n❌ 无效选择，请输入 1-8 之间的数字")
            
            input("\n按回车键返回主菜单...")
            
        except KeyboardInterrupt:
            print("\n\n👋 程序已中断，再见！")
            sys.exit(0)
        except Exception as e:
            print(f"\n❌ 发生错误: {e}")
            input("\n按回车键返回主菜单...")


if __name__ == "__main__":
    main()
