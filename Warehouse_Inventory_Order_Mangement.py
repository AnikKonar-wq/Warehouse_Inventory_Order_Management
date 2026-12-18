# Project 9 : Warehouse Inventory and Order Dependency Management

# ------------------------------------------------------------------
# REQUIREMENT 1 : product IDs, available quantities and unit costs
# inventory = { product_id : [quantity, unit_cost] }
# ------------------------------------------------------------------
inventory = {
    "P1": [1, 50],
    "P2": [2, 20],
    "P3": [0, 100],
    "R1": [10, 5],
    "R2": [8, 3],
    "R3": [12, 2]
}

# ------------------------------------------------------------------
# REQUIREMENT 2 : components required to manufacture each product
# recipe = { product_id : { component_id : quantity per unit } }
# Raw materials (R1, R2, R3) have NO entry here.
# ------------------------------------------------------------------
recipe = {
    "P1": {"P2": 2, "R1": 3},
    "P2": {"R2": 1, "R3": 2},
    "P3": {"P1": 1, "P2": 2}
}

# REQUIREMENT 9 : waiting queue -> each item is [order_id, product, qty]
pending_orders = []

order_counter = 0      # used to give every order a number


# ------------------------------------------------------------------
# REQUIREMENT 8 : detect circular manufacturing dependency
# ------------------------------------------------------------------
def find_cycle(item, path):
    """Returns the circular route as a list (e.g. ['P1','P2','P3','P1'])
    if a loop is found starting at item, otherwise returns an empty list.
    path = list of items visited on the current route."""
    if item in path:
        start = path.index(item)            # where the loop begins
        return path[start:] + [item]
    if item not in recipe:                  # raw material, no components
        return []
    for comp in recipe[item]:
        result = find_cycle(comp, path + [item])
        if len(result) > 0:
            return result
    return []


def has_cycle(item, path):
    """True / False version of find_cycle."""
    return len(find_cycle(item, path)) > 0


def any_cycle_in_system():
    for p in recipe:
        if has_cycle(p, []):
            return True
    return False


def route_text(route):
    """Converts ['P1','P2','P1'] into the text  P1 -> P2 -> P1"""
    text = ""
    for r in route:
        text = text + r + " -> "
    return text[:-4]


def detect_circular():
    """MENU OUTPUT : checks every product and reports circular dependency."""
    print("\nCIRCULAR MANUFACTURING DEPENDENCY CHECK")
    print("----------------------------------------")
    found = False
    for p in recipe:
        route = find_cycle(p, [])
        if len(route) > 0:
            found = True
            print("Product", p, ": CIRCULAR DEPENDENCY FOUND")
            print("      Loop :", route_text(route))
        else:
            print("Product", p, ": OK (no circular dependency)")
    print("----------------------------------------")
    if found:
        print("RESULT : Circular dependency EXISTS. Orders will be rejected.")
    else:
        print("RESULT : No circular dependency in the system.")


# ------------------------------------------------------------------
# REQUIREMENT 6 : resolve multilevel dependencies (recursion)
# REQUIREMENT 7 : works on a COPY of stock so inventory never goes negative
# ------------------------------------------------------------------
def calculate(item, qty, stock, raw_req, inter_made, shortage, used_cost):
    """
    item       : product / material id needed
    qty        : units needed
    stock      : temporary copy of inventory quantities {id: qty}
    raw_req    : total raw material needed {id: qty}
    inter_made : intermediate/finished units that must be manufactured {id: qty}
    shortage   : raw material that is missing {id: qty}
    used_cost  : list with one number = cost of stock consumed
    """
    # REQUIREMENT 4 : first use whatever is available in stock
    available = stock[item]
    if available >= qty:
        use = qty
    else:
        use = available
    stock[item] = stock[item] - use
    used_cost[0] = used_cost[0] + use * inventory[item][1]
    remaining = qty - use

    if item not in recipe:
        # it is a raw material
        raw_req[item] = raw_req.get(item, 0) + qty
        if remaining > 0:
            shortage[item] = shortage.get(item, 0) + remaining
        return

    # REQUIREMENT 5 : not enough finished stock -> manufacture the rest
    if remaining > 0:
        inter_made[item] = inter_made.get(item, 0) + remaining
        for comp in recipe[item]:
            need = recipe[item][comp] * remaining
            calculate(comp, need, stock, raw_req, inter_made, shortage, used_cost)


