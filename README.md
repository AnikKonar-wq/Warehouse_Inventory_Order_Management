# Warehouse Inventory and Order Dependency Management

## Description

The program is a menu-driven console application written in Python. It stores the stock and the manufacturing rules in dictionaries, and processes each customer order step by step. The sample data used in the project is: P1 = 1, P2 = 2, P3 = 0, R1 = 10, R2 = 8, R3 = 12 units in stock, with the manufacturing dependencies given in the problem statement.

### How an order is processed

1. The product ID and quantity are read and validated (positive whole number, existing product).
2. The program checks that no circular dependency exists in the recipes.
3. A **temporary copy** of the stock is made, so the real inventory is not touched during the calculation.
4. `calculate()` **uses the available stock first**. If units are still missing, it records them as units to manufacture and calls itself for every component (recursion). When it reaches a raw material, it records the requirement and any shortage.
5. If there is **no shortage**, the order is ACCEPTED, the temporary stock is copied back into the inventory, and the consumption cost and updated inventory are shown.
6. If there is a **shortage**, the order is REJECTED, the inventory stays unchanged, the shortage report is shown and the order is added to the pending queue.
7. When stock is added with `replenish()`, every pending order is processed again automatically in the order it arrived.

### Data structures used

| Variable | Type | Purpose |
|----------|------|---------|
| `inventory` | dictionary `{id: [quantity, unit_cost]}` | Stock and unit cost of every raw material, component and product |
| `recipe` | dictionary of dictionaries `{product: {component: qty per unit}}` | Manufacturing dependencies. Raw materials have no entry here |
| `pending_orders` | list of `[order_id, product, qty]` | Waiting queue for orders that could not be fulfilled |
| `order_counter` | integer | Gives every order a unique number |

### Menu options

| Choice | Function | What it does |
|--------|----------|--------------|
| 1 | `show_inventory()` | Displays ID, quantity and unit cost of all items |
| 2 | `show_recipes()` | Displays the manufacturing dependencies and raw materials |
| 3 | `add_product()` | Adds a new product or raw material |
| 4 | `add_recipe()` | Adds or changes the components of a product (rejects circular recipes) |
| 5 | `place_order()` | Places one customer order |
| 6 | `place_multiple_orders()` | Places several customer orders in one go |
| 7 | `show_pending()` | Displays the waiting (pending) orders |
| 8 | `replenish()` | Adds stock and automatically retries all pending orders |
| 9 | - | Exit |

### User-defined functions

| Function | Purpose |
|----------|---------|
| `has_cycle(item, path)` | Recursive. Returns True if a circular dependency is found, otherwise False |
| `any_cycle_in_system()` | Checks every product; True if any circular dependency exists |
| `calculate(...)` | Recursive core. Uses stock first, then works out the components for the remaining quantity at every level |
| `process_order(...)` | Accepts or rejects one order, prints the full report, updates inventory only when accepted |
| `place_order()`, `place_multiple_orders()` | Read orders from the user, validate input, add rejected orders to the queue |
| `replenish()` | Adds stock, then retries pending orders first-come-first-served |
| `show_inventory()`, `show_pending()`, `show_recipes()` | Display functions |
| `add_product()`, `add_recipe()` | Add items and dependencies; add_recipe() rolls back a circular recipe |
| `main()` | Menu loop that calls the functions above |

## Features

- **Multilevel dependency resolution** using recursion, to any depth.
- **Stock-first strategy:** finished and intermediate products already in stock are used before anything is manufactured.
- **Negative inventory prevention:** all calculation is done on a copy of the stock, and the real inventory is updated only for an accepted order.
- **Circular dependency detection:** a recipe that creates a loop is rejected and the old recipe is restored, and orders are refused while a loop exists.
- **Waiting queue and automatic reconsideration** of pending orders after replenishment.
- **Complete order report:** status, raw material requirements, intermediate product requirements, shortage report, updated inventory, pending orders and estimated material consumption cost.
- **Input validation** with try/except for quantities, costs and menu choices.

## Requirements

- Python 3.x
- No external libraries are needed (only core Python is used)

## How to run

Download or clone the repository first. The program can be run in any one of these ways.

**Option 1: Terminal / Command Prompt**

1. Open Command Prompt (Windows) or Terminal (Linux / macOS) in the project folder.
2. Run:

```bash
python Warehouse_Inventory_Order_Mangement.py
```

(Use `python3` instead of `python` on Linux or macOS. Use the exact name of the `.py` file in your repository.)

**Option 2: Python IDLE**

1. Open the `.py` file in IDLE (right-click the file, then **Edit with IDLE**).
2. Press **F5** (Run > Run Module). The menu appears in the IDLE Shell window.

**Option 3: VS Code**

1. Open the project folder in VS Code and open the `.py` file.
2. Click the **Run** button (triangle at the top right), or press **Ctrl + F5**. The menu appears in the Terminal panel at the bottom.

The menu appears and repeats until you choose `9` (Exit).

## Sample data (built into the program)

**Starting stock**

| ID | Quantity | Unit cost |
|----|----------|-----------|
| P1 | 1 | 50 |
| P2 | 2 | 20 |
| P3 | 0 | 100 |
| R1 | 10 | 5 |
| R2 | 8 | 3 |
| R3 | 12 | 2 |

**Manufacturing dependencies**

| Product | Components required per unit |
|---------|------------------------------|
| P1 | 2 x P2, 3 x R1 |
| P2 | 1 x R2, 2 x R3 |
| P3 | 1 x P1, 2 x P2 |

R1, R2 and R3 are raw materials.

## Example: order of 5 units of P3

Choose `5`, product `P3`, quantity `5`:

```
Order Status : REJECTED (material shortage)

Raw material requirements :
    R2 : 16
    R3 : 32
    R1 : 12

Intermediate / product units to be manufactured :
    P3 : 5
    P1 : 4
    P2 : 16

Material shortage report :
    R1 short by 2
    R2 short by 8
    R3 short by 20

Estimated material consumption cost : Rs. 0 (order not processed)
Inventory unchanged.

Order 1 added to the pending (waiting) queue.
```

Now choose `8` and add R1 = 2, R2 = 8 and R3 = 20. After the last top-up the waiting order is processed automatically:

```
Order Status : ACCEPTED
Material shortage report :
   No shortage
Estimated material consumption cost : Rs. 262

PENDING ORDER DETAILS
   No pending orders
```
