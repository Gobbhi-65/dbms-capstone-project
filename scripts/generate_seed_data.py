"""Deterministic seed generator for MySQL (sql/seed.sql) and MongoDB (mongodb/menu_details.json)."""

from __future__ import annotations

import json
import random
from datetime import datetime, timedelta
from pathlib import Path

SEED = 42
rng = random.Random(SEED)

ROOT = Path(__file__).resolve().parent.parent
SQL_PATH = ROOT / "sql" / "seed.sql"
MONGO_JSON_PATH = ROOT / "mongodb" / "menu_details.json"

CITIES = [
    ("New York", "100"),
    ("San Francisco", "941"),
    ("Chicago", "606"),
    ("Austin", "787"),
    ("Seattle", "981"),
    ("Boston", "021"),
    ("Los Angeles", "900"),
    ("Denver", "802"),
]

CUISINES = [
    "Italian",
    "Indian",
    "Mexican",
    "Japanese",
    "American",
    "Chinese",
    "Thai",
    "Mediterranean",
    "Korean",
    "Continental",
]

CATEGORIES = [
    (1, "Starters & Appetizers", "Small plates, shareables, soups, and crispy starters"),
    (2, "Pizzas & Flatbreads", "Artisanal wood-fired pizzas and stone-baked flatbreads"),
    (3, "Burgers & Sandwiches", "Gourmet smash burgers, melts, and toasted paninis"),
    (4, "Curries & Mains", "Slow-simmered gravies, classic entrees, and signature mains"),
    (5, "Biryani & Rice Bowls", "Aromatic layered rice dishes, poke bowls, and risottos"),
    (6, "Noodles & Pasta", "Hand-pulled noodles, ramen, and house-made pasta"),
    (7, "Tacos & Wraps", "Street-style tacos, burritos, and Mediterranean wraps"),
    (8, "Tandoor & Grills", "Charcoal-grilled skewers, steaks, and smoky platters"),
    (9, "Salads & Healthy", "Nutrient-dense grain bowls, greens, and keto plates"),
    (10, "Desserts & Bakery", "Warm pastries, gelato, cheesecakes, and sweet finishes"),
    (11, "Beverages & Shakes", "Craft sodas, cold brews, lassis, and thick shakes"),
    (12, "Breakfast & Combos", "All-day brunch classics and curated value meal combos"),
]

FLAGSHIP_RESTAURANTS = [
    ("Saffron & Ember Kitchen", "Indian", "New York", 4.85, 28),
    ("Napoli Woodfire Trattoria", "Italian", "New York", 4.78, 22),
    ("Sakura Umami House", "Japanese", "San Francisco", 4.88, 24),
    ("Taco Mercado Cantina", "Mexican", "Austin", 4.72, 18),
    ("Iron Skillet Burger Co.", "American", "Chicago", 4.65, 20),
    ("Jade Dragon Wok & Noodle", "Chinese", "Seattle", 4.69, 21),
    ("Lotus Thai Street Kitchen", "Thai", "Boston", 4.76, 23),
    ("Olive & Fig Mezze", "Mediterranean", "Los Angeles", 4.81, 22),
    ("Seoul Fire BBQ", "Korean", "San Francisco", 4.84, 26),
    ("Bistro Belle Vue", "Continental", "Chicago", 4.62, 30),
    ("Bombay Spice Pavilion", "Indian", "San Francisco", 4.74, 27),
    ("Roma Mia Osteria", "Italian", "Boston", 4.71, 24),
    ("Kyoto Ramen Lab", "Japanese", "Seattle", 4.79, 19),
    ("Verde Agave Grill", "Mexican", "Denver", 4.68, 20),
    ("Union Square Smokehouse", "American", "New York", 4.73, 25),
    ("Golden Bamboo Dim Sum", "Chinese", "Los Angeles", 4.66, 22),
    ("Bangkok Basil Bistro", "Thai", "Austin", 4.75, 21),
    ("Aegean Sun Kitchen", "Mediterranean", "Denver", 4.70, 23),
    ("Gangnam Crisp & Grill", "Korean", "Chicago", 4.64, 24),
    ("Harborfront Brasserie", "Continental", "Seattle", 4.67, 29),
]

RESTAURANT_PREFIXES = [
    "Urban", "Copper", "Velvet", "Cedar", "Crimson", "Golden", "Maple", "Silver",
    "Coastal", "Highland", "Heritage", "Artisan", "Bistro", "Craft", "Savory", "Ember",
    "Sunlit", "Grand", "Blue", "Emerald",
]
RESTAURANT_SUFFIXES = [
    "Kitchen", "Table", "Grill", "House", "Eatery", "Pantry", "Corner", "Tavern",
    "Lounge", "Palate", "Oven", "Spoon", "Garden", "Fork", "Nook", "Terrace",
]

FIRST_NAMES = [
    "Aarav", "Maya", "Liam", "Sophia", "Noah", "Olivia", "Ethan", "Emma", "Lucas", "Ava",
    "Mason", "Isabella", "Logan", "Mia", "Elijah", "Charlotte", "Daniel", "Amelia", "James", "Harper",
    "Rohan", "Priya", "Chloe", "Benjamin", "Zoe", "Henry", "Nadia", "Samuel", "Elena", "Kabir",
]
LAST_NAMES = [
    "Patel", "Smith", "Johnson", "Williams", "Brown", "Garcia", "Miller", "Davis", "Martinez", "Lopez",
    "Wilson", "Anderson", "Taylor", "Thomas", "Moore", "Jackson", "Lee", "Perez", "White", "Harris",
    "Sharma", "Kapoor", "Kim", "Chen", "Nguyen", "Brooks", "Bennett", "Foster", "Rivera", "Hayes",
]
STREET_NAMES = [
    "Market St", "Broadway", "Oak Ave", "Pine Blvd", "Cedar Ln", "Maple Dr", "Lexington Ave",
    "Valencia St", "Congress Ave", "Wabash Ave", "Pike St", "Boylston St", "Sunset Blvd", "Blake St",
]

PARTNERS = [
    ("Marcus Vance", "+1-555-810-1001"),
    ("Elena Rostova", "+1-555-810-1002"),
    ("Devon Brooks", "+1-555-810-1003"),
    ("Tariq Al-Mansoor", "+1-555-810-1004"),
    ("Hannah Cho", "+1-555-810-1005"),
    ("Carlos Mendez", "+1-555-810-1006"),
    ("Vikram Nair", "+1-555-810-1007"),
    ("Liam O'Connor", "+1-555-810-1008"),
    ("Nia Washington", "+1-555-810-1009"),
    ("Sora Takahashi", "+1-555-810-1010"),
]

