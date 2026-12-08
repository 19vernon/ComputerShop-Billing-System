import flet as ft
from datetime import datetime
from supabase import create_client, Client

# ==========================================
# 1. PASTE YOUR SUPABASE KEYS HERE
# ==========================================
SUPABASE_URL = "https://vctexkjqvljkdlipeouj.supabase.co"
SUPABASE_KEY = "sb_publishable_7HgulK0p2BWqcDJRt-vk-w_xEphgBZE"
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)


def main(page: ft.Page):
    page.title = "Computer Shop"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.padding = 10
    page.window.width = 400
    page.window.height = 800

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

    current_cart = []
    total_bill = 0.0
    selected_product = {"name": None}

    # ==========================================
    # HELPER FUNCTIONS
    # ==========================================
    def show_snack(message, is_error=False):
        snack = ft.SnackBar(
            content=ft.Text(message, color=ft.Colors.WHITE),
            bgcolor=ft.Colors.RED_400 if is_error else ft.Colors.GREEN_600
        )
        page.overlay.append(snack)
        snack.open = True
        page.update()

    def format_money(amount):
        return f"₱{amount:.2f}"

    # ==========================================
    # UI COMPONENTS
    # ==========================================
    price_text = ft.Text("No product selected", color=ft.Colors.RED_400, weight=ft.FontWeight.BOLD, size=16)

    def on_product_click(e):
        selected_product["name"] = e.control.data
        price = products[e.control.data]
        price_text.value = f"Price: {format_money(price)}"
        price_text.color = ft.Colors.BLUE_700
        page.update()

    product_list_view = ft.ListView(expand=True, spacing=5, height=150)

    def refresh_product_list():
        product_list_view.controls.clear()
        for name, price in products.items():
            product_list_view.controls.append(
                ft.ListTile(
                    title=ft.Text(name, weight=ft.FontWeight.BOLD),
                    subtitle=ft.Text(format_money(price), color=ft.Colors.GREEN_700),
                    data=name,
                    on_click=on_product_click
                )
            )

    qty_input = ft.TextField(label="Quantity", value="1", keyboard_type=ft.KeyboardType.NUMBER, width=120)
    cart_list = ft.ListView(expand=True, spacing=10, padding=10, height=200)

    total_text = ft.Text("Total Bill: ₱0.00", size=22, weight=ft.FontWeight.BOLD, color=ft.Colors.GREEN_800)
    change_text = ft.Text("Change: ₱0.00", size=16, color=ft.Colors.GREEN_700)
    payment_input = ft.TextField(label="Payment (₱)", keyboard_type=ft.KeyboardType.NUMBER, expand=True)

    add_btn = ft.Button("Add to Cart", bgcolor=ft.Colors.GREEN_600, color=ft.Colors.WHITE, height=50)
    pay_btn = ft.Button("Complete Payment", bgcolor=ft.Colors.BLUE_600, color=ft.Colors.WHITE, height=50)
    clear_btn = ft.Button("New Transaction", bgcolor=ft.Colors.RED_600, color=ft.Colors.WHITE, height=50)

    history_list = ft.ListView(expand=True, spacing=10, padding=10)

    new_prod_name = ft.TextField(label="Product Name", expand=True)
    new_prod_price = ft.TextField(label="Price (₱)", keyboard_type=ft.KeyboardType.NUMBER, expand=True)
    edit_prod_price = ft.TextField(label="New Price (₱)", keyboard_type=ft.KeyboardType.NUMBER, expand=True)

    edit_prod_dropdown = ft.Dropdown(
        label="Select Product to Edit",
        options=[ft.dropdown.Option(text=p, key=p) for p in products.keys()],
        expand=True
    )

    def load_edit_price(e):
        selected = e.control.value
        if selected and selected in products:
            edit_prod_price.value = str(products[selected])
            page.update()

    edit_prod_dropdown.on_change = load_edit_price
    inventory_list = ft.ListView(expand=True, spacing=10, padding=10)

    # ==========================================
    # CLOUD DATABASE FUNCTIONS
    # ==========================================
    def save_transaction(payment, change):
        now = datetime.now().strftime("%b %d, %Y - %I:%M %p")
        items_str = ", ".join([f"{i['name']} (x{i['qty']})" for i in current_cart])

        try:
            # Save to Supabase Cloud
            supabase.table('transactions').insert({
                "date": now, "items": items_str, "total": total_bill,
                "payment": payment, "change": change
            }).execute()

            refresh_history_table()
        except Exception as e:
            show_snack(f"Database Error: {e}", is_error=True)

    def refresh_history_table():
        history_list.controls.clear()

        try:
            # Read from Supabase Cloud
            response = supabase.table('transactions').select("*").order('id', desc=True).execute()

            for row in response.data:
                history_list.controls.append(
                    ft.Card(
                        content=ft.Container(
                            padding=10,
                            content=ft.Column([
                                ft.Text(row['date'], size=12, color=ft.Colors.GREY_700),
                                ft.Text(row['items'], weight=ft.FontWeight.BOLD),
                                ft.Divider(height=1),
                                ft.Row([
                                    ft.Text(f"Total: ₱{row['total']:.2f}"),
                                    ft.Text(f"Pay: ₱{row['payment']:.2f}"),
                                ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                                ft.Text(f"Change: ₱{row['change']:.2f}", color=ft.Colors.GREEN_700,
                                        weight=ft.FontWeight.BOLD)
                            ])
                        )
                    )
                )
        except Exception as e:
            history_list.controls.append(ft.Text(f"Error loading: {e}", color=ft.Colors.RED))

        page.update()

    # ==========================================
    # APP LOGIC
    # ==========================================
    def add_to_cart(e):
        nonlocal total_bill

        if not selected_product["name"]:
            show_snack("Please tap a product first.", is_error=True)
            return

        try:
            qty = int(qty_input.value)
            if qty <= 0:
                raise ValueError
        except ValueError:
            show_snack("Quantity must be 1 or more.", is_error=True)
            return

        price = products[selected_product["name"]]
        subtotal = price * qty
        total_bill += subtotal

        current_cart.append({"name": selected_product["name"], "qty": qty, "price": price, "subtotal": subtotal})

        cart_list.controls.clear()
        for item in current_cart:
            cart_list.controls.append(
                ft.Card(
                    content=ft.Container(
                        padding=10,
                        content=ft.Column([
                            ft.Text(item['name'], weight=ft.FontWeight.BOLD),
                            ft.Row([
                                ft.Text(f"Qty: {item['qty']} x {format_money(item['price'])}"),
                                ft.Text(format_money(item['subtotal']), color=ft.Colors.BLUE_700,
                                        weight=ft.FontWeight.BOLD)
                            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN)
                        ])
                    )
                )
            )

        total_text.value = f"Total Bill: {format_money(total_bill)}"

        selected_product["name"] = None
        price_text.value = "No product selected"
        price_text.color = ft.Colors.RED_400
        qty_input.value = "1"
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
            show_snack(f"Insufficient funds. Need {format_money(total_bill)}", is_error=True)
            return

        change = payment - total_bill
        change_text.value = f"Change: {format_money(change)}"

        save_transaction(payment, change)

        def close_dialog(e):
            success_dialog.open = False
            page.update()

        success_dialog = ft.AlertDialog(
            title=ft.Text("✅ Saved to Cloud!", color=ft.Colors.GREEN_700),
            content=ft.Column([
                ft.Text("Transaction synced to Supabase.", size=14, color=ft.Colors.GREY_700),
                ft.Divider(height=10),
                ft.Row([ft.Text("Total Bill:", weight=ft.FontWeight.BOLD), ft.Text(format_money(total_bill))],
                       alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                ft.Row([ft.Text("Payment:", weight=ft.FontWeight.BOLD), ft.Text(format_money(payment))],
                       alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                ft.Row([ft.Text("Change:", weight=ft.FontWeight.BOLD, size=18),
                        ft.Text(format_money(change), color=ft.Colors.GREEN_700, weight=ft.FontWeight.BOLD, size=18)],
                       alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            ], tight=True, height=150),
            actions=[ft.Button("OK", bgcolor=ft.Colors.BLUE_600, color=ft.Colors.WHITE, on_click=close_dialog)],
            actions_alignment=ft.MainAxisAlignment.CENTER,
        )

        page.overlay.append(success_dialog)
        success_dialog.open = True
        page.update()
        payment_input.value = ""

    pay_btn.on_click = process_payment

    def clear_cart(e):
        nonlocal total_bill
        total_bill = 0.0
        current_cart.clear()
        cart_list.controls.clear()
        total_text.value = "Total Bill: ₱0.00"
        change_text.value = "Change: ₱0.00"
        payment_input.value = ""
        selected_product["name"] = None
        price_text.value = "No product selected"
        price_text.color = ft.Colors.RED_400
        qty_input.value = "1"
        page.update()

    clear_btn.on_click = clear_cart

    def update_inventory_ui():
        edit_prod_dropdown.options = [ft.dropdown.Option(text=p, key=p) for p in products.keys()]
        edit_prod_dropdown.update()
        refresh_product_list()

        inventory_list.controls.clear()
        for name, price in products.items():
            inventory_list.controls.append(
                ft.Card(
                    content=ft.Container(
                        padding=10,
                        content=ft.Row([
                            ft.Text(name, weight=ft.FontWeight.BOLD, expand=True),
                            ft.Text(format_money(price), color=ft.Colors.BLUE_700, weight=ft.FontWeight.BOLD)
                        ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN)
                    )
                )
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
    # LAYOUT
    # ==========================================
    checkout_view = ft.Column([
        ft.Container(height=15),
        ft.Text("Tap a product to select:", size=14, weight=ft.FontWeight.BOLD, color=ft.Colors.GREY_700),
        ft.Container(content=product_list_view, bgcolor=ft.Colors.GREY_100, border_radius=8, padding=5),
        price_text,
        ft.Container(height=10),
        ft.Row([qty_input, add_btn], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
        ft.Divider(),
        ft.Text("Current Cart", size=18, weight=ft.FontWeight.BOLD),
        cart_list,
        ft.Divider(),
        total_text,
        change_text,
        payment_input,
        pay_btn,
        clear_btn,
    ], scroll=ft.ScrollMode.ADAPTIVE)

    history_view = ft.Column([
        ft.Container(height=15),
        ft.Text("Past Transactions (Cloud Sync)", size=18, weight=ft.FontWeight.BOLD),
        ft.Button("Refresh History", on_click=lambda _: refresh_history_table(), bgcolor=ft.Colors.BLUE_600,
                  color=ft.Colors.WHITE),
        history_list
    ], expand=True)

    inventory_view = ft.Column([
        ft.Container(height=15),
        ft.Text("Add New Product", size=16, weight=ft.FontWeight.BOLD),
        new_prod_name,
        new_prod_price,
        ft.Button("Add Product", bgcolor=ft.Colors.GREEN_600, color=ft.Colors.WHITE, on_click=add_product),
        ft.Divider(),
        ft.Text("Edit / Delete Product", size=16, weight=ft.FontWeight.BOLD),
        edit_prod_dropdown,
        edit_prod_price,
        ft.Row([
            ft.Button("Update", bgcolor=ft.Colors.ORANGE_600, color=ft.Colors.WHITE, on_click=update_price,
                      expand=True),
            ft.Button("Delete", bgcolor=ft.Colors.RED_600, color=ft.Colors.WHITE, on_click=delete_product, expand=True),
        ]),
        ft.Divider(),
        ft.Text("Current Inventory", size=16, weight=ft.FontWeight.BOLD),
        inventory_list
    ], scroll=ft.ScrollMode.ADAPTIVE, expand=True)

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
                        ft.Tab(label="Checkout"),
                        ft.Tab(label="History"),
                        ft.Tab(label="Inventory"),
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

    # Load cloud data on startup
    refresh_history_table()
    update_inventory_ui()


ft.run(main)
