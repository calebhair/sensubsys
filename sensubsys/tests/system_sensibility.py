import pytest
import sqlite3

from sensubsys.modules.classes import Product, Tag, Order, Database
import sensubsys.modules.system as system
from sensubsys.modules.constants import ATTRIBUTE, FAMILY

conn = sqlite3.connect("/Users/calebhair/Documents/School/A-Level/Computer Science/NEA/Project/SenSubSys/sensubsys/database.db")
db = Database(conn, "Products", "Tags", "Orders", "ProductTags", "OrderProducts")

# Convenient function for getting Product objects from DB via name
getProductByName = lambda name: db.getItems(Product, "SELECT * FROM Products WHERE name = ?", (name,))[0]


def test_108():
    result = system.determineSubstitution(db, getProductByName("Tiger Loaf Sliced 800G"))

    print(result)

    return result

def test_109():
    test_108_result = test_108()

    result = system.determineSubstitution(db, getProductByName("Tiger Loaf Sliced 800G"), (test_108_result[0],))

    print(result)

    return result

def test_110():
    up = getProductByName("Tiger Loaf Sliced 400G")
    result = system.determineSubstitution(db, up)

    print(f"\nUP: {up}\nSubstituted: {result}")

    return result

def test_111():
    test_110_result = test_110()

    up = getProductByName("Tiger Loaf Sliced 400G")
    result = system.determineSubstitution(db, up, (test_110_result[0],))

    print(f"\nUP: {up}\nSubstituted: {result}")

def test_112():
    up = getProductByName("Tesco Free From Sliced White Bread 550G")

    result = system.determineSubstitution(db, up)

    print(f"\nUP: {up}\nSubstituted: {result}")

def test_113():
    up = getProductByName("Copella Apple Juice 1.35L")
    result = system.determineSubstitution(db, up)

    print(f"\nUP: {up}\nSubstituted: {result}")

    return result

def test_114():
    up = getProductByName("Copella Apple Juice 1.35L")

    result = system.determineSubstitution(db, up, [test_113()[0]])

    print(f"\nUP: {up}\nSubstituted: {result}")

def test_115():
    up = getProductByName("Copella Apple Juice 1.35L")

    result = system.determineSubstitution(db, up, (test_113()[0],))

    print(f"\nUP: {up}\nSubstituted: {result}")

def test_116():
    up = getProductByName("Innocent Orange Juice Smooth 1.35L")

    result = system.determineSubstitution(db, up)

    print(f"\nUP: {up}\nSubstituted: {result}")

def test_117():
    up = getProductByName("Tropicana Original Orange With Juicy Bits 900Ml")

    result = system.determineSubstitution(db, up)

    print(f"\nUP: {up}\nSubstituted: {result}")

def test_118():
    up = getProductByName("Tropicana Tropical Juice 850Ml")

    result = system.determineSubstitution(db, up)

    print(f"\nUP: {up}\nSubstituted: {result}")

# Manual test: expect any other juice of similar size
def test_119():
    up = getProductByName("Tropicana Tropical Juice 850Ml")

    result = system.determineSubstitution(db, up, (getProductByName("Innocent Tropical Juice 1.35 Litres"),))

    print(f"\nUP: {up}\nSubstituted: {result}")

def test_120():
    up = getProductByName("Willow Farm Whole Chicken 1.2Kg - 1.6Kg")

    result = system.determineSubstitution(db, up)

    print(f"\nUP: {up}\nSubstituted: {result}")

def test_121():
    up = getProductByName("Tesco Finest Roasted Garlic Chicken Kiev With Salted Butter 385G")

    result = system.determineSubstitution(db, up)

    print(f"\nUP: {up}\nSubstituted: {result}")

def test_122():
    up = getProductByName("Tesco Finest Roasted Garlic Chicken Kiev With Salted Butter 385G")

    result = system.determineSubstitution(db, up, (getProductByName("Tesco 2 Chicken Breast Garlic Kievs 375G"),))

    print(f"\nUP: {up}\nSubstituted: {result}")

# Manual test: expect any form of breaded chicken
def test_123():
    up = getProductByName("Tesco Finest Roasted Garlic Chicken Kiev With Salted Butter 385G")

    result = system.determineSubstitution(db, up, (getProductByName("Tesco 2 Chicken Breast Garlic Kievs 375G"),
                                                   getProductByName("Tesco 2 Cheese & Bacon Chicken Kiev 260G")))

    print(f"\nUP: {up}\nSubstituted: {result}")

def test_124():
    up = getProductByName("Tesco British Diced Chicken Breast 400G")

    result = system.determineSubstitution(db, up)

    print(f"\nUP: {up}\nSubstituted: {result}")

# Manual test: Tesco Finest Crispy Katsu Chicken Tenders 305G has been in the past 3 orders;
# Tesco Breaded Chicken Goujons 540G has been in the 3 orders prior to the other 3 orders; max_past_orders = 5
def test_125():
    up = getProductByName("Tesco British Diced Chicken Breast 400G")

    result = system.determineSubstitution(db, up)

    print(f"\nUP: {up}\nSubstituted: {result}")
