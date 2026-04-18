import pytest
import sqlite3

from sensubsys.modules.classes import Product, Tag, Order, Database
import sensubsys.modules.system as system
from sensubsys.modules.constants import ATTRIBUTE, FAMILY

conn = sqlite3.connect("/Users/calebhair/Documents/School/A-Level/Computer Science/NEA/Project/SenSubSys/sensubsys/database.db")
db = Database(conn, "Products", "Tags", "Orders", "ProductTags", "OrderProducts")

# Define function that makes getting products from database by ID easier
getProductOfID = lambda product_id: db.getItems(Product,"SELECT * FROM Products WHERE product_id = ?", (product_id,))[0]

# getProductsWithTag
def test_89():
    products = system.getProductsWithTag(db, 7)
    print(products)
    assert len(products) == 4

def test_90():
    assert len(system.getProductsWithTag(db, -1)) == 0

def test_91():
    with pytest.raises(TypeError):
        system.getProductsWithTag(db, "")

# applyTagSumSimilarity
def test_92():
    product1 = Product(1, "Test1", 1, 1, 1, 1, 1, "", [Tag(1, "Tag1", FAMILY, 10),
                                                       Tag(2, "Tag2", ATTRIBUTE, 2),
                                                       Tag(3, "Tag3", ATTRIBUTE, 3)])
    product2 = Product(2, "Test2", 2, 2, 2, 2, 2, "", [Tag(1, "Tag1", FAMILY, 10),
                                                       Tag(3, "Tag3", ATTRIBUTE, 3),
                                                       Tag(4, "Tag4", ATTRIBUTE, 4)])
    product3 = Product(3, "Test3", 3, 3, 3, 3, 3, "", [])

    result = system.applyTagSumSimilarity(product1, {product2 : 0, product3: 0})

    assert result == {product2: 3, product3: 0}

def test_93():
    with pytest.raises(TypeError):
        system.applyTagSumSimilarity("", {})

def test_94():
    with pytest.raises(TypeError):
        system.applyTagSumSimilarity(Product(1, "Test1", 1, 1, 1, 1, 1, "", []), ())

# applyScaleSimilarity
def test_95():
    product1 = Product(1, "Test1", 1, 1, 0, 0, 1, "", [])
    product2 = Product(2, "Test2", 1, 2, 0, 0, 1, "", [])
    product3 = Product(3, "Test3", 1, 3, 0, 0, 1, "", [])

    result = system.applyScaleSimilarity(product1, {product2: 0, product3: 0})
    print(result)

    results_items = list(result.items())

    assert results_items[0][1] > results_items[1][1]

def test_96():
    product1 = Product(1, "Test1", 1, 2, 0, 0, 1, "", [])
    product2 = Product(2, "Test2", 1, 1, 0, 0, 1, "", [])
    product3 = Product(3, "Test3", 1, 3, 0, 0, 1, "", [])

    result = system.applyScaleSimilarity(product1, {product2: 0, product3: 0})
    print(result)

    results_items = list(result.items())

    assert results_items[0][1] == results_items[1][1]

def test_97():
    product1 = Product(1, "Test1", 1, 2, 10, 100, 1, "", [])
    product2 = Product(2, "Test2", 1, 2, 1, 1, 1, "", [])
    product3 = Product(3, "Test3", 1, 0, 1, 100, 1, "", [])
    product4 = Product(4, "Test4", 1, 0, 0, 1, 1, "", [])

    result = system.applyScaleSimilarity(product1, {product2: 0, product3: 0, product4: 0})
    print(result)

    results_items = list(result.items())

    assert results_items[0][1] > results_items[1][1] > results_items[2][1]

def test_98():
    with pytest.raises(TypeError):
        system.applyScaleSimilarity(0, {})

def test_99():
    with pytest.raises(TypeError):
        system.applyScaleSimilarity(Product(1, "Test1", 1, 1, 1, 1, 1, "", []), ())

# applyPastOrderSimilarity
def test_100():
    products = (getProductOfID(1), getProductOfID(2), getProductOfID(3))

    result = system.applyPastOrderSimilarity(db, {products[0]: 0, products[1]: 0, products[2]: 0})
    print(result)

    assert result == {products[0]: 3, products[1]: 2, products[2]: 1}

def test_101():
    with pytest.raises(TypeError):
        system.applyPastOrderSimilarity(db, ())

# confirmQuantitySimilarity
def test_102():
    products = (getProductOfID(1), getProductOfID(2), getProductOfID(7))

    results = system.confirmQuantitySimilarity(db, getProductOfID(0), {products[0]: 0, products[1]: 0, products[2]: 0})
    print(results)

    assert results == {products[0]: -5, products[1]: -5, products[2]: 0}

def test_103():
    with pytest.raises(TypeError):
        system.confirmQuantitySimilarity(db, 0, {})

def test_104():
    with pytest.raises(TypeError):
        system.confirmQuantitySimilarity(db, Product(1, "Test", 1, 1, 1, 1, 1, ""), ())

# confirmPriceSimilarity
def test_105():
    products = [Product(1, "Test1", 4, 1, 1, 1, 1, ""),
                Product(2, "Test2", 6, 1, 1, 1, 1, ""),
                Product(3, "Test3", 7.99, 1, 1, 1, 1, ""),
                Product(4, "Test4", 8, 1, 1, 1, 1, "")]

    result = system.confirmPriceSimilarity(products[0], {products[1]: 0, products[2]: 0, products[3]: 0})
    print(result)

    assert result == {products[1] : 0, products[2]: 0, products[3]: -5}

def test_106():
    with pytest.raises(TypeError):
        system.confirmPriceSimilarity(0, {})

def test_107():
    with pytest.raises(TypeError):
        system.confirmPriceSimilarity(Product(1, "Test", 1, 1, 1, 1, 1, ""), ())
