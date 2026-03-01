import tkinter as tk                        
from tkinter import messagebox, ttk         
from enum import Enum                       
from functools import reduce                

# 👉 TPL Concept: Enumerations — Grouping constants for category type
class Category(Enum):
    FRUITS = "Fruits"
    DAIRY = "Dairy"
    GRAINS = "GRAINS"
    VEGETABLES = "Vegetables"
    SNACKS = "Snacks"

# 👉 TPL Concept: Data Abstraction — Encapsulating product data in a class
class Item:
    def __init__(self, name, category, price_per_unit, stock, valid_units):
        self.name = name
        self.category = category
        self.price_per_unit = price_per_unit
        self.stock = stock
        self.valid_units = valid_units

# 👉 TPL Concept: Static Programming — Hardcoded initial inventory
inventory = {
    "Apples": Item("Apples", Category.FRUITS, 200, 50, {"kg", "unit"}),
    "Bananas": Item("Bananas", Category.FRUITS, 120, 100, {"dozen"}),
    "Oranges": Item("Oranges", Category.FRUITS, 150, 60, {"kg", "unit"}),
    "Milk": Item("Milk", Category.DAIRY, 150, 40, {"liter", "pack"}),
    "Yogurt": Item("Yogurt", Category.DAIRY, 100, 30, {"pack"}),
    "Cheese": Item("Cheese", Category.DAIRY, 250, 20, {"unit"}),
    "Bread": Item("Bread", Category.GRAINS, 100, 50, {"loaf"}),
    "Rice": Item("Rice", Category.GRAINS, 180, 80, {"kg"}),
    "Wheat": Item("Wheat", Category.GRAINS, 160, 90, {"kg"}),
    "Carrots": Item("Carrots", Category.VEGETABLES, 80, 60, {"kg", "unit"}),
    "Cucumber": Item("Cucumber", Category.VEGETABLES, 90, 70, {"kg", "unit"}),
    "Tomatoes": Item("Tomatoes", Category.VEGETABLES, 75, 50, {"kg", "unit"}),
    "Chips": Item("Chips", Category.SNACKS, 120, 45, {"pack"}),
    "Cookies": Item("Cookies", Category.SNACKS, 140, 35, {"pack"}),
    "Juice": Item("Juice", Category.SNACKS, 200, 25, {"bottle"}),
    "Water": Item("Water", Category.SNACKS, 60, 30, {"bottle"})
}

cart = []                     # Cart to hold added items
tree_item_mapping = {}        # Maps Treeview IDs to actual item objects

#  TPL Concept: Logical Programming — Rules for applying discounts
def apply_discount(item, quantity):
    original = item.price_per_unit * quantity
    if item.category in {Category.FRUITS, Category.VEGETABLES} or item.name == "Water":
        return original * 0.9, 10  # 10% discount
    return original, 0

#  TPL Concept: Functional Programming — Reducing cart to total using a lambda
def calculate_total(cart):
    return reduce(lambda total, entry: total + apply_discount(entry["item"], entry["quantity"])[0], cart, 0)

# Refreshes the Treeview table with current inventory data
def refresh_inventory_display():
    for i in inventory_table.get_children():
        inventory_table.delete(i)
    tree_item_mapping.clear()
    for item in inventory.values():
        units = ", ".join(item.valid_units)
        iid = inventory_table.insert("", "end", values=(item.name, units, item.stock, item.price_per_unit))
        tree_item_mapping[iid] = item

