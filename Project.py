import json
import os
from datetime import datetime

class Product:
    def __init__(self, product_id, name, category, price, quantity, reorder_level):
        self.product_id = product_id
        self.name = name
        self.category = category
        self.price = price
        self.quantity = quantity
        self.reorder_level = reorder_level
    
    def __str__(self):
        return (f"ID: {self.product_id}, Name: {self.name}, Category: {self.category}, "
                f"Price: ${self.price:.2f}, Quantity: {self.quantity}, Reorder Level: {self.reorder_level}")
    
    def needs_reorder(self):
        return self.quantity <= self.reorder_level


class InventoryManager:
    def __init__(self, data_file="inventory.json"):
        self.data_file = data_file
        self.products = {}
        self.load_inventory()
    
    def load_inventory(self):
        if os.path.exists(self.data_file):
            with open(self.data_file, 'r') as file:
                data = json.load(file)
                for product_id, product_data in data.items():
                    self.products[product_id] = Product(
                        product_id=product_id,
                        name=product_data['name'],
                        category=product_data['category'],
                        price=product_data['price'],
                        quantity=product_data['quantity'],
                        reorder_level=product_data['reorder_level']
                    )
    
    def save_inventory(self):
        data = {}
        for product_id, product in self.products.items():
            data[product_id] = {
                'name': product.name,
                'category': product.category,
                'price': product.price,
                'quantity': product.quantity,
                'reorder_level': product.reorder_level
            }
        with open(self.data_file, 'w') as file:
            json.dump(data, file, indent=4)
    
    def add_product(self, product_id, name, category, price, quantity, reorder_level):
        if product_id in self.products:
            print(f"Product with ID {product_id} already exists.")
            return False
        
        self.products[product_id] = Product(
            product_id=product_id,
            name=name,
            category=category,
            price=price,
            quantity=quantity,
            reorder_level=reorder_level
        )
        self.save_inventory()
        print(f"Product {name} added successfully.")
        return True
    
    def update_product(self, product_id, **kwargs):
        if product_id not in self.products:
            print(f"Product with ID {product_id} not found.")
            return False
        
        product = self.products[product_id]
        for key, value in kwargs.items():
            if hasattr(product, key):
                setattr(product, key, value)
        
        self.save_inventory()
        print(f"Product {product_id} updated successfully.")
        return True
    
    def delete_product(self, product_id):
        if product_id not in self.products:
            print(f"Product with ID {product_id} not found.")
            return False
        
        product_name = self.products[product_id].name
        del self.products[product_id]
        self.save_inventory()
        print(f"Product {product_name} (ID: {product_id}) deleted successfully.")
        return True
    
    def get_product(self, product_id):
        return self.products.get(product_id)
    
    def list_products(self):
        if not self.products:
            print("No products in inventory.")
            return
        
        print("\nCurrent Inventory:")
        print("-" * 80)
        for product in self.products.values():
            print(product)
        print("-" * 80)
    
    def search_products(self, search_term):
        results = []
        search_term = search_term.lower()
        
        for product in self.products.values():
            if (search_term in product.name.lower() or 
                search_term in product.category.lower() or 
                search_term == product.product_id.lower()):
                results.append(product)
        
        if not results:
            print("No matching products found.")
            return
        
        print(f"\nSearch Results for '{search_term}':")
        print("-" * 80)
        for product in results:
            print(product)
        print("-" * 80)
    
    def check_low_stock(self):
        low_stock = [p for p in self.products.values() if p.needs_reorder()]
        
        if not low_stock:
            print("No products are below reorder level.")
            return
        
        print("\nLow Stock Alert - Products Below Reorder Level:")
        print("-" * 80)
        for product in low_stock:
            print(product)
        print("-" * 80)
    
    def generate_report(self):
        if not self.products:
            print("No products in inventory to generate report.")
            return
        
        total_value = sum(p.price * p.quantity for p in self.products.values())
        categories = set(p.category for p in self.products.values())
        low_stock_count = sum(1 for p in self.products.values() if p.needs_reorder())
        
        print("\nInventory Report")
        print("=" * 80)
        print(f"Report Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Total Products: {len(self.products)}")
        print(f"Total Inventory Value: ${total_value:.2f}")
        print(f"Categories: {', '.join(categories)}")
        print(f"Products Below Reorder Level: {low_stock_count}")
        print("=" * 80)


def display_menu():
    print("\nInventory Management System")
    print("1. Add Product")
    print("2. Update Product")
    print("3. Delete Product")
    print("4. View All Products")
    print("5. Search Products")
    print("6. Check Low Stock")
    print("7. Generate Report")
    print("8. Exit")


def get_product_input():
    product_id = input("Enter product ID: ").strip()
    name = input("Enter product name: ").strip()
    category = input("Enter product category: ").strip()
    
    while True:
        try:
            price = float(input("Enter product price: "))
            quantity = int(input("Enter product quantity: "))
            reorder_level = int(input("Enter reorder level: "))
            if price < 0 or quantity < 0 or reorder_level < 0:
                raise ValueError("Values cannot be negative")
            break
        except ValueError as e:
            print(f"Invalid input: {e}. Please try again.")
    
    return product_id, name, category, price, quantity, reorder_level


def main():
    inventory = InventoryManager()
    
    while True:
        display_menu()
        choice = input("Enter your choice (1-8): ").strip()
        
        if choice == "1":
            print("\nAdd New Product")
            product_data = get_product_input()
            inventory.add_product(*product_data)
        
        elif choice == "2":
            print("\nUpdate Product")
            product_id = input("Enter product ID to update: ").strip()
            product = inventory.get_product(product_id)
            
            if product:
                print("\nCurrent Product Details:")
                print(product)
                print("\nEnter new values (leave blank to keep current):")
                
                updates = {}
                name = input(f"Name [{product.name}]: ").strip()
                if name: updates['name'] = name
                
                category = input(f"Category [{product.category}]: ").strip()
                if category: updates['category'] = category
                
                price = input(f"Price [{product.price}]: ").strip()
                if price:
                    try:
                        updates['price'] = float(price)
                    except ValueError:
                        print("Invalid price. Update skipped.")
                
                quantity = input(f"Quantity [{product.quantity}]: ").strip()
                if quantity:
                    try:
                        updates['quantity'] = int(quantity)
                    except ValueError:
                        print("Invalid quantity. Update skipped.")
                
                reorder_level = input(f"Reorder Level [{product.reorder_level}]: ").strip()
                if reorder_level:
                    try:
                        updates['reorder_level'] = int(reorder_level)
                    except ValueError:
                        print("Invalid reorder level. Update skipped.")
                
                if updates:
                    inventory.update_product(product_id, **updates)
                else:
                    print("No updates made.")
            else:
                print(f"Product with ID {product_id} not found.")
        
        elif choice == "3":
            print("\nDelete Product")
            product_id = input("Enter product ID to delete: ").strip()
            inventory.delete_product(product_id)
        
        elif choice == "4":
            inventory.list_products()
        
        elif choice == "5":
            print("\nSearch Products")
            search_term = input("Enter product name, category, or ID to search: ").strip()
            inventory.search_products(search_term)
        
        elif choice == "6":
            inventory.check_low_stock()
        
        elif choice == "7":
            inventory.generate_report()
        
        elif choice == "8":
            print("Exiting Inventory Management System. Goodbye!")
            break
        
        else:
            print("Invalid choice. Please enter a number between 1 and 8.")


if __name__ == "__main__":
    main()