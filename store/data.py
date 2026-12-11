# data.py — governance & catalogue domain data.

# ====================================================================
# 2. GOVERNANCE & CATALOGUE DOMAIN DATA
# ====================================================================

TABLES = ["iems", "customers", "orders", "brands"]

STAFF = {
    "rahul_dev": ("Developer", "Read, create and update access to iems. No delete access."),
    "anaya_support": ("Support", "Read-only access to iems and customers."),
    "vikram_analyst": ("Analyst", "Read-only access to iems and orders."),
    "meera_manager": ("Manager", "Read and update access to iems, including pricing."),
    "old_service": ("Retired Service Account", "Unrestricted access to all tables."),
}
ACTIVE_STAFF = ["rahul_dev", "anaya_support", "vikram_analyst", "meera_manager"]

DEPT = {
    "rahul_dev": "Engineering",
    "anaya_support": "Customer Support",
    "vikram_analyst": "Data & Analytics",
    "meera_manager": "Store Operations",
    "old_service": "Legacy System · No Assigned Owner",
}

DATABASES = [
    {"name": "iems_store", "note": "Primary operational database."},
]

FEATURED = [
    (49, "Sennheiser IE 600", 54999, "Germany"),
    (13, "Tripowin Vivace", 2499, "China"),
    (27, "TRUTHEAR Zero: BLUE2", 5999, "China"),
]

COUNTRY_FLAG = {"China": "🇨🇳", "Germany": "🇩🇪", "Japan": "🇯🇵"}

PERMS = {
    "rahul_dev": {"iems": "SELECT, INSERT, UPDATE", "customers": "-", "orders": "-", "brands": "-"},
    "anaya_support": {"iems": "SELECT", "customers": "SELECT", "orders": "-", "brands": "-"},
    "vikram_analyst": {"iems": "SELECT", "customers": "-", "orders": "SELECT", "brands": "-"},
    "meera_manager": {"iems": "SELECT, UPDATE", "customers": "-", "orders": "-", "brands": "-"},
    "old_service": {t: "SELECT, INSERT, UPDATE, DELETE" for t in TABLES},
}

PLAIN = {"SELECT": "Read", "INSERT": "Create", "UPDATE": "Update", "DELETE": "Delete"}

TABLE_NOTES = {
    "iems": "Product catalogue and pricing. Price updates are restricted to the Manager.",
    "customers": "Restricted customer data (emails and phone numbers). Read access limited to Customer Support.",
    "orders": "Customer purchase history. Read access limited to Data & Analytics.",
    "brands": "Brand reference data. No direct access is currently assigned.",
}

def plain(p):
    return "No access" if p == "-" else ", ".join(PLAIN[x] for x in p.split(", "))

def display_name(u):
    return u.replace("_", " ").title()

def country_flag(country):
    return f"{COUNTRY_FLAG.get(country, '')} {country}".strip()

def iem_blurb(i):
    driver = {
        "Dynamic": "a single dynamic driver for a warm, natural presentation",
        "Hybrid": "a hybrid configuration pairing dynamic bass with balanced-armature detail",
        "Planar": "a planar magnetic driver for speed, clarity and control",
        "BA": "balanced-armature drivers for precision and detail",
    }.get(i["driver_type"], f"a {i['driver_type']} driver configuration")
    cat = {
        "Budget": "an accessible entry point to high-fidelity listening",
        "Mid": "a refined mid-range model",
        "Premium": "a flagship model for critical listening",
    }.get(i["category"], f"a {i['category']} model")
    tier = {
        "S": "Tier S performance, among the highest rated in the collection.",
        "A": "Tier A performance, supported by consistently strong reviews.",
        "B": "Tier B performance with dependable everyday sound.",
    }.get(i["tier"], "")
    origin = f" Brand origin: {i['country']}." if i.get("country") else ""
    return f"{i['brand_name']} {i['model']} is {cat}, featuring {driver}.{origin} {tier}".strip()

def inr(price):
    return f"₹{price:,}"
