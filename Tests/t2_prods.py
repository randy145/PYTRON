import pos_core
cats = pos_core.list_categories()
ram = next(c for c in cats if c["name"]=="RAM")
prods = pos_core.list_products_by_category(ram["id"])
print("RAM products:", prods[:3])
if prods:
    p = pos_core.get_product(prods[0]["id"])
    print("One product:", p)
