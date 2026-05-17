# 静态菜单
MENU = {
    "items": [
        {"id": 1, "name": "经典牛肉汉堡", "price": 25.0, "tags": ["牛肉", "辣度可选"], "spicy": "可加辣"},
        {"id": 2, "name": "香辣鸡腿堡", "price": 22.0, "tags": ["鸡肉", "辣"], "spicy": "中辣"},
        {"id": 3, "name": "薯条", "price": 12.0, "tags": ["小食"], "spicy": "无"},
        {"id": 4, "name": "可乐", "price": 8.0, "tags": ["饮料"], "spicy": "无", "ice": "可选项"},
        {"id": 5, "name": "冰淇淋", "price": 6.0, "tags": ["甜品"], "spicy": "无"},
        {"id": 6, "name": "鸡块（4块）", "price": 10.0, "tags": ["小食"], "spicy": "无"}
    ],
    "combo_rules": [
        {"id": "combo1", "items": [1, 3, 4], "discount": 0.85, "name": "汉堡套餐（牛肉堡+薯条+可乐）"},
        {"id": "combo2", "items": [2, 3, 4], "discount": 0.85, "name": "香辣套餐"},
        {"id": "combo3", "items": [3, 5], "discount": 0.9, "name": "薯条+冰淇淋小食组"}
    ]
}

def get_item_by_name(name_keyword: str):
    """简单模糊匹配"""
    name_lower = name_keyword.lower()
    for item in MENU["items"]:
        if name_lower in item["name"].lower():
            return item
    return None

def find_best_combo(item_ids):
    """根据已选商品ID列表，推荐适用的套餐"""
    best = None
    max_save = 0
    for combo in MENU["combo_rules"]:
        if set(combo["items"]).issubset(set(item_ids)):
            original = sum(next(i for i in MENU["items"] if i["id"]==it)["price"] for it in combo["items"])
            discounted = original * combo["discount"]
            save = original - discounted
            if save > max_save:
                max_save = save
                best = combo
    return best