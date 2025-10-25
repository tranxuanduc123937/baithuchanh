from pymongo import MongoClient
from prettytable import PrettyTable
import sys

MONGO_URI = "mongodb://localhost:27017"   # sửa nếu bạn dùng Atlas hoặc host khác
DB_NAME = "eShop"
COLLECTION = "OrderCollection"

sample_orders = [
    {
        "orderid": 1,
        "products": [
            {"product_id": "quanau", "product_name": "quan au", "size": "XL", "price": 10, "quantity": 1},
            {"product_id": "somi", "product_name": "ao so mi", "size": "XL", "price": 10.5, "quantity": 2}
        ],
        "total_amount": 31,
        "delivery_address": "Hanoi"
    },
    {
        "orderid": 2,
        "products": [
            {"product_id": "somi", "product_name": "ao so mi", "size": "L", "price": 10.5, "quantity": 1}
        ],
        "total_amount": 10.5,
        "delivery_address": "Ho Chi Minh"
    }
]

def connect(uri=MONGO_URI):
    client = MongoClient(uri)
    db = client[DB_NAME]
    return db[COLLECTION]

def upsert_sample_orders(coll):
    # Dùng upsert để tránh duplicate khi chạy nhiều lần
    for doc in sample_orders:
        coll.replace_one({"orderid": doc["orderid"]}, doc, upsert=True)
    print("Upsert sample orders xong.")

def update_delivery_address(coll, orderid, new_address):
    res = coll.update_one({"orderid": orderid}, {"$set": {"delivery_address": new_address}})
    print(f"Update delivery_address orderid={orderid}, matched={res.matched_count}, modified={res.modified_count}")

def remove_order(coll, orderid):
    res = coll.delete_one({"orderid": orderid})
    print(f"Deleted orderid={orderid}, deleted_count={res.deleted_count}")

def print_orders_table(coll):
    for doc in coll.find().sort("orderid", 1):
        print("="*60)
        print(f"OrderID: {doc.get('orderid')}  |  Delivery: {doc.get('delivery_address', '')}")
        table = PrettyTable(["No", "Product name", "Price", "Quantity", "Total"])
        i = 1
        for p in doc.get("products", []):
            total = p.get("price", 0) * p.get("quantity", 0)
            table.add_row([i, p.get("product_name"), p.get("price"), p.get("quantity"), total])
            i += 1
        print(table)

def recalc_and_update_totals(coll):
    for doc in coll.find():
        calc = sum(p.get("price",0) * p.get("quantity",0) for p in doc.get("products", []))
        coll.update_one({"_id": doc["_id"]}, {"$set": {"total_amount": calc}})
        print(f"Order {doc.get('orderid')} total_amount updated to {calc}")

def count_product_somi(coll):
    total_qty = 0
    for doc in coll.find():
        for p in doc.get("products", []):
            if p.get("product_id") == "somi":
                total_qty += p.get("quantity", 0)
    print(f\"Total quantity of product_id 'somi' across all orders = {total_qty}\")
    return total_qty

def main():
    try:
        coll = connect()
    except Exception as e:
        print(\"Không thể kết nối tới MongoDB. Hãy kiểm tra MONGO_URI và server MongoDB.\", file=sys.stderr)
        print(e, file=sys.stderr)
        return

    print(\"1) Upsert sample orders (insert or update)\")
    upsert_sample_orders(coll)

    print(\"\\n2) Update delivery_address for orderid=1\") 
    update_delivery_address(coll, 1, \"Ha Noi, Cau Giay\")

    print(\"\\n3) Remove order with orderid=2\") 
    remove_order(coll, 2)

    print(\"\\n4) Read all orders and print table per order\") 
    print_orders_table(coll)

    print(\"\\n5) Recalculate total_amount for each order and update\") 
    recalc_and_update_totals(coll)

    print(\"\\n6) Count total quantity of product_id == 'somi'\") 
    count_product_somi(coll)

if __name__ == '__main__':
    main()