# Dish templates by cuisine: (name, category_id, base_price, is_veg, desc, ingredients, allergens, tags, spice)
DISH_CATALOG = {
    "Italian": [
        ("Truffle Mushroom Margherita", 2, 16.50, 1, "San Marzano tomato, fior di latte, wild mushrooms, truffle oil",
         ["san marzano tomato", "mozzarella", "cremini mushroom", "truffle oil", "basil"], ["dairy", "gluten"], ["vegetarian"], "none"),
        ("Spicy Diavola Pepperoni", 2, 18.00, 0, "Crispy cup pepperoni, Calabrian chili honey, provolone",
         ["artisan dough", "cup pepperoni", "calabrian chili", "provolone", "oregano"], ["dairy", "gluten"], ["high-protein"], "hot"),
        ("Cacio e Pepe Tonnarelli", 6, 17.25, 1, "Fresh egg pasta tossed in aged Pecorino Romano and cracked pepper",
         ["tonnarelli pasta", "pecorino romano", "black pepper", "butter"], ["dairy", "gluten", "eggs"], ["vegetarian"], "mild"),
        ("Burrata & Heirloom Bruschetta", 1, 13.50, 1, "Creamy Pugliese burrata over charred sourdough with balsamic glaze",
         ["burrata", "heirloom tomato", "sourdough", "olive oil", "balsamic"], ["dairy", "gluten"], ["vegetarian"], "none"),
        ("Herb Roasted Chicken Parmigiana", 4, 21.00, 0, "Crispy breaded chicken breast, marinara, melted fontina",
         ["chicken breast", "marinara", "fontina", "parmesan", "breadcrumbs"], ["dairy", "gluten", "eggs"], ["high-protein"], "none"),
        ("Pesto Genovese Gnocchi", 6, 16.75, 1, "Pillow-soft potato gnocchi in basil pine-nut pesto",
         ["potato gnocchi", "sweet basil", "pine nuts", "parmesan", "garlic"], ["dairy", "gluten", "nuts"], ["vegetarian"], "none"),
        ("Arugula & Citrus Quinoa Salad", 9, 14.00, 1, "Baby arugula, blood orange, shaved fennel, toasted almonds",
         ["arugula", "quinoa", "blood orange", "fennel", "almonds"], ["nuts"], ["vegan", "gluten-free"], "none"),
        ("Classic Espresso Tiramisu", 10, 9.50, 1, "Mascarpone sabayon layered with espresso-soaked savoiardi",
         ["mascarpone", "espresso", "ladyfingers", "cocoa powder", "sugar"], ["dairy", "gluten", "eggs"], ["vegetarian"], "none"),
        ("Sicilian Blood Orange Soda", 11, 5.25, 1, "Sparkling Sicilian citrus soda with rosemary sprig",
         ["blood orange juice", "sparkling water", "cane sugar", "rosemary"], [], ["vegan", "gluten-free"], "none"),
        ("Italian Focaccia Breakfast Melt", 12, 12.90, 1, "Rosemary focaccia, roasted peppers, provolone, soft egg",
         ["focaccia", "provolone", "roasted bell pepper", "egg"], ["dairy", "gluten", "eggs"], ["vegetarian"], "none"),
    ],
    "Indian": [
        ("Old Delhi Butter Chicken", 4, 18.50, 0, "Charcoal-grilled chicken tikka simmered in velvety tomato fenugreek gravy",
         ["chicken tikka", "tomato puree", "cream", "butter", "kasuri methi", "garam masala"], ["dairy"], ["gluten-free", "halal", "high-protein"], "mild"),
        ("Hyderabadi Dum Biryani", 5, 19.25, 0, "Saffron-infused basmati rice slow-cooked with spiced tender lamb",
         ["aged basmati", "lamb", "saffron", "caramelized onion", "mint", "ghee"], ["dairy"], ["gluten-free", "halal"], "medium"),
        ("Paneer Tikka Masala", 4, 16.75, 1, "Tandoor-charred cottage cheese cubes in spiced onion-tomato masala",
         ["paneer", "onion", "tomato", "cashew paste", "ginger", "turmeric"], ["dairy", "nuts"], ["vegetarian", "gluten-free"], "medium"),
        ("Crispy Punjabi Samosa Trio", 1, 8.95, 1, "Flaky pastry stuffed with spiced potatoes, peas, and tamarind chutney",
         ["wheat pastry", "potato", "green peas", "cumin", "coriander", "tamarind"], ["gluten"], ["vegan"], "mild"),
        ("Smoky Tandoori Lamb Chops", 8, 24.50, 0, "Yogurt and Kashmiri chili marinated chops charred in clay oven",
         ["lamb chops", "greek yogurt", "kashmiri chili", "garlic", "ginger"], ["dairy"], ["gluten-free", "keto", "high-protein", "halal"], "hot"),
        ("Malabar Coconut Veg Curry", 4, 15.50, 1, "Seasonal vegetables poached in roasted coconut and curry leaf broth",
         ["coconut milk", "curry leaves", "mustard seeds", "sweet potato", "green beans"], [], ["vegan", "gluten-free"], "medium"),
        ("Kathi Roll Chicken Wrap", 7, 13.75, 0, "Flaky paratha rolled with spiced chicken seekh and pickled onions",
         ["paratha", "chicken seekh", "red onion", "mint chutney", "chaat masala"], ["gluten", "dairy"], ["halal"], "medium"),
        ("Kachumber Chickpea Protein Salad", 9, 11.95, 1, "Sprouted chickpeas, cucumber, pomegranate, roasted cumin dressing",
         ["chickpeas", "cucumber", "tomato", "pomegranate", "lemon", "cumin"], [], ["vegan", "gluten-free", "high-protein"], "mild"),
        ("Saffron Pistachio Rasmalai", 10, 8.25, 1, "Chilled milk dumplings steeped in cardamom saffron cream",
         ["milk solids", "saffron", "cardamom", "pistachio", "sugar"], ["dairy", "nuts"], ["vegetarian", "gluten-free"], "none"),
        ("Alphonso Mango Lassi", 11, 6.25, 1, "Whipped probiotic yogurt blended with sweet Alphonso mango pulp",
         ["yogurt", "alphonso mango", "cardamom", "honey"], ["dairy"], ["vegetarian", "gluten-free"], "none"),
    ],
    "Mexican": [
        ("Birria Quesatacos Trio", 7, 16.25, 0, "Crispy dipped corn tortillas with braised beef, Oaxaca cheese & consomme",
         ["corn tortilla", "braised beef", "oaxaca cheese", "guajillo chili", "cilantro"], ["dairy"], ["gluten-free", "high-protein"], "medium"),
        ("Chipotle Jackfruit Burrito Bowl", 5, 14.50, 1, "Cilantro-lime rice, smoky jackfruit, black beans, roasted corn",
         ["jasmine rice", "jackfruit", "black beans", "sweet corn", "avocado", "chipotle"], [], ["vegan", "gluten-free"], "medium"),
        ("Tableside Guacamole & Totopos", 1, 10.50, 1, "Hand-mashed Hass avocado, jalapeno, lime, warm sea-salt chips",
         ["hass avocado", "jalapeno", "lime", "cilantro", "corn chips"], [], ["vegan", "gluten-free"], "mild"),
        ("Carne Asada Flame Grill", 8, 22.75, 0, "Citrus-marinated flank steak with charred scallions and salsa verde",
         ["flank steak", "lime", "orange", "scallions", "tomatillo"], [], ["gluten-free", "keto", "high-protein"], "medium"),
        ("Baja Crispy Fish Tacos", 7, 15.95, 0, "Beer-battered cod, cabbage slaw, chipotle crema on warm tortillas",
         ["pacific cod", "flour tortilla", "red cabbage", "chipotle crema", "lime"], ["gluten", "dairy"], [], "mild"),
        ("Elote Street Corn Flatbread", 2, 13.75, 1, "Charred sweet corn, cotija cheese, tajin, lime crema",
         ["flatbread", "sweet corn", "cotija cheese", "tajin", "cilantro"], ["dairy", "gluten"], ["vegetarian"], "mild"),
        ("Southwest Keto Steak Salad", 9, 16.90, 0, "Romaine, grilled steak, avocado, queso fresco, pepitas",
         ["romaine", "grilled steak", "avocado", "queso fresco", "pumpkin seeds"], ["dairy"], ["gluten-free", "keto", "high-protein"], "mild"),
        ("Cinnamon Cajeta Churros", 10, 8.75, 1, "Crisp fluted pastry dusted in cinnamon sugar with caramel dip",
         ["wheat flour", "butter", "cinnamon", "cajeta caramel", "sugar"], ["gluten", "dairy", "eggs"], ["vegetarian"], "none"),
        ("Hibiscus Agua Fresca", 11, 5.50, 1, "Chilled jamaica flower infusion with fresh lime",
         ["dried hibiscus", "cane sugar", "lime juice", "water"], [], ["vegan", "gluten-free"], "none"),
        ("Huevos Rancheros Brunch Plate", 12, 13.95, 1, "Crispy tortillas, poached eggs, ranchero salsa, queso",
         ["corn tortilla", "eggs", "ranchero salsa", "black beans", "queso"], ["eggs", "dairy"], ["vegetarian", "gluten-free"], "medium"),
    ],
    "Japanese": [
        ("Tonkotsu Black Garlic Ramen", 6, 17.95, 0, "18-hour pork bone broth, chashu, ajitama egg, charred garlic oil",
         ["ramen noodles", "pork broth", "chashu pork", "soft egg", "black garlic oil", "nori"], ["gluten", "eggs", "soy"], ["high-protein"], "mild"),
        ("Spicy Tuna Crispy Rice", 1, 14.75, 0, "Pan-seared sushi rice topped with sashimi tuna and serrano",
         ["sushi rice", "yellowfin tuna", "spicy mayo", "serrano pepper", "soy glaze"], ["soy", "eggs"], ["gluten-free"], "hot"),
        ("Salmon Teriyaki Donburi Bowl", 5, 18.50, 0, "Glazed Atlantic salmon over steamed koshihikari rice and edamame",
         ["atlantic salmon", "sushi rice", "teriyaki glaze", "edamame", "sesame"], ["soy"], ["high-protein"], "none"),
        ("Crispy Tofu Miso Ramen", 6, 15.75, 1, "Rich white miso tare, crispy organic tofu, shiitake, bamboo shoots",
         ["ramen noodles", "white miso", "tofu", "shiitake mushroom", "scallion"], ["soy", "gluten"], ["vegan"], "mild"),
        ("Robata Yakitori Skewers", 8, 15.25, 0, "Binchotan-grilled chicken thigh skewers brushed with tare glaze",
         ["chicken thigh", "tare soy glaze", "leek", "sansho pepper"], ["soy", "gluten"], ["high-protein"], "none"),
        ("Wagyu Katsu Sando", 3, 23.50, 0, "Crispy panko breaded beef cutlet on milk bread with tonkatsu sauce",
         ["beef cutlet", "milk bread", "panko", "tonkatsu sauce", "cabbage"], ["gluten", "dairy", "eggs", "soy"], ["high-protein"], "none"),
        ("Seaweed & Sesame Edamame Salad", 9, 11.50, 1, "Wakame seaweed, steamed edamame, yuzu sesame vinaigrette",
         ["wakame", "edamame", "yuzu juice", "sesame oil", "cucumber"], ["soy"], ["vegan", "gluten-free"], "none"),
        ("Uji Matcha Basque Cheesecake", 10, 10.25, 1, "Caramelized Japanese green tea cheesecake with whipped cream",
         ["cream cheese", "uji matcha", "heavy cream", "eggs", "sugar"], ["dairy", "eggs"], ["vegetarian", "gluten-free"], "none"),
        ("Yuzu Sparkling Tonic", 11, 5.75, 1, "Bright Japanese yuzu citrus over crushed ice and soda",
         ["yuzu juice", "sparkling water", "agave"], [], ["vegan", "gluten-free"], "none"),
        ("Tamagoyaki Bento Breakfast", 12, 14.25, 0, "Rolled Japanese omelet, grilled mackerel, miso soup, rice",
         ["eggs", "mackerel", "miso paste", "rice", "nori"], ["eggs", "soy"], ["high-protein"], "none"),
    ],
    "American": [
        ("Double Wagyu Smash Burger", 3, 17.50, 0, "Two seared patties, aged cheddar, caramelized onions, house sauce",
         ["wagyu beef", "brioche bun", "aged cheddar", "onion", "pickles"], ["gluten", "dairy", "eggs"], ["high-protein"], "none"),
        ("Nashville Hot Chicken Sandwich", 3, 15.75, 0, "Buttermilk fried chicken glazed in cayenne oil with dill slaw",
         ["chicken breast", "brioche bun", "cayenne oil", "buttermilk", "slaw"], ["gluten", "dairy", "eggs"], ["high-protein"], "extra-hot"),
        ("Truffle Parmesan Loaded Fries", 1, 9.75, 1, "Hand-cut Kennebec fries tossed in white truffle oil and herbs",
         ["kennebec potatoes", "parmesan", "truffle oil", "parsley"], ["dairy"], ["vegetarian", "gluten-free"], "none"),
        ("Hickory Smoked Brisket Platter", 8, 25.00, 0, "12-hour oak-smoked beef brisket with house espresso BBQ glaze",
         ["beef brisket", "espresso bbq rub", "apple cider vinegar", "black pepper"], [], ["gluten-free", "high-protein"], "mild"),
        ("Beyond Plant-Based Melt", 3, 15.25, 1, "Seared plant patty, vegan gouda, roasted garlic aioli on sourdough",
         ["plant patty", "sourdough", "vegan gouda", "garlic", "tomato"], ["gluten", "soy"], ["vegan"], "none"),
        ("Cobb Avocado Keto Bowl", 9, 16.50, 0, "Grilled chicken, avocado, soft egg, turkey bacon, blue cheese",
         ["chicken breast", "avocado", "egg", "blue cheese", "romaine"], ["dairy", "eggs"], ["gluten-free", "keto", "high-protein"], "none"),
        ("BBQ Pulled Pork Flatbread", 2, 15.95, 0, "Slow-roasted pork shoulder, pickled jalapenos, smoked mozzarella",
         ["flatbread", "pulled pork", "mozzarella", "jalapeno", "bbq sauce"], ["gluten", "dairy"], ["high-protein"], "medium"),
        ("Warm Salted Caramel Skillet Cookie", 10, 9.95, 1, "Gooey chocolate chunk cookie topped with vanilla bean gelato",
         ["wheat flour", "butter", "dark chocolate", "vanilla gelato", "sea salt"], ["gluten", "dairy", "eggs"], ["vegetarian"], "none"),
        ("Bourbon Vanilla Craft Shake", 11, 7.50, 1, "Hand-spun Madagascar vanilla ice cream with whipped cream",
         ["vanilla ice cream", "whole milk", "madagascar vanilla"], ["dairy"], ["vegetarian", "gluten-free"], "none"),
        ("Buttermilk Waffle & Tenders Combo", 12, 16.95, 0, "Belgian waffle, crispy chicken tenders, spiced maple butter",
         ["waffle batter", "chicken tenders", "maple syrup", "butter"], ["gluten", "dairy", "eggs"], [], "mild"),
    ],
    "Chinese": [
        ("Sichuan Kung Pao Chicken", 4, 16.50, 0, "Wok-seared chicken, roasted peanuts, Sichuan peppercorns, dried chilies",
         ["chicken thigh", "peanuts", "sichuan peppercorn", "soy sauce", "scallions"], ["nuts", "soy", "gluten"], ["high-protein"], "hot"),
        ("Hand-Pulled Dan Dan Noodles", 6, 14.95, 0, "Springy wheat noodles in sesame chili oil with minced pork",
         ["wheat noodles", "sesame paste", "chili oil", "minced pork", "bok choy"], ["gluten", "soy"], [], "hot"),
        ("Crystal Shrimp Har Gow Dumplings", 1, 11.75, 0, "Steamed translucent dumplings stuffed with wild prawn and bamboo",
         ["shrimp", "wheat starch", "bamboo shoots", "sesame oil"], ["shellfish", "gluten"], ["high-protein"], "none"),
        ("Mapo Tofu Claypot (Vegan)", 4, 14.25, 1, "Silken tofu braised in fermented black bean and chili garlic sauce",
         ["silken tofu", "fermented black beans", "chili paste", "shiitake", "scallion"], ["soy"], ["vegan"], "hot"),
        ("Wok-Charred Yangzhou Fried Rice", 5, 13.95, 0, "Jasmine rice tossed with shrimp, char siu, egg, and sweet peas",
         ["jasmine rice", "shrimp", "egg", "green peas", "soy sauce"], ["shellfish", "eggs", "soy"], ["high-protein"], "none"),
        ("Crispy Sesame Cauliflower Bites", 1, 11.25, 1, "Tempura cauliflower tossed in ginger-garlic tangy glaze",
         ["cauliflower", "ginger", "garlic", "rice vinegar", "sesame seeds"], ["gluten", "soy"], ["vegan"], "mild"),
        ("Peking Duck Bao Wraps", 7, 17.50, 0, "Steamed lotus buns filled with crispy roast duck and hoisin",
         ["roast duck", "steamed bun", "hoisin sauce", "cucumber", "scallion"], ["gluten", "soy"], [], "none"),
        ("Chilled Cucumber & Wood Ear Salad", 9, 9.75, 1, "Smashed Persian cucumber in aged black vinegar and garlic",
         ["cucumber", "wood ear mushroom", "black vinegar", "garlic", "chili oil"], ["soy"], ["vegan", "gluten-free"], "mild"),
        ("Black Sesame Mango Pudding", 10, 7.95, 1, "Silky chilled mango custard topped with toasted black sesame",
         ["mango puree", "coconut cream", "agar", "black sesame"], [], ["vegan", "gluten-free"], "none"),
        ("Lychee Oolong Iced Tea", 11, 5.25, 1, "Cold-brewed Taiwanese oolong shaken with sweet lychee nectar",
         ["oolong tea", "lychee nectar", "ice"], [], ["vegan", "gluten-free"], "none"),
    ],
    "Thai": [
        ("Bangkok Street Pad Thai", 6, 15.75, 0, "Tamarind wok-fried rice noodles, tiger prawns, crushed peanuts, lime",
         ["rice noodles", "tiger prawns", "tamarind", "peanuts", "bean sprouts", "egg"], ["shellfish", "nuts", "eggs"], ["gluten-free", "high-protein"], "mild"),
        ("Emerald Green Curry Chicken", 4, 16.95, 0, "Thai eggplant, bamboo shoots, sweet basil in coconut green chili curry",
         ["chicken breast", "coconut milk", "green curry paste", "thai basil", "eggplant"], [], ["gluten-free", "high-protein"], "hot"),
        ("Crispy Thai Spring Rolls", 1, 9.25, 1, "Golden rice-paper rolls with glass noodles and sweet chili plum dip",
         ["glass noodles", "cabbage", "carrot", "shiitake", "rice wrapper"], ["soy"], ["vegan"], "none"),
        ("Drunken Basil Tofu Noodles", 6, 14.50, 1, "Wide rice noodles seared with bird's eye chili, crispy tofu, holy basil",
         ["wide rice noodles", "tofu", "holy basil", "bird eye chili", "tamari"], ["soy"], ["vegan", "gluten-free"], "extra-hot"),
        ("Pineapple Cashew Fried Rice", 5, 15.25, 1, "Turmeric jasmine rice with sweet pineapple, roasted cashews, raisins",
         ["jasmine rice", "pineapple", "cashews", "turmeric", "scallions"], ["nuts"], ["vegan", "gluten-free"], "none"),
        ("Crying Tiger Grilled Ribeye", 8, 23.95, 0, "Char-grilled Thai spiced steak with toasted rice jaew dipping sauce",
         ["ribeye steak", "toasted rice", "lime", "chili flakes", "cilantro"], [], ["gluten-free", "keto", "high-protein"], "hot"),
        ("Som Tum Green Papaya Salad", 9, 11.75, 1, "Shredded green papaya, cherry tomatoes, long beans, crushed peanuts",
         ["green papaya", "cherry tomato", "green beans", "peanuts", "lime"], ["nuts"], ["gluten-free"], "hot"),
        ("Mango Sticky Rice Warm", 10, 9.25, 1, "Sweet glutinous rice drizzled with salted coconut cream and mango",
         ["glutinous rice", "coconut milk", "ripe mango", "palm sugar", "sesame"], [], ["vegan", "gluten-free"], "none"),
        ("Classic Thai Iced Tea", 11, 5.50, 1, "Spiced Ceylon tea brewed strong over ice with condensed milk",
         ["black tea", "star anise", "condensed milk", "evaporated milk"], ["dairy"], ["vegetarian", "gluten-free"], "none"),
        ("Chiang Mai Khao Soi Bowl", 12, 16.50, 0, "Curried coconut noodle soup topped with crispy egg noodles",
         ["egg noodles", "chicken drumstick", "coconut curry", "pickled mustard greens"], ["gluten", "eggs"], [], "medium"),
    ],
    "Mediterranean": [
        ("Charred Chicken Shawarma Plate", 8, 17.95, 0, "Spice-rubbed chicken carved to order with garlic toum and pickled turnip",
         ["chicken thigh", "garlic toum", "sumac", "cumin", "pickled turnips"], [], ["gluten-free", "halal", "high-protein"], "mild"),
        ("Crispy Falafel Mezze Wrap", 7, 13.50, 1, "Herb chickpea falafel, tahini drizzle, cucumber-tomato salad in pita",
         ["chickpeas", "parsley", "tahini", "warm pita", "cucumber"], ["gluten"], ["vegan", "halal"], "none"),
        ("Whipped Feta & Za'atar Flatbread", 2, 13.25, 1, "Stone-baked flatbread topped with creamy Greek feta and wild oregano",
         ["flatbread", "feta cheese", "zaatar", "olive oil", "pomegranate"], ["dairy", "gluten"], ["vegetarian"], "none"),
        ("Smoky Baba Ganoush & Pita", 1, 9.75, 1, "Fire-roasted eggplant dip with tahini, lemon, and pomegranate jewels",
         ["eggplant", "tahini", "lemon juice", "olive oil", "pita"], ["gluten"], ["vegan"], "none"),
        ("Harissa Salmon Quinoa Bowl", 5, 19.75, 0, "Roasted Atlantic salmon, tri-color quinoa, roasted zucchini, tzatziki",
         ["atlantic salmon", "quinoa", "harissa", "tzatziki", "zucchini"], ["dairy"], ["gluten-free", "high-protein"], "medium"),
        ("Lamb Kofta Skewers", 8, 21.50, 0, "Hand-minced spiced lamb grilled over charcoal with herb tabbouleh",
         ["ground lamb", "parsley", "mint", "bulgur", "allspice"], ["gluten"], ["halal", "high-protein"], "mild"),
        ("Classic Greek Village Salad", 9, 13.00, 1, "Kalamata olives, vine tomatoes, cucumber, block feta, oregano vinaigrette",
         ["feta cheese", "kalamata olives", "tomato", "cucumber", "olive oil"], ["dairy"], ["vegetarian", "gluten-free", "keto"], "none"),
        ("Pistachio Honey Baklava", 10, 8.50, 1, "40 layers of crisp phyllo pastry with roasted pistachios and orange blossom",
         ["phyllo dough", "pistachios", "butter", "honey", "orange blossom"], ["gluten", "nuts", "dairy"], ["vegetarian"], "none"),
        ("Fresh Mint & Lemon Cooler", 11, 5.25, 1, "Crushed garden mint blended with freshly squeezed Meyer lemon",
         ["fresh mint", "lemon juice", "cane sugar", "ice"], [], ["vegan", "gluten-free"], "none"),
        ("Shakshuka Baked Eggs Skillet", 12, 14.50, 1, "Poached farm eggs in spiced roasted pepper-tomato sauce with pita",
         ["eggs", "roasted bell pepper", "tomato", "cumin", "feta", "pita"], ["eggs", "dairy", "gluten"], ["vegetarian"], "mild"),
    ],
    "Korean": [
        ("Seoul Double-Fried Wings", 1, 14.25, 0, "Ultra-crispy wings tossed in sweet-spicy gochujang garlic glaze",
         ["chicken wings", "gochujang", "garlic", "honey", "sesame"], ["soy", "gluten"], ["high-protein"], "hot"),
        ("Sizzling Bulgogi Bibimbap", 5, 17.50, 0, "Marinated ribeye, pickled radish, spinach, fried egg over steamed rice",
         ["ribeye beef", "steamed rice", "spinach", "egg", "gochujang", "sesame oil"], ["eggs", "soy"], ["high-protein"], "medium"),
        ("Kimchi Jjigae & Pork Belly", 4, 16.75, 0, "Aged kimchi stew simmered with braised pork belly and silken tofu",
         ["aged kimchi", "pork belly", "tofu", "scallions", "gochugaru"], ["soy"], ["gluten-free"], "hot"),
        ("Japchae Glass Noodle Bowl", 6, 14.95, 1, "Sweet potato starch noodles stir-fried with shiitake and bell peppers",
         ["sweet potato noodles", "shiitake", "spinach", "carrot", "tamari"], ["soy"], ["vegan", "gluten-free"], "none"),
        ("Galbi Short Rib BBQ Platter", 8, 25.50, 0, "Soy-pear marinated beef short ribs flame-grilled with ssam lettuce",
         ["beef short ribs", "asian pear", "soy sauce", "garlic", "lettuce"], ["soy", "gluten"], ["high-protein"], "none"),
        ("Crispy Gochujang Cauliflower Wrap", 7, 13.25, 1, "Spicy glazed cauliflower, Asian slaw, pickled daikon in flatbread",
         ["cauliflower", "gochujang", "cabbage", "daikon", "flatbread"], ["gluten", "soy"], ["vegan"], "medium"),
        ("Korean Fried Chicken Burger", 3, 15.95, 0, "Crispy thigh fillet, kimchi slaw, gochujang mayo on toasted brioche",
         ["chicken thigh", "brioche", "kimchi", "mayo", "gochujang"], ["gluten", "eggs", "dairy", "soy"], ["high-protein"], "hot"),
        ("Sesame Spinach & Avocado Salad", 9, 12.50, 1, "Baby spinach, avocado, toasted nori, ginger soy dressing",
         ["baby spinach", "avocado", "nori", "ginger", "tamari"], ["soy"], ["vegan", "gluten-free"], "none"),
        ("Injeolmi Roasted Soy Bingsu", 10, 9.75, 1, "Shaved milk snow topped with rice cakes and roasted soybean powder",
         ["milk ice", "mochi", "roasted soybean powder", "sweet red bean"], ["dairy", "soy"], ["vegetarian", "gluten-free"], "none"),
        ("Citron Yuja Sparkler", 11, 5.50, 1, "Korean yuja citrus marmalade shaken with sparkling mineral water",
         ["yuja citrus", "honey", "sparkling water"], [], ["vegetarian", "gluten-free"], "none"),
    ],
    "Continental": [
        ("Pan-Seared Herb Salmon", 4, 23.50, 0, "Crispy skin Atlantic salmon with lemon beurre blanc and asparagus",
         ["atlantic salmon", "butter", "lemon", "asparagus", "dill"], ["dairy"], ["gluten-free", "keto", "high-protein"], "none"),
        ("Wild Mushroom & Thyme Risotto", 5, 18.25, 1, "Creamy Arborio rice slow-stirred with porcini stock and Parmigiano",
         ["arborio rice", "porcini mushroom", "parmigiano", "thyme", "butter"], ["dairy"], ["vegetarian", "gluten-free"], "none"),
        ("French Onion Gruyere Soup", 1, 11.25, 1, "Caramelized sweet onion broth crowned with toasted Gruyere crouton",
         ["yellow onion", "gruyere cheese", "baguette", "thyme", "butter"], ["dairy", "gluten"], ["vegetarian"], "none"),
        ("Steak Frites Au Poivre", 8, 26.50, 0, "Prime sirloin with cracked peppercorn cognac reduction and shoestring fries",
         ["sirloin steak", "black peppercorn", "cream", "potatoes"], ["dairy"], ["gluten-free", "high-protein"], "mild"),
        ("Croque Monsieur Panini", 3, 14.50, 0, "Smoked turkey ham, melted Gruyere, Dijon bechamel on grilled sourdough",
         ["sourdough", "smoked turkey", "gruyere", "dijon", "bechamel"], ["gluten", "dairy"], ["high-protein"], "none"),
        ("Truffle Carbonara Linguine", 6, 18.75, 0, "Bronze-die linguine with crispy pancetta, egg yolk, black truffle",
         ["linguine", "pancetta", "egg yolk", "pecorino", "black truffle"], ["gluten", "eggs", "dairy"], ["high-protein"], "none"),
        ("Roasted Beet & Goat Cheese Salad", 9, 13.75, 1, "Salt-roasted beets, whipped chevre, candied walnuts, sherry vinaigrette",
         ["red beets", "goat cheese", "walnuts", "mixed greens"], ["dairy", "nuts"], ["vegetarian", "gluten-free"], "none"),
        ("Valrhona Molten Lava Cake", 10, 10.50, 1, "Warm 70% dark chocolate cake with vanilla bean creme anglaise",
         ["dark chocolate", "butter", "eggs", "flour", "sugar"], ["dairy", "eggs", "gluten"], ["vegetarian"], "none"),
        ("Artisan Cold Brew Tonic", 11, 5.75, 1, "Single-origin Ethiopian cold brew layered over botanical tonic",
         ["cold brew coffee", "tonic water", "orange peel"], [], ["vegan", "gluten-free"], "none"),
        ("Eggs Benedict Brioche Combo", 12, 15.95, 0, "Toasted brioche, smoked salmon, poached eggs, citrus hollandaise",
         ["brioche", "smoked salmon", "eggs", "butter", "lemon"], ["gluten", "eggs", "dairy"], ["high-protein"], "none"),
    ],
}

