from sensubsys.modules.classes import Product, Tag, Database
from sensubsys.modules.constants import ATTRIBUTE, FAMILY
import sqlite3

# Name, price, servings, volume, mass, url, tags
product_data_list = [["Tiger Loaf Sliced 800G", 1.40, 16, 0, 800, "https://www.tesco.com/groceries/en-GB/products/256334800", "Tiger crust, sliced, loaf shape"],
                     ["Tiger Bloomer 800G", 1.40, 16, 0, 800, "https://www.tesco.com/groceries/en-GB/products/253078439", "Tiger crust, unsliced, bloomer shape"],
                     ["Tiger Loaf Sliced 400G", 1.10, 10, 0, 400, "https://www.tesco.com/groceries/en-GB/products/263240693", "Tiger crust, sliced, loaf shape"],
                     ["Crusty White Bloomer 800G", 1.30, 16, 0, 800, "https://www.tesco.com/groceries/en-GB/products/255809114", "Crusty crust, unsliced, bloomer shape"],
                     ["Crusty White Bloomer Sliced 800G", 1.30, 16, 0, 800, "https://www.tesco.com/groceries/en-GB/products/258081283", "Crusty crust, sliced, bloomer shape"],
                     ["Tesco Crusty White Farmhouse Loaf Sliced 800G", 1.40, 16, 0, 800, "https://www.tesco.com/groceries/en-GB/products/250759508", "Crusty crust, sliced, loaf shape"],
                     ["Crusty White Sandwich Loaf Sliced 800G", 1.30, 16, 0, 800, "https://www.tesco.com/groceries/en-GB/products/258081507", "Crusty crust, sliced, loaf shape"],
                     ["Crusty White Farmhouse Loaf Sliced 400G", 1.10, 10, 0, 400, "https://www.tesco.com/groceries/en-GB/products/258081588", "Crusty crust, sliced, loaf shape"],
                     ["Kingsmill Soft White Medium Bread 800G", 1.40, 20, 0, 800, "https://www.tesco.com/groceries/en-GB/products/259804954", "Normal crust, sliced, loaf shape"],
                     ["Warburtons Sliced Tiger Bread 600G", 1.65, 16, 0, 600, "https://www.tesco.com/groceries/en-GB/products/268104801", "Tiger crust, sliced, loaf shape"],
                     ["Warburtons Medium Sliced White Bread 800G", 1.40, 20, 0, 800, "https://www.tesco.com/groceries/en-GB/products/254942325", "Normal crust, sliced, loaf shape"],
                     ["Tesco Free From Sliced White Bread 550G", 1.95, 15, 0, 550, "https://www.tesco.com/groceries/en-GB/products/276605133", "Gluten-free, wheat-free, milk-free, normal crust, sliced, loaf shape"],
                     ["Genius Gluten Free Soft White Farmhouse 535G", 3.00, 15, 0, 535, "https://www.tesco.com/groceries/en-GB/products/273949444", "Gluten-free, normal crust, sliced, loaf shape"],
                     ["Juvela Gluten Free Fresh White Loaf 400G", 2.95, 0, 0, 400, "https://www.tesco.com/groceries/en-GB/products/297747347?selectedUrl=https%3A%2F%2Fdigitalcontent.api.tesco.com%2Fv2%2Fmedia%2Fghs%2Fce1afcfe-d2b0-46cd-91a9-b880e1c07b28%2F2abf8050-c4a7-4238-a121-d307dea10c65.jpeg%3Fh%3D540%26w%3D540", "Gluten-free, normal crust, sliced, loaf shape"],
                     ["Warburtons White Loaf Gluten Free 300G", 2.20, 11, 0, 300, "https://www.tesco.com/groceries/en-GB/products/299384732", "Gluten-free, normal crust, sliced, loaf shape"],

                     ["Copella Apple Juice 1.35L", 3.00, 9, 1350, 0, "https://www.tesco.com/groceries/en-GB/products/301443833", "Apple flavour"],
                     ["Copella Apple And Elderflower Juice 1.35L", 3.00, 9, 1350, 0, "https://www.tesco.com/groceries/en-GB/products/301443856", "Apple flavour, elderflower flavour"],
                     ["Innocent Apple Juice 1.35L", 3.90, 9, 1350, 0, "https://www.tesco.com/groceries/en-GB/products/272489114", "Apple flavour"],
                     ["Innocent Apple Juice 900Ml", 3.00, 6, 900, 0, "https://www.tesco.com/groceries/en-GB/products/268219251", "Apple flavour"],
                     ["Tesco Pressed Apple Juice Not From Concentrate 1 Litre", 1.70, 6, 1000, 0, "https://www.tesco.com/groceries/en-GB/products/276956270", "Apple flavour"],
                     ["Tropicana Pressed Apple Juice 900Ml", 2.75, 6, 900, 0, "https://www.tesco.com/groceries/en-GB/products/311797243", "Apple flavour"],
                     ["Tesco Apple, Lemon & Ginger Juice 1L", 1.70, 6, 1000, 0, "https://www.tesco.com/groceries/en-GB/products/306801166", "Apple flavour, lemon flavour, and ginger flavour"],
                     ["Innocent Orange Juice Smooth 1.35L", 3.90, 9, 1350, 0, "https://www.tesco.com/groceries/en-GB/products/271400233", "Orange flavour, no bits"],
                     ["Tropicana Smooth Orange Juice With No Juicy Bits 1.7L", 4.40, 12, 1700, 0, "https://www.tesco.com/groceries/en-GB/products/311675157", "Orange flavour, no bits"],
                     ["Tropicana Original Orange Juice With Juicy Bits 1.7L", 4.40, 12, 1700, 0, "https://www.tesco.com/groceries/en-GB/products/311792473", "Orange flavour, bits"],
                     ["Tropicana Smooth Orange Juice 900Ml", 2.75, 6, 900, 0, "https://www.tesco.com/groceries/en-GB/products/311268187", "Orange flavour, no bits"],
                     ["Tropicana Original Orange With Juicy Bits 900Ml", 2.75, 6, 900, 0, "https://www.tesco.com/groceries/en-GB/products/311673277", "Orange flavour, bits"],
                     ["Tesco 100% Pure Squeezed Orange Juice Smooth Not From Concentrate 1L", 1.70, 6, 1000, 0, "https://www.tesco.com/groceries/en-GB/products/259151850", "Orange flavour, no bits"],
                     ["Tesco Orange Juice With Bits Not From Concentrate 1L", 1.70, 6, 1000, 0, "https://www.tesco.com/groceries/en-GB/products/258997144", "Orange flavour, bits"],
                     ["Innocent Tropical Juice 1.35 Litres", 3.90, 9, 1350, 0, "https://www.tesco.com/groceries/en-GB/products/276685837", "Tropical flavour"],
                     ["Tropicana Tropical Juice 850Ml", 2.75, 6, 850, 0, "https://www.tesco.com/groceries/en-GB/products/287295032", "Tropical flavour"],

                     ["Tesco Breaded Chicken Goujons 540G", 3.95, 3, 0, 540, "https://www.tesco.com/groceries/en-GB/products/285091909", "Breaded, strips"],
                     ["Tesco Finest Roasted Garlic Chicken Kiev With Salted Butter 385G", 4.80, 2, 0, 385, "https://www.tesco.com/groceries/en-GB/products/309198897", "Breaded, kiev, garlic flavoured"],
                     ["Tesco Finest Crispy Katsu Chicken Tenders 305G", 3.70, 2, 0, 305, "https://www.tesco.com/groceries/en-GB/products/306822918", "Breaded, strips"],
                     ["Tesco Roast In Bag Whole Chicken Butter 1.50Kg", 5.80, 6, 0, 1500, "https://www.tesco.com/groceries/en-GB/products/275455524", "Whole"],
                     ["Tesco Whole Chicken Extra Large 1.9Kg - 2.3Kg", 5.50, 0, 0, 2200, "https://www.tesco.com/groceries/en-GB/products/292277755", "Whole"],
                     ["Willow Farm Whole Chicken 1.2Kg - 1.6Kg", 3.56, 5, 0, 1400, "https://www.tesco.com/groceries/en-GB/products/304404069", "Whole"],
                     ["Tesco Finest British Cornfed Free Range Whole Chicken", 10.23, 0, 0, 1650, "https://www.tesco.com/groceries/en-GB/products/276054144", "Whole"],
                     ["Tesco Roast In Bag Whole Chicken Pork Sage And Onion Stuffed 1.5Kg", 5.80, 6, 0, 1500, "https://www.tesco.com/groceries/en-GB/products/275461706", "Whole, stuffed"],
                     ["Tesco 2 Cheese & Bacon Chicken Kiev 260G", 2.70, 2, 0, 260, "https://www.tesco.com/groceries/en-GB/products/304406482", "Breaded, kiev, cheese and bacon flavoured"],
                     ["Tesco British Chicken Thigh Fillets 600G", 4.55, 5, 0, 600, "https://www.tesco.com/groceries/en-GB/products/288661225", "Fillets"],
                     ["Tesco Breaded Chicken Goujons 270G", 2.60, 3, 0, 270, "https://www.tesco.com/groceries/en-GB/products/279935929", "Breaded, strips"],
                     ["Tesco Chicken Tempura Mini Fillets 305G", 3.35, 2, 0, 305, "https://www.tesco.com/groceries/en-GB/products/309487808", "Battered, fillets"],
                     ["Tesco 4 Breaded Chicken Steaks 505G", 3.55, 4, 0, 505, "https://www.tesco.com/groceries/en-GB/products/264567506", "Breaded, fillets"],
                     ["Tesco British Chicken Thigh Fillets 1Kg", 6.00, 8, 0, 1000, "https://www.tesco.com/groceries/en-GB/products/304380429", "Fillet"],
                     ["Tesco British Diced Chicken Breast 650G", 5.30, 5, 0, 650, "https://www.tesco.com/groceries/en-GB/products/304405349", "Diced"],
                     ["Tesco British Diced Chicken Breast 400G", 3.50, 3, 0, 400, "https://www.tesco.com/groceries/en-GB/products/304404328", "Diced"],
                     ["Tesco Mini Chicken Fillets 650G", 5.30, 5, 0, 650, "https://www.tesco.com/groceries/en-GB/products/304410539", "Fillets"],
                     ["Tesco British Chicken Breast Mini Fillets 400G", 3.50, 3, 0, 400, "https://www.tesco.com/groceries/en-GB/products/304368923", "Fillets"],
                     ["Tesco 2 Chicken Breast Garlic Kievs 375G", 3.75, 2, 0, 375, "https://www.tesco.com/groceries/en-GB/products/250057066", "Breaded, kiev, garlic flavoured"],
                     ["Willow Farm Chicken Drumsticks 900G - 1.2Kg", 2.61, 6, 0, 1050, "https://www.tesco.com/groceries/en-GB/products/304396555", "Drumsticks"],
                     ["Tesco Chicken Drumsticks 2Kg", 4.30, 4, 0, 2000, "https://www.tesco.com/groceries/en-GB/products/306820961", "Drumsticks"],
                     ["Tesco Southern Fried Chicken Thighs & Drumsticks 800G", 3.75, 4, 0, 800, "https://www.tesco.com/groceries/en-GB/products/304406171", "Drumsticks, southern fried"]
                     ]

