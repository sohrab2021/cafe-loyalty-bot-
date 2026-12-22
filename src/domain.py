"""Pure domain helpers shared by Workers and local pytest."""
REWARDS = {
    "1": {"name": "سس ویژه رایگان", "points": 100},
    "2": {"name": "سیب‌زمینی کوچک", "points": 500},
    "3": {"name": "نوشیدنی منتخب", "points": 800},
}

CAFE_MENU = {
    "food": {"title": "🍔 غذا و ساندویچ", "items": [
        ("فلافل", 70), ("هات‌داگ", 160), ("همبرگر", 160),
        ("برگر زغالی", 270), ("سیب‌زمینی", 250),
        ("سیب‌زمینی ویژه", 400), ("ساندویچ سرد", 160),
    ]},
    "pizza": {"title": "🍕 پیتزا", "items": [
        ("گوشت و قارچ", 390, 700), ("مرغ و قارچ", 340, 620),
        ("پپرونی", 320, 490), ("مخلوط", 290, 450),
        ("فیله مرغ کبابی", 270, 600), ("ژامبون تنوری", 250, 550),
    ]},
    "hot": {"title": "☕ قهوه و نوشیدنی گرم", "items": [
        ("قهوه تک", 100), ("قهوه دوبل", 120), ("چایی", 30),
        ("هات چاکلت", 140), ("لته", 140), ("آمریکانو تک", 120),
        ("آمریکانو دوبل", 140),
    ]},
    "cold": {"title": "🥤 نوشیدنی خنک", "items": [("موهیتو", 140), ("لیموناد", 140)]},
}


def parse_addpoints(text):
    parts = str(text or "").strip().split()
    if len(parts) < 2:
        raise ValueError("روش استفاده: /addpoints USER_ID POINTS توضیح")
    try:
        user_id, amount = int(parts[0]), int(parts[1])
    except ValueError as exc:
        raise ValueError("شناسه و امتیاز باید عددی باشند.") from exc
    if user_id <= 0 or amount == 0:
        raise ValueError("شناسه باید مثبت و امتیاز غیرصفر باشد.")
    note = " ".join(parts[2:]) or "ثبت امتیاز توسط مدیر"
    return user_id, amount, note[:500]


def get_product(category, index, size=""):
    if category not in CAFE_MENU:
        raise ValueError("دسته محصول نامعتبر است.")
    items = CAFE_MENU[category]["items"]
    if not isinstance(index, int) or index < 0 or index >= len(items):
        raise ValueError("شماره محصول نامعتبر است.")
    item = items[index]
    if category == "pizza":
        if size == "single":
            name, price, size_name = item[0], item[1], "یک‌نفره"
        elif size == "double":
            name, price, size_name = item[0], item[2], "دونفره"
        else:
            raise ValueError("اندازه پیتزا باید مشخص باشد.")
        key = f"pizza_{index}_{size}"
    else:
        if size:
            raise ValueError("این محصول اندازه انتخابی ندارد.")
        name, price = item
        size_name = ""
        key = f"{category}_{index}"
    return {
        "key": key, "name": name, "category": category,
        "size": size_name, "price": int(price) * 1000,
    }


def format_toman(amount):
    return f"{int(amount):,}"
