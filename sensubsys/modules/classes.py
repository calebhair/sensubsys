"""
This file stores all the classes to be used in the project.
Product: encapsulates product data.
Tag: encapsulates tag data.
Order: encapsulates order data.
Database: stores a reference to the database connection and handles access to it via methods.
"""

import sqlite3
from sensubsys.modules.constants import ATTRIBUTE, FAMILY


class Product:
    def __init__(self, id_: int, name: str, price: float, servings: int, volume: float,
                 mass: float, stock: int, url: str, tags=None):
        """
        Encapsulates product data.

        :param id_: the ID of the product in the database
        :param name: the name of the product, must be at least 3 characters
        :param price: the price of the product, must be greater than or equal to 0
        :param servings: the number of servings the product has; set to 0 or less if not applicable
        :param volume: the volume of the product; set to 0 or less if not applicable
        :param mass: the mass of the product; set to 0 or less if not applicable
        :param stock: how many of the product are in stock, must be greater than or equal to 0
        :param url: the source website of the product
        :param tags: a list of Tag objects assigned to the product
        """

        # Validate type of arguments
        if not (isinstance(id_, int) and isinstance(name, str) and isinstance(price, (float, int))
                and isinstance(servings, int) and isinstance(volume, (float, int))
                and isinstance(mass, (float, int)) and isinstance(stock, int) and isinstance(url, str)):
            raise TypeError

        # Validate values of arguments
        if (servings <= 0 and volume <= 0 and mass <= 0) or (len(name) < 3) or stock < 0 or price < 0:
            raise ValueError  # No size has been specified, or the name is too short, or invalid stock or price

        self.id = id_
        self.name = name
        self.price = price
        self.servings = servings
        self.volume = volume
        self.mass = mass
        self.stock = stock
        self.url = url
        # Cannot be None or else retrieveTags will not work
        self.tags = tags if tags is not None else []

        # Formatting for database queries; order in tuple should match order of DB attributes
        self.tuple_format = (id_, name, price, servings, volume, mass, stock, url)

    def __repr__(self):
        return f"Product({self.name}, ID={self.id}, URL='{self.url}')"

    def retrieveTags(self, db):
        """
        Adds the tags assigned to the product according to the database to the tags attribute

        :param db: a Database object
        :return: the tags attribute, a list of Tag object
        """
        # Get the IDs of the tags assigned to the product, as a list of tuples
        tag_ids = db.cursor.execute(f"SELECT tag_id FROM {db.producttags_tblname} WHERE product_id = ?",
                                    (self.id,)).fetchall()

        for tag_id in tag_ids:
            # tag_id is a tuple containing one item, so take index 0 to get the tag ID.
            # getItems returns a list, hopefully containing one element in this case; take index 0 to get the Tag obj
            tag = db.getItems(Tag, f"SELECT * FROM {db.tags_tblname} WHERE tag_id = ?", (tag_id[0],))[0]
            # Add the tag object to the tags
            self.tags.append(tag)

        return self.tags


class Tag:
    def __init__(self, id_: int, name: str, type_: str, value: float):
        """
        Encapsulates tag data.

        :param id_: the ID of the tag in the database
        :param name: the name of the tag, must be greater than 3 characters
        :param type_: the type of the tag, must be "family" or "attribute"
        :param value: the value of the tag
        """
        # Validate types of arguments
        if not (isinstance(id_, int) and isinstance(name, str) and isinstance(type_, str) and isinstance(value, (int, float))):
            raise TypeError
        if len(name) < 3 or (type_ != ATTRIBUTE and type_ != FAMILY):
            raise ValueError  # Name is too short or tag type isn't valid

        self.id = id_
        self.name = name
        self.type = type_
        self.value = value

        # Formatting for database queries; order in tuple should match order of DB attributes
        self.tuple_format = (id_, name, type_, value)

    def __repr__(self):
        return f"Tag({self.name}, {self.type}, ID={self.id}, value={self.value})"