tag_data_list = [
    ["tiger crust", ATTRIBUTE, 1],
    ["crusty crust", ATTRIBUTE, 1],
    ["normal crust", ATTRIBUTE, 1],
    ["sliced", ATTRIBUTE, 0.5],
    ["unsliced", ATTRIBUTE, 0.5],
    ["loaf shape", ATTRIBUTE, 1],
    ["bloomer shape", ATTRIBUTE, 1],
    ["gluten-free", ATTRIBUTE, 10],
    ["wheat-free", ATTRIBUTE, 10],
    ["milk-free", ATTRIBUTE, 10],
    ["apple flavour", ATTRIBUTE, 2],
    ["elderflower flavour", ATTRIBUTE, 2],
    ["lemon flavour", ATTRIBUTE, 2],
    ["ginger flavour", ATTRIBUTE, 2],
    ["orange flavour", ATTRIBUTE, 2],
    ["tropical flavour", ATTRIBUTE, 2],
    ["no bits", ATTRIBUTE, 0.5],
    ["bits", ATTRIBUTE, 0.5],
    ["breaded", ATTRIBUTE, 1],
    ["battered", ATTRIBUTE, 1],
    ["strips", ATTRIBUTE, 2],
    ["kiev", ATTRIBUTE, 2],
    ["whole", ATTRIBUTE, 2],
    ["fillet", ATTRIBUTE, 2],
    ["diced", ATTRIBUTE, 2],
    ["drumsticks", ATTRIBUTE, 2],
    ["garlic flavoured", ATTRIBUTE, 1],
    ["cheese and bacon flavoured", ATTRIBUTE, 1],
    ["stuffed", ATTRIBUTE, 1],
    ["southern fried", ATTRIBUTE, 1],

    ["white bread", FAMILY, 0],
    ["fresh juice", FAMILY, 0],
    ["fresh chicken", FAMILY, 0],
]