CUSTOMIZATION_TEMPLATES = {
    2: [  # Pizza / Flatbread
        {"group": "Crust Option", "required": True, "options": [{"name": "Classic Hand-Tossed", "extra_price": 0.0}, {"name": "Thin & Crispy", "extra_price": 0.0}, {"name": "Gluten-Free Cauliflower Crust", "extra_price": 3.50}]},
        {"group": "Extra Toppings", "required": False, "options": [{"name": "Extra Mozzarella", "extra_price": 2.00}, {"name": "Truffle Drizzle", "extra_price": 2.50}, {"name": "Roasted Jalapenos", "extra_price": 1.25}]},
    ],
    3: [  # Burgers
        {"group": "Patty / Bun Choice", "required": True, "options": [{"name": "Toasted Brioche", "extra_price": 0.0}, {"name": "Lettuce Keto Wrap", "extra_price": 0.0}, {"name": "Double Patty Upgrade", "extra_price": 4.50}]},
        {"group": "Add-Ons", "required": False, "options": [{"name": "Avocado Slices", "extra_price": 2.25}, {"name": "Aged Cheddar", "extra_price": 1.50}, {"name": "Crispy Fries Side", "extra_price": 3.25}]},
    ],
    4: [  # Curries / Mains
        {"group": "Spice Preference", "required": True, "options": [{"name": "Mild", "extra_price": 0.0}, {"name": "Medium", "extra_price": 0.0}, {"name": "Chef Spicy", "extra_price": 0.50}]},
        {"group": "Accompaniment", "required": False, "options": [{"name": "Garlic Naan", "extra_price": 2.95}, {"name": "Steamed Basmati Rice", "extra_price": 2.50}, {"name": "Extra Gravy", "extra_price": 2.00}]},
    ],
    6: [  # Noodles / Pasta
        {"group": "Portion Size", "required": True, "options": [{"name": "Regular Bowl", "extra_price": 0.0}, {"name": "Large Shareable", "extra_price": 4.00}]},
        {"group": "Protein / Topping Add-On", "required": False, "options": [{"name": "Soft-Boiled Ajitama Egg", "extra_price": 2.00}, {"name": "Extra Grilled Protein", "extra_price": 4.25}, {"name": "Chili Crisp Oil", "extra_price": 1.00}]},
    ],
}