class Order:
    def __init__(self, id_: int, index: int, ignored: bool, products=None):
        """
        Encapsulates order data.

        :param id_: the ID of the order in the database
        :param index: the index of the order
        :param ignored: whether the order is to be used in simulations
        :param products: a list of Product objects
        """
        # Validate types of arguments
        if not (isinstance(id_, int) and isinstance(index, int) and isinstance(ignored, (bool, int))):
            raise TypeError

        ignored = bool(ignored)  # ignored is stored as an integer in the database; this converts it to boolean

        self.id = id_
        self.index = index
        self.ignored = ignored
        self.products = products

        # Formatting for database queries; order in tuple should match order of DB attributes
        self.tuple_format = (id_, index, ignored)

    def __repr__(self):
        return f"Order(ID={self.id}, index={self.index}, ignored={self.ignored})"

    def retrieveProducts(self, db):
        """
        Adds the products ordered in the order according to the database to the products attribute

        :param db: a Database object
        :return: the products attribute, a dictionary of Product objects to their integer quantity
        """
        # Initialise products dictionary
        self.products = dict()

        # First, get all the IDs of the products ordered and their quantity
        product_ids_ordered = db.cursor.execute(f"SELECT product_id, quantity FROM {db.orderproducts_tblname}"
                                                f" WHERE order_id = ?", (self.id,)).fetchall()

        # Get the product details for each product id as a Product object,
        # and add it to the "products" dict, along with the quantity
        for id_qty_pair in product_ids_ordered:
            # product_ids_ordered will be a list of tuples, with the product id at index 0 of each tuple
            # and the quantity at index 1.
            product_id = id_qty_pair[0]
            quantity = id_qty_pair[1]

            product_ordered = db.getItems(Product, f"SELECT * FROM {db.products_tblname} WHERE product_id = ?",
                                          (product_id,))[0]

            # Assign products to the dictionary
            self.products[product_ordered] = quantity

        return self.products