# Connect to database and store connection Database object
conn = sqlite3.connect("/Users/calebhair/Documents/School/A-Level/Computer Science/NEA/Project/SenSubSys/sensubsys/database.db")
db = Database(conn, "Products", "Tags", "Orders", "ProductTags", "OrderProducts")

products = []
tags = []

# Encapsulate product data into Product objects
for i, product_data in enumerate(product_data_list):
    product_obj = Product(i, product_data[0], product_data[1], product_data[2], product_data[3], product_data[4], 5, product_data[5])
    products.append(product_obj)

# Encapsulate tag data into Tag objects
for i, tag_data in enumerate(tag_data_list):
    tag_obj = Tag(i, tag_data[0], tag_data[1], tag_data[2])
    tags.append(tag_obj)

# Add products and tags to database
db.addProducts(products)
db.addTags(tags)

# Assign tags to products
for i, product in enumerate(products):
    tag_names_to_assign = product_data_list[i][6].lower().split(", ")

    # Make a list of the IDs of the tags
    tag_ids_to_assign = []
    for tag in tags:
        if tag.name in tag_names_to_assign:
            tag_ids_to_assign.append(tag.id)

    # Establish connection between tags and products
    for tag_id_to_assign in tag_ids_to_assign:
        db.addTagToProduct(product.id, tag_id_to_assign)
