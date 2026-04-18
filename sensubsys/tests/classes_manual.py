import sqlite3

import pytest

from sensubsys.modules.classes import Product, Tag, Order, Database
from sensubsys.modules.constants import FAMILY, ATTRIBUTE

conn = sqlite3.connect("/Users/calebhair/Documents/School/A-Level/Computer Science/NEA/Project/SenSubSys/sensubsys/database.db")
db = Database(conn, "Products", "Tags", "Orders", "ProductTags", "OrderProducts")

# addProducts
def test_32():
    db.addProducts([])

def test_33():
    db.addProducts([Product(1, "Test", 1, 2, 3, 4, 5, "No source", None)])

def test_34():
    db.addProducts([Product(1, "Test", 1, 2, 3, 4, 5, "No source", None), Product(2, "Example", 6, 7, 8, 9, 10, "No source", None)])

def test_35():
   # ID 1 already used
    with pytest.raises(sqlite3.IntegrityError):
        db.addProducts([Product(1, "Test", 1, 2, 3, 4, 5, "No source", None)])

# addTags
def test_36():
    db.addTags([])

def test_37():
    db.addTags([Tag(1, "Test", ATTRIBUTE, 2)])

def test_38():
    db.addTags([Tag(1, "Test", ATTRIBUTE, 2), Tag(3, "Example", FAMILY, 4)])

def test_39():
    # ID 1 already used
    with pytest.raises(sqlite3.IntegrityError):
        db.addTags([Tag(1, "Test", ATTRIBUTE, 2)])

# addOrders
def test_40():
    db.addOrders([])

def test_41():
    db.addOrders([Order(1, 2, False, None)])

def test_42():
    db.addOrders([Order(1, 2, False, None), Order(3, 4, True, None)])

def test_43():
    # ID 1 already used
    with pytest.raises(sqlite3.IntegrityError):
        db.addOrders([Order(1, 2, False, None)])

# editProduct
def test_44():
    # Product with ID 1 exists
    db.editProduct(Product(1, "New Test", 7, 8, 9, 10, 11, "No new source", None))

def test_45():
    # Product with ID 1 not does exist
    db.editProduct(Product(1, "New Test", 7, 8, 9, 10, 11, "No new source", None))

# editTag
def test_46():
    # Tag with ID 1 exists
    db.editTag(Tag(1, "New Test", FAMILY, 3))

def test_47():
    # Tag with ID 1 does not exist
    db.editTag(Tag(1, "New Test", FAMILY, 3))

# editOrder
def test_48():
    # Order with ID 1 exists
    db.editOrder(Order(1, 3, True, None))

def test_49():
    # Order with ID 1 does not exist
    db.editOrder(Order(1, 3, True, None))

# addTagToProduct
def test_50():
    # Test 50: A product with ID 1 and a tag with ID 2 exist
    db.addTagToProduct(2, 2)

def test_51_52_53_54():
    # Test 51: Only a product with ID 1 exists, tag with ID 2 does not exist
    # Test 52: No product with ID 1 exists, but a tag with ID 2 does exist
    # Test 53: No product has ID 1 or tag has ID 2 in database
    # Test 54: The connection already exists
    with pytest.raises(sqlite3.IntegrityError):
        db.addTagToProduct(1, 2)

# delTagFromProduct
def test_55_56():
    # 55: A connection with product ID 1 and tag ID 2 exists
    # 56: Connections with product ID 1 or tag ID 2 do not exist (nothing should happen)
    db.delTagFromProduct(1, 2)

# addProductToOrder
def test_57():
    db.addProductToOrder(1, 1, 3)

def test_58():
    with pytest.raises(ValueError):
        db.addProductToOrder(1, 2, 0)

def test_59():
    with pytest.raises(TypeError):
        db.addProductToOrder(1, 2, "")

def test_60_61_62():
    # 60: An order of ID 1 does not exist, but a product of ID 2 exists
    # 61: An order of ID 1 exists, but a product of ID 2 does not exist
    # 62: An order of ID 1 and a product of ID 2 does not exist
    with pytest.raises(sqlite3.IntegrityError):
        db.addProductToOrder(1, 2, 3)

# delProductFromOrder
def test_63_64():
    # 63: A connection with order ID 1 and product ID 2 exists
    # 64: Connections with order ID 1 or product ID 2 do not exist
    db.delProductFromOrder(1, 2)

# delProduct
def test_65_66_67_68_69():
    # 65: A product of ID 1 exists
    # 66: A product of ID 1 exists, and has been ordered
    # 67: A product of ID 1 exists, and has tags assigned to it
    # 68: A product of ID 1 exists, has been ordered, and has tags assigned to it
    # 69: A product of ID 1 does not exist
    db.delProduct(1)

# delTag
def test_70_71_72():
    # 70: A tag of ID 1 exists
    # 71: A tag of ID 1 exists, and is assigned to a product
    # 72: A tag of ID 1 does not exist
    db.delTag(1)

# delOrder
def test_73_74_75():
    # 73: An order of ID 1 exists
    # 74: An order of ID 1 exists, and orders products
    # 75: An order of ID 1 does not exist
    db.delOrder(1)

# getItems
def test_76():
    # 76: More than one product exists
    print(db.getItems(Product, "SELECT * FROM Products", ()))

def test_77():
    # 77: More than one tag exists
    print(db.getItems(Tag, "SELECT * FROM Tags", ()))

def test_78():
    # 78: More than one order exists
    print(db.getItems(Order, "SELECT * FROM Orders", ()))

def test_79():
    with pytest.raises(sqlite3.Error):
        db.getItems(Product, "FAULTY SQL", ())

def test_80():
    print(db.getItems(Product, "SELECT * FROM Products WHERE product_id = ?", (1,)))

def test_81():
    with pytest.raises(sqlite3.Error):
        db.getItems(Product, "SELECT * FROM Products", (1,))

def test_82():
    with pytest.raises(sqlite3.Error):
        db.getItems(Product, "SELECT * FROM Products WHERE product_id = ?", ())

def test_83():
    with pytest.raises(TypeError):
        db.getItems(tuple, "SELECT * FROM Products", ())

def test_84():
    with pytest.raises(TypeError):
        db.getItems(Product, "SELECT * FROM Products", 0)

# retrieveTags
def test_85():
    print(Product(1, "Dummy product", 1, 1, 1, 1, 1, "", None).retrieveTags(db))

def test_86():
    print(Product(2, "Dummy product", 1, 1, 1, 1, 1, "", None).retrieveTags(db))

# retrieveProducts
def test_87():
    print(Order(1, 1, False).retrieveProducts(db))

def test_88():
    print(Order(2, 1, False).retrieveProducts(db))