class Database:
    def __init__(self, conn: sqlite3.Connection, products_tblname: str, tags_tblname: str, order_tblname: str,
                 producttags_tblname: str, orderproducts_tblname: str):
        """
        Stores a reference to the database, and provides methods for manipulating it.

        :param conn: the database's connection object
        :param products_tblname: the name of the table storing products
        :param tags_tblname: the name of the table storing tags
        :param order_tblname:  the name of the table storing orders
        :param producttags_tblname: the name of the table storing which tags are assigned to products
        :param orderproducts_tblname: the name of the table storing which products are ordered
        """
        self.conn = conn
        self.cursor = conn.cursor()  # For easier handling of sql commands

        # Table names for SQL queries
        self.products_tblname = products_tblname
        self.tags_tblname = tags_tblname
        self.order_tblname = order_tblname
        self.producttags_tblname = producttags_tblname
        self.orderproducts_tblname = orderproducts_tblname

    def __del__(self):
        """
        Automatically close the connection to the database; do nothing if
        an error occurs, as it means the connection cannot be closed, and perhaps was not made at all.
        """
        try:
            self.conn.close()
        except:
            pass

    def addProducts(self, products):
        """
        Adds products to the database; raises sqlite3.IntegrityError

        :param products: a list of Product objects
        """
        for product in products:
            # Add each product to the database
            self.cursor.execute(f"INSERT INTO {self.products_tblname} VALUES(?, ?, ?, ?, ?, ?, ?, ?)",
                                product.tuple_format)
        self.conn.commit()

    def addTags(self, tags):
        """
        Adds tags to the database; raises sqlite3.IntegrityError

        :param tags: a list of Tag objects
        """
        for tag in tags:
            # Add each tag to the database
            self.cursor.execute(f"INSERT INTO {self.tags_tblname} VALUES(?, ?, ?, ?)", tag.tuple_format)
        self.conn.commit()

    def addOrders(self, orders):
        """
        Adds orders to the database; raises sqlite3.IntegrityError

        :param orders: a list of Order objects
        """
        for order in orders:
            # Add each order to the database
            self.cursor.execute(f"INSERT INTO {self.order_tblname} VALUES(?, ?, ?)", order.tuple_format)
        self.conn.commit()

    def editProduct(self, product: Product):
        """
        Sets the values of the product in the database that has the same ID as the Product object supplied to
        have the same values as the Product object

        :param product: a Product object with an ID that exists in the database
        """
        # The order of parameters in the SQL has the ID as the last param, whereas tuple_format has it as the first;
        # this is fixed by taking the elements in tuple_format excluding the ID, then adding the ID at the end
        self.cursor.execute(f"UPDATE {self.products_tblname} SET name = ?, price = ?, servings = ?, volume = ?, mass = ?, stock = ?,"
                            f" url = ? WHERE product_id = ?", product.tuple_format[1:] + (product.id,))
        self.conn.commit()

    def editTag(self, tag: Tag):
        """
        Sets the values of the tag in the database that has the same ID as the Tag object supplied to
        have the same values as the Tag object

        :param tag: a Tag object with an ID that exists in the database
        """
        # The order of parameters in the SQL has the ID as the last param, whereas tuple_format has it as the first;
        # this is fixed by taking the elements in tuple_format excluding the ID, then adding the ID at the end
        self.cursor.execute(f"UPDATE {self.tags_tblname} SET name = ?, type = ?, value = ? WHERE tag_id = ?",
                            tag.tuple_format[1:] + (tag.id,))
        self.conn.commit()

    def editOrder(self, order: Order):
        """
        Sets the values of the order in the database that has the same ID as the Order object supplied to
        have the same values as the Order object

        :param order: an Order object with an ID that exists in the database
        """
        # The order of parameters in the SQL has the ID as the last param, whereas tuple_format has it as the first;
        # this is fixed by taking the elements in tuple_format excluding the ID, then adding the ID at the end
        self.cursor.execute(f"UPDATE {self.order_tblname} SET index_ = ?, ignored = ? WHERE order_id = ?",
                            order.tuple_format[1:] + (order.id,))
        self.conn.commit()

    def addTagToProduct(self, product_id: int, tag_id: int):
        """
        Adds the tag with the ID tag_id to the product with the ID product_id, raises IntegrityError if the product or
        tag does not exist, or if the tag is already assigned to the product

        :param product_id: the ID of the product to add the tag to
        :param tag_id: the ID of the tag to be added to the product
        """
        # Get a list of all the products that have the same ID as product_id (there should be 1 if the product exists)
        products_with_id = self.cursor.execute(f"SELECT * FROM {self.products_tblname} WHERE product_id = ?", (product_id,)).fetchall()

        # Do the same for the tags with tag_id
        tags_with_id = self.cursor.execute(f"SELECT * FROM {self.tags_tblname} WHERE tag_id = ?", (tag_id,)).fetchall()

        # Raise an error if one or the other does not exist
        if len(products_with_id) == 0 or len(tags_with_id) == 0:
            raise sqlite3.IntegrityError

        # Assign the tag to the product; if already assigned, an error is automatically raised by SQLite
        self.cursor.execute(f"INSERT INTO {self.producttags_tblname}(product_id, tag_id) VALUES(?, ?)",
                            (product_id, tag_id))
        self.conn.commit()

    def delTagFromProduct(self, product_id: int, tag_id: int):
        """
        Removes the tag with the ID tag_id from the product with the ID product_id

        :param product_id: the ID of the product to remove the tag from
        :param tag_id: the ID of the tag to be removed from the product
        """
        self.cursor.execute(f"DELETE FROM {self.producttags_tblname} WHERE product_id = ? AND tag_id = ?",
                            (product_id, tag_id))
        self.conn.commit()

    def addProductToOrder(self, order_id: int, product_id: int, quantity: int):
        """
        Adds the product with the ID product_id to the order with ID order_id, at the specified quantity;
        raises IntegrityError if the order or product does not exist, or if the product is already added to the order

        :param order_id: the ID of the order ordering the product
        :param product_id: the ID of the product being ordered
        :param quantity: the quantity of the product being ordered
        """
        # Validate type of quantity argument
        if not isinstance(quantity, int):
            raise TypeError

        # Validate value of quantity
        if quantity < 1:
            raise ValueError

        # Get a list of all the orders that have the ID order_id (there should be 1 if the order exists)
        orders_with_id = self.cursor.execute(f"SELECT * FROM {self.order_tblname} WHERE order_id = ?",
                                           (order_id,)).fetchall()

        # Do the same for the products with product_id
        products_with_id = self.cursor.execute(f"SELECT * FROM {self.products_tblname} WHERE product_id = ?",
                                               (product_id,)).fetchall()

        # Raise an error if one or the other does not exist
        if len(products_with_id) == 0 or len(orders_with_id) == 0:
            raise sqlite3.IntegrityError

        # Add the product to the order; if already added, an error is automatically raised by SQLite
        self.cursor.execute(f"INSERT INTO {self.orderproducts_tblname}(order_id, product_id, quantity) VALUES(?, ?, ?)",
                            (order_id, product_id, quantity))
        self.conn.commit()

    def delProductFromOrder(self, order_id: int, product_id: int):
        """
        Removes the product with the ID product_id from the order with the ID order_id

        :param order_id: the ID of the order that the product is being removed from
        :param product_id: the ID of the product being removed from the order
        """
        self.cursor.execute(f"DELETE FROM {self.orderproducts_tblname} WHERE order_id = ? AND product_id = ?",
                            (order_id, product_id))
        self.conn.commit()

    def delProduct(self, product_id: int):
        """
        Deletes the product with the ID product_id from the database

        :param product_id: ID of the product to be deleted
        """
        # Must be deleted in the order ProductTags/OrderProducts -> OrderProducts/ProductTags -> Products to prevent
        # invalid foreign keys. sqlite3.IntegrityError may be raised if deleted from Products table first
        self.cursor.execute(f"DELETE FROM {self.producttags_tblname} WHERE product_id = ?", (product_id,))
        self.cursor.execute(f"DELETE FROM {self.orderproducts_tblname} WHERE product_id = ?", (product_id,))
        self.cursor.execute(f"DELETE FROM {self.products_tblname} WHERE product_id = ?", (product_id,))
        self.conn.commit()

    def delTag(self, tag_id: int):
        """
        Deletes the tag with the ID tag_id from the database

        :param tag_id: ID of the tag to be deleted
        """
        # Must be deleted in the order ProductTags -> Tags to prevent invalid foreign keys.
        # sqlite3.IntegrityError may be raised if deleted from Tags table first
        self.cursor.execute(f"DELETE FROM {self.producttags_tblname} WHERE tag_id = ?", (tag_id,))
        self.cursor.execute(f"DELETE FROM {self.tags_tblname} WHERE tag_id = ?", (tag_id,))
        self.conn.commit()

    def delOrder(self, order_id: int):
        """
        Deletes the order with the ID order_id from the database

        :param order_id: ID of the order to be deleted
        """
        # Must be deleted in the order OrderProducts -> Orders to prevent invalid foreign keys.
        # sqlite3.IntegrityError may be raised if deleted from Products Orders first
        self.cursor.execute(f"DELETE FROM {self.orderproducts_tblname} WHERE order_id = ?", (order_id,))
        self.cursor.execute(f"DELETE FROM {self.order_tblname} WHERE order_id = ?", (order_id,))
        self.conn.commit()

    def getItems(self, item_type, sql: str, args=()):
        """
        Selects records from the database, and encapsulates them in an object to return a list of objects

        :param item_type: a class that represents what type of object should be returned; must be Product, Tag or Order,
        else a TypeError is raised
        :param sql: the SQL SELECT statement to be executed on the database; should select all the attributes with "*".
        May raise a sqlite3.Error (or a subclass of it) if the statement is erroneous; TypeError raised if this arg is
        not a string
        :param args: arguments to be inserted into the SQL statement specified in the "sql" argument; must be tuple,
        else a TypeError is raised
        :return: a list of objects of the type specified by item_type
        """
        # Validate type of arguments
        if item_type not in (Product, Tag, Order) or not isinstance(sql, str) or not isinstance(args, tuple):
            raise TypeError

        items = self.cursor.execute(sql, args).fetchall()  # Run SQL

        item_objects = []

        for item_data in items:  # Encapsulate the item data into the required objects
            # Each item_data tuple is unpacked into the item_type constructor, then the object is added to the list
            item_objects.append(item_type(*item_data))

        return item_objects
