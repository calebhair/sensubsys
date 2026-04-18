import math

from sensubsys.modules.classes import Product, Tag, Order, Database
from sensubsys.modules.constants import *


def getProductsWithTag(db: Database, tag_id: int):
    """
    Retrieves all the products that have a certain tag.

    :param db: a Database object
    :param tag_id: the ID of the tag that is assigned to the products to be returned
    :return: a list of Product objects
    """
    # Validate the type of arguments
    if not isinstance(tag_id, int):
        raise TypeError

    # Get the ID of each product that has the tag assigned to it
    product_ids = db.conn.execute("SELECT product_id FROM ProductTags WHERE tag_id = ?", (tag_id,)).fetchall()

    ps_list = []
    for product_id in product_ids:
        # Retrieve and encapsulate each product
        ps_list.append(db.getItems(Product, "SELECT * FROM Products WHERE product_id = ?", (product_id[0],))[0])

    return ps_list


def applyTagSumSimilarity(up: Product, ps_sim_values: dict):
    """
    Evaluates the similarity of the possible substitutions to the unavailable product according to attribute tags

    :param up: the unavailable product as a Product object
    :param ps_sim_values: a dictionary correlating the PS Product objects to float similarity values
    :return: the updated dictionary
    """
    # Validate the type of arguments
    if not (isinstance(up, Product) and isinstance(ps_sim_values, dict)):
        raise TypeError

    # Identify all the attribute tags of the UP
    up_tag_ids = []
    for tag in up.tags:
        # Only the attribute tags are relevant here, not family tags.
        if tag.type == "attribute":
            up_tag_ids.append(tag.id)

    # Add similarity values to each PS
    for ps in ps_sim_values.keys():

        # Initialise similarity value for each new PS
        similarity = 0

        # Consider each tag in the PS, add its value if it's also in the UP
        for tag in ps.tags:
            if tag.id in up_tag_ids:
                similarity += tag.value
            # Non-mutual tags decrease similarity value
            else:
                similarity -= tag.value / 10

        ps_sim_values[ps] += similarity * TAG_EFFECTIVENESS  # Increase similarity of PS via dict

    return ps_sim_values


def applyScaleSimilarity(up: Product, ps_sim_values: dict):
    """
    Evaluates the similarity of the possible substitutions to the unavailable product according to size of the products.
    Prioritises servings over, and volume over mass.

    :param up: the unavailable product as a Product object
    :param ps_sim_values: a dictionary correlating the PS Product objects to float similarity values
    :return: the updated dictionary
    """
    # Validate the type of arguments
    if not (isinstance(up, Product) and isinstance(ps_sim_values, dict)):
        raise TypeError

    for ps in ps_sim_values.keys():
        # Identify common scale unit, prioritising servings, then volume, finally mass.
        if up.servings > 0 and ps.servings > 0:
            up_scale = up.servings
            ps_scale = ps.servings

        elif up.volume > 0 and ps.volume > 0:
            up_scale = up.volume
            ps_scale = ps.volume

        elif up.mass > 0 and ps.mass > 0:
            up_scale = up.mass
            ps_scale = ps.mass

        else:
            continue  # No common scale identified, move on to next PS

        scale_similarity = 1 - SCALE_EFFECTIVENESS * abs((up_scale - ps_scale) / up_scale)

        ps_sim_values[ps] += scale_similarity

    return ps_sim_values


def applyPastOrderSimilarity(db: Database, ps_sim_values: dict):
    """
    Increases the similarity value of a product by as many times as it occurs, up to PAST_ORDERS_MAX_INCREASE

    :param db: a Database object
    :param ps_sim_values: a dictionary correlating the PS Product objects to float similarity values
    :return: the updated dictionary
    """
    # Validate argument types
    if not isinstance(ps_sim_values, dict):
        raise TypeError

    # Select most recent orders that are enabled
    raw_order_ids = db.cursor.execute("SELECT order_id FROM Orders WHERE ignored = FALSE ORDER BY index_ LIMIT ?",
                                      (MAX_PAST_ORDERS,))

    # Parse order IDs from a list of tuples into a list of integers
    order_ids = []
    for raw_order_id in raw_order_ids:
        order_ids.append(raw_order_id[0])

    # Determine how many times each PS appears in recent orders
    for ps in ps_sim_values.keys():

        # Initialise for each new PS
        times_ordered = 0

        # Search for presence in each recent order
        for order_id in order_ids:
            if len(db.cursor.execute("SELECT * FROM OrderProducts WHERE order_id = ? AND product_id = ?",
                                 (order_id, ps.id)).fetchall()) == 1:
                times_ordered += 1

        # Limit effect on similarity value
        if times_ordered < PAST_ORDERS_MAX_INCREASE:
            # Apply to similarity value
            ps_sim_values[ps] += times_ordered
        else:
            # Apply to similarity value
            ps_sim_values[ps] += PAST_ORDERS_MAX_INCREASE

    return ps_sim_values


