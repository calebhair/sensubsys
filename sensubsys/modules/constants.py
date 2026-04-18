ATTRIBUTE = "attribute"
FAMILY = "family"

TAG_EFFECTIVENESS = 4  # How effective tags are on the similarity value.
# Must be positive or else the similarity value will decrease for more similar products.

SCALE_EFFECTIVENESS = 1  # How effective similar size of products are on the similarity value.
# Must be positive or else the similarity value decreases for products that are similar.

MAX_PAST_ORDERS = 5  # How many past orders to consider; must be a positive integer.
# I will make this 5, as this makes testing easy while still covers enough past
# orders to allow for the customer to change their mind.

PAST_ORDERS_MAX_INCREASE = 3  # The maximum increase in similarity caused by past orders.
# Should be less than “MAX_PAST_ORDERS” and must be positive. I will make this 3, so that the
# actual similarity of each PS to the UP is still effective.

INSUFFICIENT_QTY_PENALTY = -5  # How much to decrease the similarity value of a PS by if not enough of the PS
# is in stock to equal or exceed the scale; must be a negative value to decrease the similarity value.
# I will make this -5, which should be enough for another PS of more suitable size
# or with enough in stock to have the highest similarity value.

MAX_PRICE_FACTOR = 1  # How many times greater the difference in price (of the UP and a PS) is
# greater than or equal to the UP price to penalise the similarity value (by the “PRICE_DIFFERENCE_PENALTY”).
# Must be positive. I will make this 1; this means if something is £2.00,
# a product £2.00 more expensive (i.e., £4.00) will be penalised, which seems reasonable.

PRICE_DIFFERENCE_PENALTY = -5  # How much to decrease the similarity value of a PS by if the “MAX_PRICE_FACTOR”
# is met or exceeded; must be a negative value to decrease the similarity value.
# I will make this -5, which should be enough for another PS with a
# more reasonable price to have the highest similarity value.