# ------------------------------------------------------------------
# REQUIREMENTS 3,4,5,6,7 : process one order
# ------------------------------------------------------------------
def process_order(order_id, product, qty):
    """Returns True if order is accepted, False if rejected."""
    print("\n--------------------------------------------")
    print("ORDER NO", order_id, ":", qty, "unit(s) of", product)
    print("--------------------------------------------")

    if product not in inventory:
        print("Order Status : REJECTED (unknown product)")
        return False

    if any_cycle_in_system():
        print("Order Status : REJECTED (circular manufacturing dependency found)")
        return False

    # temporary copy of stock so real inventory is not harmed
    stock = {}
    for k in inventory:
        stock[k] = inventory[k][0]

    raw_req = {}
    inter_made = {}
    shortage = {}
    used_cost = [0]

    calculate(product, qty, stock, raw_req, inter_made, shortage, used_cost)

    # ---------------- output report ----------------
    if len(shortage) == 0:
        print("Order Status : ACCEPTED")
    else:
        print("Order Status : REJECTED (material shortage)")

    print("\nRaw material requirements :")
    if len(raw_req) == 0:
        print("   None (order fulfilled from existing stock)")
    else:
        for r in raw_req:
            print("   ", r, ":", raw_req[r])

    print("\nIntermediate / product units to be manufactured :")
    if len(inter_made) == 0:
        print("   None (order fulfilled directly from inventory)")
    else:
        for p in inter_made:
            print("   ", p, ":", inter_made[p])

    print("\nMaterial shortage report :")
    if len(shortage) == 0:
        print("   No shortage")
    else:
        for s in shortage:
            print("   ", s, "short by", shortage[s])

    if len(shortage) == 0:
        # REQUIREMENT 7 : safe to update, nothing is negative
        for k in inventory:
            inventory[k][0] = stock[k]
        print("\nEstimated material consumption cost : Rs.", used_cost[0])
        print("\nInventory has been updated.")
        show_inventory()
        return True
    else:
        print("\nEstimated material consumption cost : Rs. 0 (order not processed)")
        print("Inventory unchanged.")
        return False


# ------------------------------------------------------------------
# REQUIREMENT 3 : accept customer orders (multiple)
# REQUIREMENT 9 : rejected orders go to waiting queue
# ------------------------------------------------------------------
def place_order():
    global order_counter
    product = input("Enter product id to order : ").upper()
    try:
        qty = int(input("Enter quantity : "))
    except ValueError:
        print("Invalid quantity.")
        return
    if qty <= 0:
        print("Quantity must be positive.")
        return
    if product not in inventory:
        print("Product not found.")
        return

    order_counter = order_counter + 1
    ok = process_order(order_counter, product, qty)
    if not ok and not any_cycle_in_system():
        pending_orders.append([order_counter, product, qty])
        print("\nOrder", order_counter, "added to the pending (waiting) queue.")


def place_multiple_orders():
    try:
        n = int(input("How many orders do you want to enter? "))
    except ValueError:
        print("Invalid number.")
        return
    for i in range(n):
        print("\nOrder", i + 1, "of", n)
        place_order()


# ------------------------------------------------------------------
# REQUIREMENT 10 : reconsider pending orders after replenishment
# ------------------------------------------------------------------
def replenish():
    item = input("Enter product / material id to add stock : ").upper()
    if item not in inventory:
        print("Item not found.")
        return
    try:
        qty = int(input("Enter quantity to add : "))
    except ValueError:
        print("Invalid quantity.")
        return
    if qty <= 0:
        print("Quantity must be positive.")
        return
    inventory[item][0] = inventory[item][0] + qty
    print("Stock of", item, "is now", inventory[item][0])

    # automatically retry the waiting queue (first come, first served)
    print("\nRe-checking pending orders ...")
    still_waiting = []
    for o in list(pending_orders):
        ok = process_order(o[0], o[1], o[2])
        if not ok:
            still_waiting.append(o)
    pending_orders.clear()
    for o in still_waiting:
        pending_orders.append(o)
    show_pending()


