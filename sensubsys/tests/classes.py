import pytest

from sensubsys.modules.classes import Product, Tag, Order, Database

# Product() tests
def test_1():
    Product(1, "Test", 1, 2, 3, 4, 5, "no url")

def test_2():
    Product(1, "abc", 1, 2, 3, 4, 5, "no url")

def test_3():
    with pytest.raises(ValueError):
        Product(1, "ab", 1, 2, 3, 4, 5, "no url")

def test_4():
    Product(1, "Test", 0, 2, 3, 4, 5, "no url")

def test_5():
    with pytest.raises(ValueError):
        Product(1, "Test", -1, 2, 3, 4, 5, "no url")

def test_6():
    Product(1, "Test", 1, 2, 3, 4, 0, "no url")

def test_7():
    with pytest.raises(ValueError):
        Product(1, "Test", 1, 2, 3, 4, -1, "no url")

def test_8():
    Product(1, "Test", 1, 0, 3, 4, 5, "no url")

def test_9():
    Product(1, "Test", 1, 2, 0, 4, 5, "no url")

def test_10():
    Product(1, "Test", 1, 2, 3, 0, 5, "no url")

def test_11():
    Product(1, "Test", 1, 0, 0, 4, 5, "no url")

def test_12():
    Product(1, "Test", 1, 2, 0, 0, 5, "no url")

def test_13():
    Product(1, "Test", 1, 0, 3, 0, 5, "no url")

def test_14():
    with pytest.raises(ValueError):
        Product(1, "Test", 1, 0, 0, 0, 5, "no url")

def test_15():
    with pytest.raises(TypeError):
        Product(1, "Test", 1, 2.5, 3, 4, 5, "no url")

def test_16():
    with pytest.raises(TypeError):
        Product(1, "Test", 1, 2, 3, 4, 5.5, "no url")

def test_17():
    with pytest.raises(TypeError):
        Product(1, "Test", "", 2, 3, 4, 5, "no url")

def test_18():
    with pytest.raises(TypeError):
        Product(1, "Test", 1, 2, 3, 4, 5, 0)

def test_19():
    with pytest.raises(TypeError):
        Product("", "Test", 1, 2, 3, 4, 5, "no url")

# Tag() tests
def test_20():
    Tag(1, "Test", "family", 5)

def test_21():
    Tag(1, "Tes", "family", 5)

def test_22():
    with pytest.raises(ValueError):
        Tag(1, "Te", "family", 5)

def test_23():
    Tag(1, "Test", "attribute", 5)

def test_24():
    with pytest.raises(ValueError):
        Tag(1, "Test", "test type", 5)

def test_25():
    with pytest.raises(TypeError):
        Tag(1, "Test", "family", "5")

def test_26():
    with pytest.raises(TypeError):
        Tag("", "Test", "family", 5)

def test_27():
    Tag(1, "Test", "family", -2.5)

# Order()
def test_28():
    Order(1, 1, False)

def test_29():
    with pytest.raises(TypeError):
        Order(1, 1, "")

def test_30():
    with pytest.raises(TypeError):
        Order(1, 1.5, False)

def test_31():
    with pytest.raises(TypeError):
        Order(1.5, 1, False)
