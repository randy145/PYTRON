import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from typing import List, Dict, Optional
from pos_core import (
    get_conn, list_categories, list_products_by_category,
    list_technicians, create_service_ticket, update_service_status,
    get_ticket, create_invoice, get_invoice, get_product_stock,
    ShoppingCart, process_payment, complete_sale, generate_receipt, print_receipt
)

class ModernPOSApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Modern POS System")
        self.root.geometry("1200x800")
        self.root.configure(bg='#f5f6fa')
        
        # Configure style
        self.style = ttk.Style()
        self.style.theme_use('clam')
        self._configure_styles()
        
        # Create notebook for tabs
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Create tabs
        self.pos_tab = ttk.Frame(self.notebook)
        self.products_tab = ttk.Frame(self.notebook)
        self.service_tab = ttk.Frame(self.notebook)
        self.invoices_tab = ttk.Frame(self.notebook)
        self.inventory_tab = ttk.Frame(self.notebook)
        
        self.notebook.add(self.pos_tab, text="💰 POS")
        self.notebook.add(self.products_tab, text="📦 Products")
        self.notebook.add(self.service_tab, text="🔧 Service Tickets")
        self.notebook.add(self.invoices_tab, text="🧾 Invoices")
        self.notebook.add(self.inventory_tab, text="📊 Inventory")
        
        self.setup_pos_tab() 
        self.setup_products_tab()
        self.setup_service_tab()
        self.setup_invoices_tab()
        self.setup_inventory_tab()
    
    def _configure_styles(self):
        """Configure modern styles for widgets"""
        self.style.configure('Modern.TFrame', background='#f5f6fa')
        self.style.configure('Title.TLabel', background='#f5f6fa', font=('Arial', 16, 'bold'))
        self.style.configure('Card.TFrame', background='white', relief='raised', borderwidth=1)
        self.style.configure('Accent.TButton', background='#3498db', foreground='white')
        self.style.map('Accent.TButton', background=[('active', '#2980b9')])
    
    def setup_pos_tab(self):
        """Setup the main Point of Sale interface"""
        # Initialize shopping cart
        self.cart = ShoppingCart()
        
        main_frame = ttk.Frame(self.pos_tab, style='Modern.TFrame')
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Split into left (products) and right (cart) panels
        left_frame = ttk.Frame(main_frame, style='Card.TFrame')
        left_frame.pack(side='left', fill='both', expand=True, padx=(0, 10))
        
        right_frame = ttk.Frame(main_frame, style='Card.TFrame', width=400)
        right_frame.pack(side='right', fill='y', expand=False)
        
        # Left panel - Product selection
        ttk.Label(left_frame, text="Product Selection", style='Title.TLabel', background='white').pack(pady=10)
        
        # Category selection for POS tab
        cat_pos_frame = ttk.Frame(left_frame, style='Card.TFrame')
        cat_pos_frame.pack(fill='x', padx=10, pady=(0, 10))
        
        ttk.Label(cat_pos_frame, text="Category:", background='white').pack(side='left', padx=5)
        self.pos_category_var = tk.StringVar()
        self.pos_category_combo = ttk.Combobox(cat_pos_frame, textvariable=self.pos_category_var, state="readonly", width=20)
        self.pos_category_combo.pack(side='left', padx=5)
        self.pos_category_combo.bind('<<ComboboxSelected>>', self.on_pos_category_selected)
        
        # Search frame
        search_frame = ttk.Frame(left_frame, style='Card.TFrame')
        search_frame.pack(fill='x', padx=10, pady=10)
        
        ttk.Label(search_frame, text="Search Products:", background='white').pack(side='left', padx=5)
        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=30)
        search_entry.pack(side='left', padx=5, fill='x', expand=True)
        search_entry.bind('<KeyRelease>', self.search_products)
        
        # Barcode input
        ttk.Label(search_frame, text="Barcode:", background='white').pack(side='left', padx=(20,5))
        self.barcode_var = tk.StringVar()
        barcode_entry = ttk.Entry(search_frame, textvariable=self.barcode_var, width=15)
        barcode_entry.pack(side='left', padx=5)
        barcode_entry.bind('<Return>', self.scan_barcode)
        
        # Products grid
        self.products_frame = ttk.Frame(left_frame, style='Card.TFrame')
        self.products_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Create product buttons grid
        self.create_product_buttons()
        
        # Right panel - Shopping cart
        ttk.Label(right_frame, text="Shopping Cart", style='Title.TLabel', background='white').pack(pady=10)
        
        # Cart display
        cart_display_frame = ttk.Frame(right_frame, style='Card.TFrame')
        cart_display_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        columns = ('Product', 'Qty', 'Price', 'Total')
        self.cart_tree = ttk.Treeview(cart_display_frame, columns=columns, show='headings', height=12)
        
        for col in columns:
            self.cart_tree.heading(col, text=col)
            self.cart_tree.column(col, width=80)
        
        self.cart_tree.column('Product', width=150)
        
        cart_scrollbar = ttk.Scrollbar(cart_display_frame, orient='vertical', command=self.cart_tree.yview)
        self.cart_tree.configure(yscrollcommand=cart_scrollbar.set)
        
        self.cart_tree.pack(side='left', fill='both', expand=True)
        cart_scrollbar.pack(side='right', fill='y')
        
        # Cart controls
        control_frame = ttk.Frame(cart_display_frame, style='Card.TFrame')
        control_frame.pack(fill='x', pady=5)
        
        ttk.Button(control_frame, text="Remove Item", command=self.remove_cart_item).pack(side='left', padx=2)
        ttk.Button(control_frame, text="Clear Cart", command=self.clear_cart).pack(side='left', padx=2)
        
        # Totals display
        totals_frame = ttk.Frame(right_frame, style='Card.TFrame')
        totals_frame.pack(fill='x', padx=10, pady=5)
        
        self.subtotal_label = ttk.Label(totals_frame, text="Subtotal: $0.00", background='white')
        self.subtotal_label.pack(anchor='e')
        
        self.discount_label = ttk.Label(totals_frame, text="Discount: $0.00", background='white')
        self.discount_label.pack(anchor='e')
        
        self.tax_label = ttk.Label(totals_frame, text="Tax: $0.00", background='white')
        self.tax_label.pack(anchor='e')
        
        self.total_label = ttk.Label(totals_frame, text="TOTAL: $0.00", background='white', font=('Arial', 12, 'bold'))
        self.total_label.pack(anchor='e')
        
        # Discount frame
        discount_frame = ttk.Frame(right_frame, style='Card.TFrame')
        discount_frame.pack(fill='x', padx=10, pady=5)
        
        ttk.Label(discount_frame, text="Discount Code:", background='white').pack(side='left', padx=5)
        self.discount_var = tk.StringVar()
        discount_entry = ttk.Entry(discount_frame, textvariable=self.discount_var, width=12)
        discount_entry.pack(side='left', padx=5)
        ttk.Button(discount_frame, text="Apply", command=self.apply_discount).pack(side='left', padx=5)
        
        # Payment buttons
        payment_frame = ttk.Frame(right_frame, style='Card.TFrame')
        payment_frame.pack(fill='x', padx=10, pady=10)
        
        ttk.Button(payment_frame, text="Cash Payment", command=self.cash_payment, 
                style='Accent.TButton').pack(fill='x', pady=2)
        ttk.Button(payment_frame, text="Card Payment", command=self.card_payment,
                style='Accent.TButton').pack(fill='x', pady=2)
        
        # Load categories for POS tab
        self.load_pos_categories()

    
    
    def setup_products_tab(self):
        """Setup the products catalog tab"""
        # Main container
        main_frame = ttk.Frame(self.products_tab, style='Modern.TFrame')
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Title
        title = ttk.Label(main_frame, text="Product Catalog", style='Title.TLabel')
        title.pack(pady=(0, 20))
        
        # Category selection
        cat_frame = ttk.Frame(main_frame, style='Card.TFrame')
        cat_frame.pack(fill='x', padx=10, pady=(0, 20))
        
        ttk.Label(cat_frame, text="Select Category:", background='white').pack(side='left', padx=5)
        self.category_var = tk.StringVar()
        self.category_combo = ttk.Combobox(cat_frame, textvariable=self.category_var, state="readonly")
        self.category_combo.pack(side='left', padx=5, fill='x', expand=True)
        self.category_combo.bind('<<ComboboxSelected>>', self.on_category_selected)
        
        # Products treeview
        tree_frame = ttk.Frame(main_frame, style='Card.TFrame')
        tree_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        columns = ('SKU', 'Name', 'Description', 'Price', 'Status')
        self.products_tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=15)
        
        # Configure columns
        for col in columns:
            self.products_tree.heading(col, text=col)
            self.products_tree.column(col, width=120)
        
        self.products_tree.column('Name', width=200)
        self.products_tree.column('Description', width=300)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=self.products_tree.yview)
        self.products_tree.configure(yscrollcommand=scrollbar.set)
        
        self.products_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        self.load_categories()
    
    def setup_service_tab(self):
        """Setup the service tickets tab"""
        # Create main frames
        main_frame = ttk.Frame(self.service_tab, style='Modern.TFrame')
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Left frame - New ticket form
        left_frame = ttk.Frame(main_frame, style='Card.TFrame')
        left_frame.pack(side='left', fill='both', expand=True, padx=(0, 10))
        
        ttk.Label(left_frame, text="Create Service Ticket", style='Title.TLabel', background='white').pack(pady=10)
        
        # Form fields
        form_frame = ttk.Frame(left_frame, style='Card.TFrame')
        form_frame.pack(fill='x', padx=10, pady=10)
        
        ttk.Label(form_frame, text="Customer Name:", background='white').grid(row=0, column=0, sticky='w', pady=5)
        self.cust_name_entry = ttk.Entry(form_frame, width=30)
        self.cust_name_entry.grid(row=0, column=1, pady=5, padx=5)
        
        ttk.Label(form_frame, text="Device:", background='white').grid(row=1, column=0, sticky='w', pady=5)
        self.device_entry = ttk.Entry(form_frame, width=30)
        self.device_entry.grid(row=1, column=1, pady=5, padx=5)
        
        ttk.Label(form_frame, text="Issue:", background='white').grid(row=2, column=0, sticky='w', pady=5)
        self.issue_text = tk.Text(form_frame, width=30, height=4)
        self.issue_text.grid(row=2, column=1, pady=5, padx=5)
        
        ttk.Label(form_frame, text="Technician:", background='white').grid(row=3, column=0, sticky='w', pady=5)
        self.tech_var = tk.StringVar()
        self.tech_combo = ttk.Combobox(form_frame, textvariable=self.tech_var, state="readonly")
        self.tech_combo.grid(row=3, column=1, pady=5, padx=5, sticky='ew')
        
        # Create ticket button
        ttk.Button(form_frame, text="Create Ticket", command=self.create_ticket, style='Accent.TButton').grid(row=4, column=1, pady=10, sticky='e')
        
        # Right frame - Tickets list
        right_frame = ttk.Frame(main_frame, style='Card.TFrame')
        right_frame.pack(side='right', fill='both', expand=True, padx=(10, 0))
        
        ttk.Label(right_frame, text="Active Tickets", style='Title.TLabel', background='white').pack(pady=10)
        
        # Tickets treeview
        columns = ('ID', 'Customer', 'Device', 'Status', 'Technician', 'Created')
        self.tickets_tree = ttk.Treeview(right_frame, columns=columns, show='headings', height=15)
        
        for col in columns:
            self.tickets_tree.heading(col, text=col)
            self.tickets_tree.column(col, width=100)
        
        scrollbar = ttk.Scrollbar(right_frame, orient='vertical', command=self.tickets_tree.yview)
        self.tickets_tree.configure(yscrollcommand=scrollbar.set)
        
        self.tickets_tree.pack(side='left', fill='both', expand=True, padx=10, pady=10)
        scrollbar.pack(side='right', fill='y', pady=10)
        
        self.tickets_tree.bind('<<TreeviewSelect>>', self.on_ticket_selected)
        
        # Status update frame
        status_frame = ttk.Frame(right_frame, style='Card.TFrame')
        status_frame.pack(fill='x', padx=10, pady=10)
        
        ttk.Label(status_frame, text="Update Status:", background='white').pack(side='left', padx=5)
        self.status_var = tk.StringVar()
        self.status_combo = ttk.Combobox(status_frame, textvariable=self.status_var, 
                                    values=['queued', 'diagnosing', 'repairing', 'ready', 'closed'],
                                    state="readonly")
        self.status_combo.pack(side='left', padx=5, fill='x', expand=True)
        ttk.Button(status_frame, text="Update", command=self.update_ticket_status).pack(side='left', padx=5)
        
        self.load_technicians()
        self.load_tickets()
    
    def setup_invoices_tab(self):
        """Setup the invoices tab"""
        main_frame = ttk.Frame(self.invoices_tab, style='Modern.TFrame')
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        ttk.Label(main_frame, text="Invoice Management", style='Title.TLabel').pack(pady=(0, 20))
        
        # Simple message for now
        info_frame = ttk.Frame(main_frame, style='Card.TFrame')
        info_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        ttk.Label(info_frame, text="Invoice functionality will be implemented here", 
                background='white', font=('Arial', 12)).pack(expand=True)
    
    def setup_inventory_tab(self):
        """Setup the inventory tab"""
        main_frame = ttk.Frame(self.inventory_tab, style='Modern.TFrame')
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        ttk.Label(main_frame, text="Inventory Management", style='Title.TLabel').pack(pady=(0, 20))
        
        # Simple message for now
        info_frame = ttk.Frame(main_frame, style='Card.TFrame')
        info_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        ttk.Label(info_frame, text="Inventory tracking will be implemented here", 
                background='white', font=('Arial', 12)).pack(expand=True)
    
    def get_all_products(self):
        """Get all active products"""
        with get_conn() as con:
            products = con.execute("""
                SELECT id, sku, name, description, price_cents, stock_quantity  --  Added description here
                FROM products 
                WHERE active=1 
                ORDER BY name
            """).fetchall()
        return [dict(product) for product in products]

    
    def create_product_buttons(self):
        """Create grid of product buttons with hover tooltips"""
        # Clear existing buttons
        for widget in self.products_frame.winfo_children():
            widget.destroy()
        
        # Get products based on selected category
        products = self.get_products_for_pos_category()
        
    # Create buttons in 4-column grid
        for i, product in enumerate(products):
            row = i // 4
            col = i % 4
            
            btn_text = f"{product['name']}\n${product['price_cents']/100:.2f}\nStock: {product['stock_quantity']}"
            btn = ttk.Button(
                self.products_frame, 
                text=btn_text,
                command=lambda p=product: self.add_to_cart(p['id']),
                width=15
            )
            btn.grid(row=row, column=col, padx=5, pady=5, sticky='nsew')
            
            # Add hover tooltip
            self.add_button_tooltip(btn, product)
            
            # Configure grid weights for resizing
            self.products_frame.grid_columnconfigure(col, weight=1)
            self.products_frame.grid_rowconfigure(row, weight=1)

    def add_button_tooltip(self, button, product):
        """Add hover tooltip to product button"""
        # Create tooltip window (initially hidden)
        tooltip = tk.Toplevel(button)
        tooltip.wm_overrideredirect(True)
        tooltip.wm_geometry("+0+0")
        tooltip.withdraw()  # Hide initially
        
        # Tooltip content
        tooltip_frame = ttk.Frame(tooltip, style='Card.TFrame', relief='solid', borderwidth=1)
        tooltip_frame.pack(fill='both', expand=True, padx=1, pady=1)
        
        # Product details in tooltip
        ttk.Label(tooltip_frame, text=product['name'], font=('Arial', 10, 'bold'), 
                background='white', wraplength=200).pack(padx=8, pady=(8, 0), anchor='w')
        
        # Description (if available)
        if product.get('description'):
            desc_text = product['description']
            # Limit description length for tooltip
            if len(desc_text) > 100:
                desc_text = desc_text[:100] + "..."
            ttk.Label(tooltip_frame, text=desc_text, background='white', 
                    wraplength=200, justify='left').pack(padx=8, pady=(4, 0), anchor='w')
        
        # Price and stock
        price_stock_frame = ttk.Frame(tooltip_frame, style='Card.TFrame')
        price_stock_frame.pack(fill='x', padx=8, pady=(4, 8))
        
        ttk.Label(price_stock_frame, text=f"${product['price_cents']/100:.2f}", 
                background='white', font=('Arial', 9, 'bold')).pack(side='left')
        ttk.Label(price_stock_frame, text=f"Stock: {product['stock_quantity']}", 
                background='white', font=('Arial', 9)).pack(side='right')
        
        # Hover events
        def show_tooltip(event):
            # Position tooltip to the right of the button
            x = button.winfo_rootx() + button.winfo_width() + 5
            y = button.winfo_rooty()
            tooltip.wm_geometry(f"+{x}+{y}")
            tooltip.deiconify()
        
        def hide_tooltip(event):
            tooltip.withdraw()
        
        def hide_tooltip_enter_tooltip(event):
            # Keep tooltip visible if mouse enters tooltip
            pass
        
        def hide_tooltip_leave_tooltip(event):
            tooltip.withdraw()
        
        # Bind events to button
        button.bind('<Enter>', show_tooltip)
        button.bind('<Leave>', hide_tooltip)
        
        # Bind events to tooltip (so it stays visible when mouse moves to tooltip)
        tooltip.bind('<Enter>', hide_tooltip_enter_tooltip)
        tooltip.bind('<Leave>', hide_tooltip_leave_tooltip)
    
    def search_products(self, event=None):
        """Search products by name or SKU with category filtering"""
        search_term = self.search_var.get().lower()
        selected_category = self.pos_category_var.get()
        
        if not search_term:
            self.create_product_buttons()
            return
        
        # Build query based on category filter
        if selected_category == "All Categories" or not selected_category:
            query = """
                SELECT id, sku, name, description, price_cents, stock_quantity  # <- Added description
                FROM products 
                WHERE active=1 AND (name LIKE ? OR sku LIKE ?)
                ORDER BY name
            """
            params = (f'%{search_term}%', f'%{search_term}%')
        else:
            with get_conn() as con:
                cat_row = con.execute("SELECT id FROM categories WHERE name=?", (selected_category,)).fetchone()
                if cat_row:
                    query = """
                        SELECT id, sku, name, description, price_cents, stock_quantity  # <- Added description
                        FROM products 
                        WHERE active=1 AND category_id=? AND (name LIKE ? OR sku LIKE ?)
                        ORDER BY name
                    """
                    params = (cat_row['id'], f'%{search_term}%', f'%{search_term}%')
                else:
                    query = """
                        SELECT id, sku, name, description, price_cents, stock_quantity  # <- Added description
                        FROM products 
                        WHERE active=1 AND (name LIKE ? OR sku LIKE ?)
                        ORDER BY name
                    """
                    params = (f'%{search_term}%', f'%{search_term}%')
        
        with get_conn() as con:
            products = con.execute(query, params).fetchall()
        
        # Clear and create filtered buttons
        for widget in self.products_frame.winfo_children():
            widget.destroy()
        
        for i, product in enumerate(products):
            row = i // 4
            col = i % 4
            
            btn_text = f"{product['name']}\n${product['price_cents']/100:.2f}"
            btn = ttk.Button(
                self.products_frame, 
                text=btn_text,
                command=lambda p=dict(product): self.add_to_cart(p['id']),
                width=15
            )
            btn.grid(row=row, column=col, padx=5, pady=5, sticky='nsew')
            
            # Add hover tooltip to searched products too
            self.add_button_tooltip(btn, dict(product))
    
    def scan_barcode(self, event=None):
        """Add product to cart by barcode/SKU"""
        barcode = self.barcode_var.get().strip()
        if not barcode:
            return
        
        with get_conn() as con:
            product = con.execute("""
                SELECT id FROM products WHERE sku=? AND active=1
            """, (barcode,)).fetchone()
        
        if product:
            self.add_to_cart(product['id'])
            self.barcode_var.set('')  # Clear barcode field
        else:
            messagebox.showerror("Error", "Product not found")
    
    def add_to_cart(self, product_id):
        """Add product to shopping cart"""
        try:
            self.cart.add_item(product_id, 1)
            self.update_cart_display()
        except ValueError as e:
            messagebox.showerror("Error", str(e))
    
    def remove_cart_item(self):
        """Remove selected item from cart"""
        selection = self.cart_tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select an item to remove")
            return
        
        item = self.cart_tree.item(selection[0])
        product_name = item['values'][0]
        
        for cart_item in self.cart.items:
            if cart_item['name'] == product_name:
                self.cart.remove_item(cart_item['product_id'])
                break
        
        self.update_cart_display()
    
    def clear_cart(self):
        """Clear entire shopping cart"""
        self.cart.clear()
        self.update_cart_display()
    
    def apply_discount(self):
        """Apply discount to cart"""
        discount_code = self.discount_var.get().strip().upper()
        
        # Define discount codes
        discounts = {
            'VIP10': ('percentage', 10),  # 10% off
            'WELCOME5': ('fixed', 5),     # $5 off
            'SALE20': ('percentage', 20)  # 20% off
        }
        
        if discount_code in discounts:
            discount_type, value = discounts[discount_code]
            self.cart.apply_discount(discount_type, value, discount_code)
            self.update_cart_display()
            messagebox.showinfo("Success", f"Discount applied: {discount_code}")
        else:
            messagebox.showerror("Error", "Invalid discount code")
    
    def update_cart_display(self):
        """Update cart display with current items and totals"""
        # Clear existing items
        for item in self.cart_tree.get_children():
            self.cart_tree.delete(item)
        
        # Add cart items
        for item in self.cart.items:
            self.cart_tree.insert('', 'end', values=(
                item['name'],
                item['quantity'],
                f"${item['unit_price_cents']/100:.2f}",
                f"${item['line_total_cents']/100:.2f}"
            ))
        
        # Update totals
        summary = self.cart.get_summary()
        self.subtotal_label.config(text=f"Subtotal: ${summary['subtotal']:.2f}")
        self.discount_label.config(text=f"Discount: ${summary['discount_amount']:.2f}")
        self.tax_label.config(text=f"Tax: ${summary['tax_amount']:.2f}")
        self.total_label.config(text=f"TOTAL: ${summary['grand_total']:.2f}")
    
    def cash_payment(self):
        """Process cash payment"""
        if not self.cart.items:
            messagebox.showwarning("Warning", "Cart is empty")
            return
        
        summary = self.cart.get_summary()
        amount = simpledialog.askfloat(
            "Cash Payment", 
            f"Total: ${summary['grand_total']:.2f}\nEnter amount tendered:",
            minvalue=summary['grand_total']
        )
        
        if amount is not None:
            payment_result = process_payment(
                self.cart, 
                'cash', 
                int(amount * 100)  # Convert to cents
            )
            
            self.finalize_payment(payment_result)
    
    def card_payment(self):
        """Process card payment"""
        if not self.cart.items:
            messagebox.showwarning("Warning", "Cart is empty")
            return
        
        # Simulate card payment processing
        payment_result = process_payment(self.cart, 'card')
        self.finalize_payment(payment_result)
    
    def finalize_payment(self, payment_result):
        """Finalize payment and complete sale"""
        if payment_result['success']:
            try:
                sale_result = complete_sale(self.cart, payment_result)
                receipt_data = sale_result['receipt_data']
                
                # Print receipt
                print_receipt(receipt_data)
                
                # Show success message
                change_msg = ""
                if 'change_due_cents' in payment_result:
                    change_msg = f"\nChange: ${payment_result['change_due_cents']/100:.2f}"
                
                messagebox.showinfo(
                    "Payment Successful", 
                    f"Sale completed successfully!{change_msg}\n\nInvoice: {receipt_data['invoice_number']}"
                )
                
                # Clear cart and update display
                self.cart.clear()
                self.update_cart_display()
                self.discount_var.set('')
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to complete sale: {str(e)}")
        else:
            messagebox.showerror("Payment Failed", payment_result['message'])
    
    def load_categories(self):
        """Load categories into the combobox"""
        categories = list_categories()
        cat_names = [cat['name'] for cat in categories]
        self.category_combo['values'] = cat_names
        if cat_names:
            self.category_combo.set(cat_names[0])
            self.on_category_selected()
    
    def on_category_selected(self, event=None):
        """Handle category selection"""
        category_name = self.category_var.get()
        if not category_name:
            return
            
        with get_conn() as con:
            cat_row = con.execute("SELECT id FROM categories WHERE name=?", (category_name,)).fetchone()
            if cat_row:
                products = list_products_by_category(cat_row['id'])
                self.update_products_tree(products)
    
    def update_products_tree(self, products):
        """Update the products treeview with products"""
        # Clear existing items
        for item in self.products_tree.get_children():
            self.products_tree.delete(item)
            
        # Add products
        for product in products:
            price = f"${product['price_cents'] / 100:.2f}"
            status = "Active" if product['active'] else "Inactive"
            self.products_tree.insert('', 'end', values=(
                product['sku'], product['name'], product['description'], price, status
            ))
    
    def load_technicians(self):
        """Load technicians into the combobox"""
        technicians = list_technicians()
        tech_names = [tech['name'] for tech in technicians]
        self.tech_combo['values'] = tech_names
        if tech_names:
            self.tech_combo.set(tech_names[0])
    
    def load_tickets(self):
        """Load service tickets into the treeview"""
        for item in self.tickets_tree.get_children():
            self.tickets_tree.delete(item)
            
        with get_conn() as con:
            tickets = con.execute("""
                SELECT st.id, st.cust_name, st.device, st.status, t.name as tech_name, st.created_at
                FROM service_tickets st
                LEFT JOIN technicians t ON st.technician_id = t.id
                ORDER BY st.created_at DESC
            """).fetchall()
            
            for ticket in tickets:
                self.tickets_tree.insert('', 'end', values=(
                    ticket['id'], ticket['cust_name'], ticket['device'], 
                    ticket['status'], ticket['tech_name'] or 'Unassigned',
                    ticket['created_at']
                ))
    
    def create_ticket(self):
        """Create a new service ticket"""
        cust_name = self.cust_name_entry.get().strip()
        device = self.device_entry.get().strip()
        issue = self.issue_text.get("1.0", "end-1c").strip()
        tech_name = self.tech_var.get()
        
        if not cust_name or not issue:
            messagebox.showerror("Error", "Customer name and issue are required")
            return
            
        # Get technician ID
        tech_id = None
        if tech_name:
            with get_conn() as con:
                tech = con.execute("SELECT id FROM technicians WHERE name=?", (tech_name,)).fetchone()
                if tech:
                    tech_id = tech['id']
        
        try:
            ticket_id = create_service_ticket(cust_name, device, issue, tech_id)
            messagebox.showinfo("Success", f"Ticket #{ticket_id} created successfully")
            
            # Clear form
            self.cust_name_entry.delete(0, 'end')
            self.device_entry.delete(0, 'end')
            self.issue_text.delete("1.0", 'end')
            
            self.load_tickets()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to create ticket: {str(e)}")
    
    def on_ticket_selected(self, event):
        """Handle ticket selection"""
        selection = self.tickets_tree.selection()
        if selection:
            item = self.tickets_tree.item(selection[0])
            status = item['values'][3]  # Status is 4th column
            self.status_var.set(status)
    
    def update_ticket_status(self):
        """Update the status of selected ticket"""
        selection = self.tickets_tree.selection()
        if not selection:
            messagebox.showerror("Error", "Please select a ticket")
            return
            
        new_status = self.status_var.get()
        if not new_status:
            messagebox.showerror("Error", "Please select a status")
            return
            
        item = self.tickets_tree.item(selection[0])
        ticket_id = item['values'][0]  # ID is first column
        
        try:
            update_service_status(ticket_id, new_status)
            messagebox.showinfo("Success", f"Ticket #{ticket_id} status updated to {new_status}")
            self.load_tickets()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to update ticket: {str(e)}")
            
    def load_pos_categories(self):
        """Load categories into the POS tab combobox"""
        categories = list_categories()
        cat_names = [cat['name'] for cat in categories]
        # Add "All Categories" option at the beginning
        all_categories = ["All Categories"] + cat_names
        self.pos_category_combo['values'] = all_categories
        if all_categories:
            self.pos_category_combo.set("All Categories")

    def on_pos_category_selected(self, event=None):
        """Handle category selection in POS tab"""
        self.create_product_buttons()

    def get_products_for_pos_category(self):
        """Get products filtered by selected category in POS tab"""
        selected_category = self.pos_category_var.get()
        
        if selected_category == "All Categories" or not selected_category:
            return self.get_all_products()
        
    # Get products for specific category
        with get_conn() as con:
            cat_row = con.execute("SELECT id FROM categories WHERE name=?", (selected_category,)).fetchone()
            if cat_row:
                products = con.execute("""
                    SELECT id, sku, name, description, price_cents, stock_quantity 
                    FROM products 
                    WHERE category_id=? AND active=1 
                    ORDER BY name
                """, (cat_row['id'],)).fetchall()
                return [dict(product) for product in products]
        
        return []

def main():
    root = tk.Tk()
    app = ModernPOSApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()