DEFAULT_CUSTOMIZATION = [
    {"group": "Portion Size", "required": True, "options": [{"name": "Standard", "extra_price": 0.0}, {"name": "Large", "extra_price": 3.00}]},
    {"group": "Chef Add-Ons", "required": False, "options": [{"name": "Extra Sauce / Dip", "extra_price": 1.25}, {"name": "Eco Cutlery Pack", "extra_price": 0.0}]},
]


def sql_str(val: str) -> str:
    return "'" + val.replace("\\", "\\\\").replace("'", "''") + "'"


def main() -> None:
    lines: list[str] = [
        "-- ============================================================================",
        "-- Online Food Ordering System - Seed Dataset (Deterministic)",
        "-- 12 Categories | 400 Restaurants | 4,000 Food Items | 1,000 Customers",
        "-- 12,000 Orders | ~30,000 Order Items | 12,000 Payments | 12,000 Deliveries",
        "-- ============================================================================",
        "USE food_ordering_db;",
        "SET FOREIGN_KEY_CHECKS = 0;",
        "TRUNCATE TABLE DELIVERY;",
        "TRUNCATE TABLE PAYMENT;",
        "TRUNCATE TABLE ORDER_ITEM;",
        "TRUNCATE TABLE ORDERS;",
        "TRUNCATE TABLE FOOD_ITEM;",
        "TRUNCATE TABLE CATEGORY;",
        "TRUNCATE TABLE RESTAURANT;",
        "TRUNCATE TABLE CUSTOMER;",
        "SET FOREIGN_KEY_CHECKS = 1;",
        "SET AUTOCOMMIT = 0;",
        "",
    ]

    # 1. CATEGORY
    lines.append("-- 1. CATEGORY (12 rows)")
    cat_vals = [f"({cid}, {sql_str(name)}, {sql_str(desc)})" for cid, name, desc in CATEGORIES]
    lines.append("INSERT INTO CATEGORY (category_id, category_name, description) VALUES\n" + ",\n".join(cat_vals) + ";\n")

    # 2. CUSTOMER (1000 rows)
    lines.append("-- 2. CUSTOMER (1000 rows)")
    cust_rows = []
    for cid in range(1, 1001):
        fname = FIRST_NAMES[(cid * 7) % len(FIRST_NAMES)]
        lname = LAST_NAMES[(cid * 13 + 3) % len(LAST_NAMES)]
        full_name = f"{fname} {lname}"
        email = f"{fname.lower()}.{lname.lower()}.{cid}@example.com"
        phone = f"+1-555-{200 + (cid // 100):03d}-{1000 + (cid % 1000):04d}"
        city, pfx = CITIES[cid % len(CITIES)]
        street = f"{100 + (cid * 17) % 8900} {STREET_NAMES[cid % len(STREET_NAMES)]}"
        postal = f"{pfx}{10 + (cid % 89):02d}"
        reg_dt = (datetime(2025, 1, 1) + timedelta(days=rng.randint(0, 320), hours=rng.randint(8, 22))).strftime("%Y-%m-%d %H:%M:%S")
        active = 1 if cid % 37 != 0 else 0
        cust_rows.append((cid, full_name, email, phone, street, city, postal, reg_dt, active))

    for i in range(0, len(cust_rows), 250):
        chunk = cust_rows[i : i + 250]
        vals = [
            f"({r[0]}, {sql_str(r[1])}, {sql_str(r[2])}, {sql_str(r[3])}, {sql_str(r[4])}, {sql_str(r[5])}, {sql_str(r[6])}, {sql_str(r[7])}, {r[8]})"
            for r in chunk
        ]
        lines.append("INSERT INTO CUSTOMER (customer_id, full_name, email, phone, street_address, city, postal_code, registered_at, is_active) VALUES\n" + ",\n".join(vals) + ";")
    lines.append("")

    # 3. RESTAURANT (400 rows)
    lines.append("-- 3. RESTAURANT (400 rows)")
    rest_rows = []
    used_names = set()
    for rid in range(1, 401):
        if rid <= len(FLAGSHIP_RESTAURANTS):
            rname, cuisine, city, rating, prep = FLAGSHIP_RESTAURANTS[rid - 1]
            used_names.add(rname)
        else:
            cuisine = CUISINES[(rid - 1) % len(CUISINES)]
            city = CITIES[(rid * 3) % len(CITIES)][0]
            while True:
                p = rng.choice(RESTAURANT_PREFIXES)
                s = rng.choice(RESTAURANT_SUFFIXES)
                candidate = f"{p} {cuisine} {s}"
                if candidate not in used_names:
                    rname = candidate
                    used_names.add(candidate)
                    break
                else:
                    rname = f"{p} {cuisine} {s} #{rid}"
                    if rname not in used_names:
                        used_names.add(rname)
                        break
            rating = round(rng.uniform(3.40, 4.95), 2)
            prep = rng.randint(15, 45)
        address = f"{200 + (rid * 23) % 7500} {STREET_NAMES[rid % len(STREET_NAMES)]}"
        phone = f"+1-555-{600 + (rid // 100):03d}-{2000 + (rid % 1000):04d}"
        active = 1 if rid % 29 != 0 else 0
        onboarded = (datetime(2023, 6, 1) + timedelta(days=rng.randint(0, 750))).strftime("%Y-%m-%d")
        rest_rows.append((rid, rname, cuisine, city, address, phone, rating, prep, active, onboarded))

    for i in range(0, len(rest_rows), 200):
        chunk = rest_rows[i : i + 200]
        vals = [
            f"({r[0]}, {sql_str(r[1])}, {sql_str(r[2])}, {sql_str(r[3])}, {sql_str(r[4])}, {sql_str(r[5])}, {r[6]:.2f}, {r[7]}, {r[8]}, {sql_str(r[9])})"
            for r in chunk
        ]
        lines.append("INSERT INTO RESTAURANT (restaurant_id, restaurant_name, cuisine_type, city, address, phone, rating, avg_prep_mins, is_active, onboarded_at) VALUES\n" + ",\n".join(vals) + ";")
    lines.append("")

    # 4. FOOD_ITEM (4,000 rows: 10 dishes per restaurant) + MongoDB documents
    lines.append("-- 4. FOOD_ITEM (4,000 rows)")
    food_rows = []
    rest_menu_map: dict[int, list[tuple[int, float]]] = {}
    mongo_docs = []
    fid = 1
    for r in rest_rows:
        rid, rname, cuisine, city = r[0], r[1], r[2], r[3]
        templates = DISH_CATALOG[cuisine]
        rest_menu_map[rid] = []
        for idx, tmpl in enumerate(templates):
            base_name, cat_id, base_price, is_veg, desc, ingredients, allergens, tags, spice = tmpl
            # Slight variation for non-flagship restaurants so names & prices look natural
            if rid <= len(FLAGSHIP_RESTAURANTS):
                item_name = base_name
                price = round(base_price, 2)
            else:
                variant = ["Signature", "House", "Classic", "Chef's", "Artisan", "Special", "Express", "Deluxe"][(rid + idx) % 8]
                item_name = base_name if idx % 2 == 0 else f"{variant} {base_name}"
                price = round(max(4.50, base_price + rng.uniform(-1.50, 2.75)), 2)
            is_avail = 1 if (fid % 23 != 0) else 0
            created_at = (datetime(2024, 1, 1) + timedelta(days=rng.randint(0, 650))).strftime("%Y-%m-%d %H:%M:%S")
            food_rows.append((fid, rid, cat_id, item_name, desc, price, is_veg, is_avail, created_at))
            rest_menu_map[rid].append((fid, price))

            # Build rich semi-structured MongoDB document
            cal = rng.randint(240, 880) if cat_id not in (10, 11) else rng.randint(120, 480)
            protein = rng.randint(14, 46) if not is_veg else rng.randint(6, 24)
            carbs = rng.randint(18, 78) if "keto" not in tags else rng.randint(4, 14)
            fat = rng.randint(8, 36)
            customizations = CUSTOMIZATION_TEMPLATES.get(cat_id, DEFAULT_CUSTOMIZATION)

            doc = {
                "food_item_id": fid,
                "restaurant_id": rid,
                "restaurant_name": rname,
                "cuisine_type": cuisine,
                "item_name": item_name,
                "ingredients": ingredients,
                "allergens": allergens,
                "dietary_tags": tags,
                "spice_level": spice,
                "nutrition": {
                    "calories": cal,
                    "protein_g": protein,
                    "carbs_g": carbs,
                    "fat_g": fat,
                    "fiber_g": rng.randint(2, 11),
                },
                "customizations": customizations,
                "prep_notes": f"Prepared fresh to order at {rname} ({city}).",
                "is_chef_special": (idx in (0, 1)) and (rid <= 40 or fid % 5 == 0),
                "avg_prep_time_mins": rng.randint(12, 32),
            }
            # Semi-structured optional fields varying by dish category/cuisine
            if cat_id == 2:
                doc["baking_method"] = "850F Wood-Fired Brick Oven"
            elif cat_id == 8:
                doc["grill_style"] = "Charcoal Binchotan / Clay Tandoor"
            if allergens:
                doc["cross_contact_warning"] = f"Kitchen handles {', '.join(allergens)}."
            if fid % 4 == 0:
                doc["pairing_suggestion"] = "Pairs well with sparkling citrus or craft cold brew."

            mongo_docs.append(doc)
            fid += 1

    for i in range(0, len(food_rows), 250):
        chunk = food_rows[i : i + 250]
        vals = [
            f"({f[0]}, {f[1]}, {f[2]}, {sql_str(f[3])}, {sql_str(f[4])}, {f[5]:.2f}, {f[6]}, {f[7]}, {sql_str(f[8])})"
            for f in chunk
        ]
        lines.append("INSERT INTO FOOD_ITEM (food_item_id, restaurant_id, category_id, item_name, description, price, is_veg, is_available, created_at) VALUES\n" + ",\n".join(vals) + ";")
    lines.append("")

    # 5. ORDERS (12,000), 6. ORDER_ITEM (~30,000), 7. PAYMENT (12,000), 8. DELIVERY (12,000)
    # Weight orders toward flagship restaurants (1..20) for realistic Pareto sales distribution
    rest_weights = [6.0 if r <= 20 else (2.2 if r <= 80 else 0.7) for r in range(1, 401)]
    rest_ids = list(range(1, 401))

    orders_rows = []
    oi_rows = []
    pay_rows = []
    del_rows = []

    oi_id = 1
    end_dt = datetime(2026, 11, 30, 23, 0, 0)
    start_dt = datetime(2025, 12, 1, 9, 0, 0)
    total_seconds = int((end_dt - start_dt).total_seconds())

    for oid in range(1, 12001):
        rid = rng.choices(rest_ids, weights=rest_weights, k=1)[0]
        cid = rng.randint(1, 1000)
        cust = cust_rows[cid - 1]
        deliv_addr = f"{cust[4]}, {cust[5]} {cust[6]}"

        order_dt = start_dt + timedelta(seconds=rng.randint(0, total_seconds))
        # Status distribution
        st_roll = rng.random()
        if st_roll < 0.78:
            status = "DELIVERED"
        elif st_roll < 0.83:
            status = "OUT_FOR_DELIVERY"
        elif st_roll < 0.89:
            status = "PREPARING"
        elif st_roll < 0.93:
            status = "CONFIRMED"
        elif st_roll < 0.96:
            status = "PLACED"
        else:
            status = "CANCELLED"

        # Pick 1..4 distinct items from restaurant's menu
        menu = rest_menu_map[rid]
        num_items = rng.choices([1, 2, 3, 4], weights=[0.22, 0.42, 0.25, 0.11], k=1)[0]
        chosen = rng.sample(menu, k=num_items)
        subtotal = 0.0
        for item_id, unit_price in chosen:
            qty = rng.choices([1, 2, 3], weights=[0.72, 0.22, 0.06], k=1)[0]
            line_tot = round(unit_price * qty, 2)
            subtotal += line_tot
            oi_rows.append((oi_id, oid, item_id, qty, unit_price, line_tot))
            oi_id += 1

        subtotal = round(subtotal, 2)
        tax = round(subtotal * 0.08, 2)
        deliv_fee = 0.00 if subtotal >= 45.0 else round(rng.choice([2.49, 2.99, 3.49, 3.99]), 2)
        total = round(subtotal + tax + deliv_fee, 2)

        orders_rows.append((oid, cid, rid, order_dt.strftime("%Y-%m-%d %H:%M:%S"), status, deliv_addr, subtotal, tax, deliv_fee, total))

        # Payment
        pmethod = rng.choices(["CARD", "UPI", "WALLET", "NET_BANKING", "COD"], weights=[0.46, 0.26, 0.14, 0.08, 0.06], k=1)[0]
        if status == "CANCELLED":
            pstatus = rng.choice(["REFUNDED", "FAILED"])
            paid_at_str = (order_dt + timedelta(minutes=2)).strftime("%Y-%m-%d %H:%M:%S") if pstatus == "REFUNDED" else None
        elif status == "PLACED" and pmethod == "COD":
            pstatus = "PENDING"
            paid_at_str = None
        else:
            pstatus = "COMPLETED"
            paid_at_str = (order_dt + timedelta(minutes=1)).strftime("%Y-%m-%d %H:%M:%S")

        tx_ref = f"TXN-{order_dt.strftime('%Y%m')}-{oid:06d}-{rng.randint(100,999)}"
        pay_rows.append((oid, oid, pmethod, pstatus, total, tx_ref, paid_at_str))

        # Delivery
        pname, pphone = PARTNERS[oid % len(PARTNERS)]
        dist = round(rng.uniform(1.2, 12.8), 2)
        assigned_dt = order_dt + timedelta(minutes=rng.randint(3, 8))
        if status == "DELIVERED":
            dstatus = "DELIVERED"
            picked_dt = assigned_dt + timedelta(minutes=rng.randint(10, 22))
            deliv_dt = picked_dt + timedelta(minutes=rng.randint(10, 28))
        elif status == "OUT_FOR_DELIVERY":
            dstatus = "IN_TRANSIT"
            picked_dt = assigned_dt + timedelta(minutes=rng.randint(10, 20))
            deliv_dt = None
        elif status == "PREPARING":
            dstatus = "ASSIGNED"
            picked_dt = None
            deliv_dt = None
        elif status == "CANCELLED":
            dstatus = "CANCELLED"
            picked_dt = None
            deliv_dt = None
        else:
            dstatus = "ASSIGNED"
            picked_dt = None
            deliv_dt = None

        del_rows.append((
            oid, oid, pname, pphone, dstatus,
            assigned_dt.strftime("%Y-%m-%d %H:%M:%S"),
            picked_dt.strftime("%Y-%m-%d %H:%M:%S") if picked_dt else None,
            deliv_dt.strftime("%Y-%m-%d %H:%M:%S") if deliv_dt else None,
            dist,
        ))

    lines.append(f"-- 5. ORDERS ({len(orders_rows)} rows)")
    for i in range(0, len(orders_rows), 500):
        chunk = orders_rows[i : i + 500]
        vals = [
            f"({o[0]}, {o[1]}, {o[2]}, {sql_str(o[3])}, {sql_str(o[4])}, {sql_str(o[5])}, {o[6]:.2f}, {o[7]:.2f}, {o[8]:.2f}, {o[9]:.2f})"
            for o in chunk
        ]
        lines.append("INSERT INTO ORDERS (order_id, customer_id, restaurant_id, order_date, order_status, delivery_address, subtotal_amount, tax_amount, delivery_fee, total_amount) VALUES\n" + ",\n".join(vals) + ";")
    lines.append("")

    lines.append(f"-- 6. ORDER_ITEM ({len(oi_rows)} rows)")
    for i in range(0, len(oi_rows), 1000):
        chunk = oi_rows[i : i + 1000]
        vals = [
            f"({oi[0]}, {oi[1]}, {oi[2]}, {oi[3]}, {oi[4]:.2f}, {oi[5]:.2f})"
            for oi in chunk
        ]
        lines.append("INSERT INTO ORDER_ITEM (order_item_id, order_id, food_item_id, quantity, unit_price, line_total) VALUES\n" + ",\n".join(vals) + ";")
    lines.append("")

    lines.append(f"-- 7. PAYMENT ({len(pay_rows)} rows)")
    for i in range(0, len(pay_rows), 500):
        chunk = pay_rows[i : i + 500]
        vals = [
            f"({p[0]}, {p[1]}, {sql_str(p[2])}, {sql_str(p[3])}, {p[4]:.2f}, {sql_str(p[5])}, {sql_str(p[6]) if p[6] else 'NULL'})"
            for p in chunk
        ]
        lines.append("INSERT INTO PAYMENT (payment_id, order_id, payment_method, payment_status, amount_paid, transaction_ref, paid_at) VALUES\n" + ",\n".join(vals) + ";")
    lines.append("")

    lines.append(f"-- 8. DELIVERY ({len(del_rows)} rows)")
    for i in range(0, len(del_rows), 500):
        chunk = del_rows[i : i + 500]
        vals = [
            f"({d[0]}, {d[1]}, {sql_str(d[2])}, {sql_str(d[3])}, {sql_str(d[4])}, {sql_str(d[5])}, {sql_str(d[6]) if d[6] else 'NULL'}, {sql_str(d[7]) if d[7] else 'NULL'}, {d[8]:.2f})"
            for d in chunk
        ]
        lines.append("INSERT INTO DELIVERY (delivery_id, order_id, partner_name, partner_phone, delivery_status, assigned_at, picked_up_at, delivered_at, distance_km) VALUES\n" + ",\n".join(vals) + ";")
    lines.append("")

    lines.append("COMMIT;")
    lines.append("SET AUTOCOMMIT = 1;")

    SQL_PATH.write_text("\n".join(lines), encoding="utf-8")
    MONGO_JSON_PATH.write_text(json.dumps(mongo_docs, indent=2), encoding="utf-8")

    print(f"Generated {SQL_PATH} ({SQL_PATH.stat().st_size / (1024*1024):.2f} MB)")
    print(f"Generated {MONGO_JSON_PATH} ({len(mongo_docs)} docs, {MONGO_JSON_PATH.stat().st_size / (1024*1024):.2f} MB)")
    print(f"Counts: 12 categories, {len(cust_rows)} customers, {len(rest_rows)} restaurants, {len(food_rows)} food_items, {len(orders_rows)} orders, {len(oi_rows)} order_items, {len(pay_rows)} payments, {len(del_rows)} deliveries")


if __name__ == "__main__":
    main()
