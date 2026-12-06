import flet as ft
from datetime import datetime


def main(page: ft.Page):
    page.title = "Computer Shop Billing System"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.padding = 20
    page.window.width = 1000
    page.window.height = 700

    # ==========================================
    # DATA
    # ==========================================
    products = {
        "Basic Office Wireless Mouse": 300.00,
        "Mechanical Keyboard": 1000.00,
        "Gaming Monitor": 5500.00,
        "USB Flash Drive": 350.00,
        "Headset": 800.00
    }

    transaction_history = []
    current_cart = []
    total_bill = 0.0

    # ==========================================
    # HELPER FUNCTIONS & UI COMPONENTS
    # ==========================================
    def show_snack(message, is_error=False):
        snack = ft.SnackBar(
            content=ft.Text(message),
            bgcolor=ft.Colors.RED_400 if is_error else ft.Colors.GREEN_400
        )
        page.overlay.append(snack)
        snack.open = True
        page.update()

    def format_money(amount):
        return f"₱{amount:.2f}"

    # --- Checkout Controls ---
    product_dropdown = ft.Dropdown(
        label="Select Product",
        options=[ft.dropdown.Option(key=p) for p in products.keys()],
        width=300,
    )

    price_text = ft.Text("Price: ₱0.00", color=ft.Colors.BLUE_700, weight=ft.FontWeight.BOLD)
    qty_input = ft.TextField(label="Quantity", value="1", width=150, keyboard_type=ft.KeyboardType.NUMBER)

    cart_table = ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("Product")),
            ft.DataColumn(ft.Text("Price"), numeric=True),
            ft.DataColumn(ft.Text("Qty"), numeric=True),
            ft.DataColumn(ft.Text("Subtotal"), numeric=True),
        ],
        rows=[]
    )

    total_text = ft.Text("Total Bill: ₱0.00", size=24, weight=ft.FontWeight.BOLD)
    change_text = ft.Text("Change: ₱0.00", size=18, color=ft.Colors.GREEN_700)
    payment_input = ft.TextField(label="Payment (₱)", width=200, keyboard_type=ft.KeyboardType.NUMBER)

    add_btn = ft.Button("Add to Cart", bgcolor=ft.Colors.GREEN_600, color=ft.Colors.WHITE)
    pay_btn = ft.Button("Complete Payment", bgcolor=ft.Colors.BLUE_600, color=ft.Colors.WHITE)
    clear_btn = ft.Button("New Transaction", bgcolor=ft.Colors.RED_600, color=ft.Colors.WHITE)

    # --- History Controls ---
    history_table = ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("Date & Time")),
            ft.DataColumn(ft.Text("Items")),
            ft.DataColumn(ft.Text("Total"), numeric=True),
            ft.DataColumn(ft.Text("Payment"), numeric=True),
            ft.DataColumn(ft.Text("Change"), numeric=True),
        ],
        rows=[]
    )

    # --- Inventory Controls ---
    new_prod_name = ft.TextField(label="Product Name", width=250)
    new_prod_price = ft.TextField(label="Price (₱)", width=150, keyboard_type=ft.KeyboardType.NUMBER)

    edit_prod_dropdown = ft.Dropdown(
        label="Select Product",
        options=[ft.dropdown.Option(key=p) for p in products.keys()],
        width=250,
    )
    edit_prod_price = ft.TextField(label="New Price (₱)", width=150, keyboard_type=ft.KeyboardType.NUMBER)

    inventory_table = ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("Product Name")),
            ft.DataColumn(ft.Text("Current Price"), numeric=True),
        ],
        rows=[]
    )

    # ==========================================
    # LOGIC FUNCTIONS
    # ==========================================

    def update_price_label(e):
        if product_dropdown.value:
            price_text.value = f"Price: {format_money(products[product_dropdown.value])}"
        else:
            price_text.value = "Price: ₱0.00"
        page.update()

    product_dropdown.on_change = update_price_label

    def add_to_cart(e):
        nonlocal total_bill
        selected = product_dropdown.value
        if not selected:
            show_snack("Please select a product.", is_error=True)
            return

        try:
            qty = int(qty_input.value)
            if qty <= 0:
                raise ValueError
        except ValueError:
            show_snack("Quantity must be 1 or more.", is_error=True)
            return

        price = products[selected]
        subtotal = price * qty
        total_bill += subtotal

        current_cart.append({"name": selected, "qty": qty, "price": price, "subtotal": subtotal})

        # Update Cart Table
        cart_table.rows.clear()
        for item in current_cart:
            cart_table.rows.append(
                ft.DataRow(cells=[
                    ft.DataCell(ft.Text(item['name'])),
                    ft.DataCell(ft.Text(format_money(item['price']))),
                    ft.DataCell(ft.Text(str(item['qty']))),
                    ft.DataCell(ft.Text(format_money(item['subtotal']))),
                ])
            )

        total_text.value = f"Total Bill: {format_money(total_bill)}"

        # Clear inputs
        product_dropdown.value = None
        qty_input.value = "1"
        price_text.value = "Price: ₱0.00"
        page.update()

    add_btn.on_click = add_to_cart

    def process_payment(e):
        nonlocal total_bill
        if total_bill == 0:
            show_snack("Cart is empty.", is_error=True)
            return

        try:
            payment = float(payment_input.value)
        except ValueError:
            show_snack("Please enter a valid payment amount.", is_error=True)
            return

        if payment < total_bill:
            show_snack(f"Insufficient funds. Need at least {format_money(total_bill)}", is_error=True)
            return

        change = payment - total_bill
        change_text.value = f"Change: {format_money(change)}"

        # Save transaction
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        items_str = ", ".join([f"{i['name']} (x{i['qty']})" for i in current_cart])

        transaction_history.append({
            "date": now, "items": items_str, "total": total_bill, "payment": payment, "change": change
        })

        # Update History Table
        history_table.rows.clear()
        for t in reversed(transaction_history):
            history_table.rows.append(
                ft.DataRow(cells=[
                    ft.DataCell(ft.Text(t['date'])),
                    ft.DataCell(ft.Text(t['items'])),
                    ft.DataCell(ft.Text(format_money(t['total']))),
                    ft.DataCell(ft.Text(format_money(t['payment']))),
                    ft.DataCell(ft.Text(format_money(t['change']))),
                ])
            )

        show_snack(f"Payment successful! Change: {format_money(change)}")
        payment_input.value = ""
        page.update()

    pay_btn.on_click = process_payment

    def clear_cart(e):
        nonlocal total_bill
        total_bill = 0.0
        current_cart.clear()
        cart_table.rows.clear()
        total_text.value = "Total Bill: ₱0.00"
        change_text.value = "Change: ₱0.00"
        payment_input.value = ""
        product_dropdown.value = None
        qty_input.value = "1"
        price_text.value = "Price: ₱0.00"
        page.update()

    clear_btn.on_click = clear_cart

    # --- Inventory Logic ---
    def update_inventory_ui():
        # Update Dropdowns
        product_dropdown.options = [ft.dropdown.Option(key=p) for p in products.keys()]
        edit_prod_dropdown.options = [ft.dropdown.Option(key=p) for p in products.keys()]

        # Update Table
        inventory_table.rows.clear()
        for name, price in products.items():
            inventory_table.rows.append(
                ft.DataRow(cells=[
                    ft.DataCell(ft.Text(name)),
                    ft.DataCell(ft.Text(format_money(price))),
                ])
            )
        page.update()

    def add_product(e):
        name = new_prod_name.value.strip().title()
        try:
            price = float(new_prod_price.value)
            if not name or price <= 0:
                raise ValueError
        except ValueError:
            show_snack("Invalid name or price.", is_error=True)
            return

        if name in products:
            show_snack("Product already exists.", is_error=True)
            return

        products[name] = price
        new_prod_name.value = ""
        new_prod_price.value = ""
        update_inventory_ui()
        show_snack(f"Added {name}!")

    def load_edit_price(e):
        if edit_prod_dropdown.value:
            edit_prod_price.value = str(products[edit_prod_dropdown.value])
            page.update()

    edit_prod_dropdown.on_change = load_edit_price

    def update_price(e):
        selected = edit_prod_dropdown.value
        try:
            new_price = float(edit_prod_price.value)
            if not selected or new_price <= 0:
                raise ValueError
        except ValueError:
            show_snack("Select product and enter valid price.", is_error=True)
            return

        products[selected] = new_price
        edit_prod_price.value = ""
        update_inventory_ui()

        if product_dropdown.value == selected:
            price_text.value = f"Price: {format_money(new_price)}"
            page.update()

        show_snack("Price updated!")

    def delete_product(e):
        selected = edit_prod_dropdown.value
        if not selected:
            show_snack("Select a product to delete.", is_error=True)
            return

        del products[selected]
        edit_prod_dropdown.value = None
        edit_prod_price.value = ""
        update_inventory_ui()
        show_snack("Product deleted!")

    # ==========================================
    # LAYOUT / PAGE STRUCTURE
    # ==========================================

    # TAB 1: Checkout
    checkout_view = ft.Row([
        # Left side (Inputs)
        ft.Column([
            product_dropdown,
            price_text,
            qty_input,
            add_btn,
            ft.Divider(),
            payment_input,
            pay_btn,
        ], width=320),

        # Right side (Cart)
        ft.Column([
            ft.Text("Current Cart", size=20, weight=ft.FontWeight.BOLD),
            ft.Row([cart_table], scroll=ft.ScrollMode.AUTO, height=300),
            total_text,
            change_text,
            clear_btn
        ], expand=True)
    ], alignment=ft.MainAxisAlignment.START, vertical_alignment=ft.CrossAxisAlignment.START)

    # TAB 2: History
    history_view = ft.Column([
        ft.Text("Past Transactions", size=20, weight=ft.FontWeight.BOLD),
        ft.Row([history_table], scroll=ft.ScrollMode.AUTO)
    ])

    # TAB 3: Inventory
    inventory_view = ft.Row([
        # Left side (Forms)
        ft.Column([
            ft.Text("Add New Product", size=18, weight=ft.FontWeight.BOLD),
            new_prod_name,
            new_prod_price,
            ft.Button("Add Product", bgcolor=ft.Colors.GREEN_600, color=ft.Colors.WHITE, on_click=add_product),
            ft.Divider(),
            ft.Text("Edit / Delete Product", size=18, weight=ft.FontWeight.BOLD),
            edit_prod_dropdown,
            edit_prod_price,
            ft.Row([
                ft.Button("Update Price", bgcolor=ft.Colors.ORANGE_600, color=ft.Colors.WHITE, on_click=update_price),
                ft.Button("Delete", bgcolor=ft.Colors.RED_600, color=ft.Colors.WHITE, on_click=delete_product),
            ])
        ], width=350),

        # Right side (Table)
        ft.Column([
            ft.Text("Current Inventory", size=20, weight=ft.FontWeight.BOLD),
            ft.Row([inventory_table], scroll=ft.ScrollMode.AUTO)
        ], expand=True)
    ], alignment=ft.MainAxisAlignment.START, vertical_alignment=ft.CrossAxisAlignment.START)

    # BUILD TABS (Flet 1.0+ Structure)
    tabs = ft.Tabs(
        selected_index=0,
        animation_duration=300,
        length=3,
        expand=1,
        content=ft.Column(
            expand=True,
            controls=[
                ft.TabBar(
                    tabs=[
                        ft.Tab(label="Checkout Counter"),
                        ft.Tab(label="Transaction History"),
                        ft.Tab(label="Manage Inventory"),
                    ]
                ),
                ft.TabBarView(
                    expand=True,
                    controls=[
                        checkout_view,
                        history_view,
                        inventory_view,
                    ]
                ),
            ]
        )
    )

    page.add(tabs)

    # Initialize inventory table on load
    update_inventory_ui()


# This forces it to open in your web browser
ft.run(main, view=ft.AppView.WEB_BROWSER, port=8080)