# Handles item addition from inventory to cart
def add_to_cart():
    selected = inventory_table.selection()
    if not selected:
        messagebox.showerror("Error", "Please select an item from inventory.")
        return

    item = tree_item_mapping[selected[0]]

    unit = unit_entry.get().strip().lower()
    try:
        qty = int(qty_entry.get().strip())
    except:
        messagebox.showerror("Error", "Invalid quantity.")
        return

    # 👉 TPL Concept: Sub-Range Checking
    if qty < 1 or qty > 100:
        messagebox.showerror("Error", "Quantity must be between 1 and 100.")
        return

    if unit not in map(str.lower, item.valid_units):
        messagebox.showerror("Error", f"Invalid unit. Allowed: {', '.join(item.valid_units)}")
        return

    if qty > item.stock:
        messagebox.showerror("Error", f"Only {item.stock} {unit} in stock.")
        return

    item.stock -= qty
    cart.append({"item": item, "quantity": qty})
    discount_text = " (10% off)" if item.category in {Category.FRUITS, Category.VEGETABLES} or item.name == "Water" else ""
    cart_listbox.insert(tk.END, f"{item.name} x{qty} | {item.category.value}{discount_text}")
    refresh_inventory_display()

# Removes item from cart and returns it to stock
def remove_from_cart():
    selected = cart_listbox.curselection()
    if not selected:
        messagebox.showerror("Error", "Select an item in cart to remove.")
        return
    index = selected[0]
    entry = cart.pop(index)
    entry["item"].stock += entry["quantity"]
    cart_listbox.delete(index)
    refresh_inventory_display()

# Displays final bill with discounts applied
def show_total():
    if not cart:
        messagebox.showinfo("Empty", "Your cart is empty.")
        return

    lines = []
    total = 0
    for entry in cart:
        item = entry["item"]
        qty = entry["quantity"]
        price, discount = apply_discount(item, qty)
        discount_msg = f" (10% off)" if discount else ""
        lines.append(f"{item.name} [{item.category.value}] x{qty} = Rs. {price:.2f}{discount_msg}")
        total += price

    lines.append(f"\nTotal Bill: Rs. {total:.2f}")
    messagebox.showinfo("Final Bill", "\n".join(lines))

# ----------------------------- Tkinter GUI Layout Setup -----------------------------

root = tk.Tk()
root.title("Grocery Billing System")
root.state('zoomed')  # Fullscreen view

# Frames for dividing the window
left_frame = tk.Frame(root)
left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)

middle_frame = tk.Frame(root)
middle_frame.pack(side=tk.LEFT, fill=tk.Y, padx=10)

right_frame = tk.Frame(root)
right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10, pady=10)

# Inventory Section with Treeview Table
tk.Label(left_frame, text="📦 Inventory Table", font=("Helvetica", 14)).pack(anchor="w")
inventory_table = ttk.Treeview(left_frame, columns=("Name", "Units", "Stock", "Price"), show="headings", height=25)
inventory_table.pack(fill=tk.BOTH, expand=True)

for col in ("Name", "Units", "Stock", "Price"):
    inventory_table.heading(col, text=col)
    inventory_table.column(col, width=150)

# Entry section for Unit and Quantity
tk.Label(middle_frame, text="Unit:", font=("Helvetica", 12)).pack(pady=5)
unit_entry = tk.Entry(middle_frame, font=("Helvetica", 12))
unit_entry.pack()

tk.Label(middle_frame, text="Quantity:", font=("Helvetica", 12)).pack(pady=5)
qty_entry = tk.Entry(middle_frame, font=("Helvetica", 12))
qty_entry.pack()

# Buttons for actions
tk.Button(middle_frame, text="Add to Cart", font=("Helvetica", 12), command=add_to_cart).pack(pady=10)
tk.Button(middle_frame, text="Remove from Cart", font=("Helvetica", 12), command=remove_from_cart).pack(pady=10)
tk.Button(middle_frame, text="Show Total Bill", font=("Helvetica", 12), command=show_total).pack(pady=10)

# Cart List Display
tk.Label(right_frame, text="🧾 Cart", font=("Helvetica", 14)).pack(anchor="w")
cart_listbox = tk.Listbox(right_frame, height=25, font=("Helvetica", 12), width=50)
cart_listbox.pack(fill=tk.BOTH, expand=True)

# Populate initial inventory
refresh_inventory_display()

# Start the GUI loop
root.mainloop()