def confirmQuantitySimilarity(db: Database, up: Product, ps_sim_values: dict, return_qty=False):
    """
    Penalises possible substitutions that require a quantity that is not available

    :param db: a Database object
    :param up: the unavailable product as a Product object
    :param ps_sim_values: a dictionary correlating the PS Product objects to float similarity values
    :param return_qty: set to True to return the quantity of each product needed as well as similarity
    :return: the updated dictionary if return_qty is False; if return_qty is True, a tuple containing the updated
    ps_sim_values and a dictionary correlating each PS to the quantity needed is returned
    """
    # Validate argument types
    if not (isinstance(up, Product) and isinstance(ps_sim_values, dict)):
        raise TypeError

    ps_qty_needed = dict()  # For recording required quantities

    for ps in ps_sim_values.keys():
        # Identify common scale unit, prioritising servings, then volume, finally mass.
        if up.servings > 0 and ps.servings > 0:
            up_scale = up.servings
            ps_scale = ps.servings

        elif up.volume > 0 and ps.volume > 0:
            up_scale = up.volume
            ps_scale = ps.volume

        elif up.mass > 0 and ps.mass > 0:
            up_scale = up.mass
            ps_scale = ps.mass

        else:
            continue

        # If the UP has a greater scale...
        if ps_scale < up_scale:
            # Calculate the quantity of the PS needed and the quantity in stock
            quantity_needed = math.ceil(up_scale / ps_scale)
        else:
            # todo: replace this with parameter that specifies quantity ordered
            quantity_needed = 1

        ps_stock = db.cursor.execute("SELECT stock FROM Products WHERE product_id = ?", (ps.id,)).fetchall()[0][0]

        # If not enough in stock, penalise PS similarity value
        if ps_stock < quantity_needed:
            ps_sim_values[ps] += INSUFFICIENT_QTY_PENALTY

        # Add PS and quantity required to ps_qty_needed
        ps_qty_needed[ps] = quantity_needed

    return (ps_sim_values, ps_qty_needed) if return_qty else ps_sim_values


def confirmPriceSimilarity(up: Product, ps_sim_values: dict):
    """
    Penalises possible substitutions if their price is a certain factor greater than the UP's price

    :param up: the unavailable product as a Product object
    :param ps_sim_values: a dictionary correlating the PS Product objects to float similarity values
    :return: the updated dictionary
    """
    # Validate argument types
    if not (isinstance(up, Product) and isinstance(ps_sim_values, dict)):
        raise TypeError

    for ps in ps_sim_values.keys():

        difference = abs(ps.price - up.price)
        # Penalise if difference is a factor greater than or equal to the MAX_PRICE_FACTOR
        if difference / up.price >= MAX_PRICE_FACTOR:
            ps_sim_values[ps] += PRICE_DIFFERENCE_PENALTY

    return ps_sim_values


def determineSubstitution(db: Database, up: Product, ignored_products=()):
    """
    Determines a substitution based on the state of the database, an unavailable product, and a list of products to be
    ignored.

    :param db: a Database object
    :param up: the unavailable product as a Product object - calls retrieveTags if the tags attribute is an empty list
    :param ignored_products: a list of Product objects to be ignored
    :return: a tuple containing the product to be substituted as a Product object and the quantity required
    """
    # Validate the type of arguments:
    if not isinstance(up, Product):
        raise TypeError

    # Call retrieveTags if UP object has no tags
    if len(up.tags) == 0:
        up.retrieveTags(db)

    # Determine UP family tag
    family_tag_id = -1
    for tag in up.tags:
        if tag.type == FAMILY:
            family_tag_id = tag.id

    # Get possible substitutions
    ps_list = getProductsWithTag(db, family_tag_id)
    for ps in ps_list:
        ps.retrieveTags(db)

    # Get the IDs of the products to be ignored
    ignored_product_ids = [ignored_product.id for ignored_product in ignored_products]

    # Initialise similarity values
    ps_sim_values = {}
    for ps in ps_list:
        # If the PS is not an ignored product, or the target product in question, add it to dictionary with 0 similarity
        if ps.id not in ignored_product_ids and ps.id != up.id:
            ps_sim_values[ps] = 0

    # Apply similarity algorithms
    applyTagSumSimilarity(up, ps_sim_values)
    applyScaleSimilarity(up, ps_sim_values)
    applyPastOrderSimilarity(db, ps_sim_values)
    ps_qty_needed = confirmQuantitySimilarity(db, up, ps_sim_values, True)[1]
    confirmPriceSimilarity(up, ps_sim_values)

    # Get product with the highest similarity value
    substituted = (None, 0)
    for ps in ps_sim_values.items():
        # If the similarity value of this ps > similarity value of current most similar product
        # or if this is the first ps (and so the substituted product is None), set product to be substituted.
        if ps[1] > substituted[1] or substituted[0] is None:
            substituted = ps
    #print(ps_sim_values)

    return substituted[0], ps_qty_needed[substituted[0]]