# ------------------------------------------------------------------
# Display functions
# ------------------------------------------------------------------
def show_inventory():
    print("\nUPDATED INVENTORY")
    print("ID      Quantity    Unit Cost")
    for k in inventory:
        print(k, "    ", inventory[k][0], "        ", inventory[k][1])


def show_pending():
    print("\nPENDING ORDER DETAILS")
    if len(pending_orders) == 0:
        print("   No pending orders")
    else:
        print("Order No   Product   Quantity")
        for o in pending_orders:
            print(o[0], "        ", o[1], "      ", o[2])


def show_recipes():
    print("\nMANUFACTURING DEPENDENCIES")
    print("Product   Components required per unit")
    for p in recipe:
        text = ""
        for c in recipe[p]:
            text = text + str(recipe[p][c]) + " x " + c + ", "
        print(p, "      ", text[:-2])
    print("Raw materials (no components) :", end=" ")
    for k in inventory:
        if k not in recipe:
            print(k, end=" ")
    print()


# ------------------------------------------------------------------
# REQUIREMENT 1 & 2 : add new product / new dependency
# ------------------------------------------------------------------
def add_product():
    pid = input("Enter new product id : ").upper()
    if pid in inventory:
        print("Product id already exists.")
        return
    try:
        qty = int(input("Enter available quantity : "))
        cost = float(input("Enter unit cost : "))
    except ValueError:
        print("Invalid number.")
        return
    if qty < 0 or cost < 0:
        print("Quantity / cost cannot be negative.")
        return
    inventory[pid] = [qty, cost]
    print("Product added.")


def add_recipe():
    pid = input("Enter product id to define components for : ").upper()
    if pid not in inventory:
        print("Add the product first.")
        return
    new_comp = {}
    n = int(input("How many different components? "))
    for i in range(n):
        c = input("Component id : ").upper()
        if c not in inventory:
            print("Component not in inventory, skipped.")
            continue
        q = int(input("Quantity needed per unit : "))
        if q > 0:
            new_comp[c] = q

    old = recipe.get(pid)
    recipe[pid] = new_comp
    # REQUIREMENT 8 : reject the recipe if it makes a cycle
    if any_cycle_in_system():
        print("Circular dependency detected! Recipe NOT saved.")
        print("Loop :", route_text(find_cycle(pid, [])))
        if old is None:
            del recipe[pid]
        else:
            recipe[pid] = old
    else:
        print("Recipe saved.")


# ------------------------------------------------------------------
# Main menu
# ------------------------------------------------------------------
def main():
    print("===== WAREHOUSE INVENTORY AND ORDER DEPENDENCY MANAGEMENT =====")
    while True:
        print("\n1. Show inventory")
        print("2. Show manufacturing dependencies")
        print("3. Add new product / material")
        print("4. Add / change components of a product")
        print("5. Place one customer order")
        print("6. Place multiple customer orders")
        print("7. Show pending orders")
        print("8. Replenish stock (re-checks pending orders)")
        print("9. Detect circular manufacturing dependency")
        print("10. Exit")
        ch = input("Enter choice : ")

        if ch == "1":
            show_inventory()
        elif ch == "2":
            show_recipes()
        elif ch == "3":
            add_product()
        elif ch == "4":
            add_recipe()
        elif ch == "5":
            place_order()
        elif ch == "6":
            place_multiple_orders()
        elif ch == "7":
            show_pending()
        elif ch == "8":
            replenish()
        elif ch == "9":
            detect_circular()
        elif ch == "10":
            print("Thank you.")
            break
        else:
            print("Wrong choice.")


main()
