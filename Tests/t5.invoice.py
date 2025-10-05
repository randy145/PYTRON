import pos_core

# pick any category + product
cat = pos_core.list_categories()[0]
prod = pos_core.list_products_by_category(cat["id"])[0]

# make a service ticket to include
techs = pos_core.list_technicians()
tid = pos_core.create_service_ticket("Ana", "Laptop", "Thermal paste", techs[0]["id"] if techs else None)

items = [
{"kind":"product","product_id":prod["id"],"service_id":None,
"description":prod["name"],"qty":2,"unit_price_cents":prod["price_cents"]},
{"kind":"service","product_id":None,"service_id":tid,
"description":"Service: Thermal paste","qty":1,"unit_price_cents":50000}
]
res = pos_core.create_invoice(items)
print("Created:", res)
print("Fetched:", pos_core.get_invoice(res["invoice_id"]))
