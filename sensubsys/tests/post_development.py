import sqlite3

from sensubsys.modules.classes import Product, Database
from sensubsys.modules.system import determineSubstitution

conn = sqlite3.connect("/Users/calebhair/Documents/School/A-Level/Computer Science/NEA/Project/SenSubSys/sensubsys/database.db")
db = Database(conn, "Products", "Tags", "Orders", "ProductTags", "OrderProducts")

# Convenient function for getting Product objects from DB via name
getProductByName = lambda name: db.getItems(Product, "SELECT * FROM Products WHERE name = ?", (name,))[0]

ups = [getProductByName("Tesco Crusty White Farmhouse Loaf Sliced 800G"),
       getProductByName("Copella Apple Juice 1.35L"),
       getProductByName("Tesco 2 Chicken Breast Garlic Kievs 375G"),
       getProductByName("Tiger Bloomer 800G")]

subs = []
for up in ups:
    subs.append(determineSubstitution(db, up, []))

for i in range(len(ups)):
    print(f"UP: {ups[i]}\nSubstituted: {subs[i]}\n")
