from utils.helper import OldItemsInfo, NewItemsinfo, IndividualInfo
from utils.input_helper import get_date_time, get_choice, get_positive_float, get_positive_int, get_string
from management import Company
from utils.exception_handling import ApplicationError


def show_menu() -> None:
    print("\n" + "=" * 40)
    print("        RETAIL MANAGEMENT SYSTEM")
    print("=" * 40)
    print("1. Add Customer")
    print("2. Add Supplier")
    print("3. Make Purchase")
    print("4. Make Sale")
    print("5. Exit")
    print("=" * 40)


def add_customer(company: Company) -> None:
    print("\n--- Add Customer ---")

    name = get_string("Name: ")
    age = get_positive_int("Age: ")
    address = get_string("Address: ")
    national_id = get_string("National ID: ")
    phone = get_string("Phone: ")
    email = get_string("Email: ")
    data:IndividualInfo = {
        "name": name,
        "age": age,
        "address": address,
        "national_id": national_id,
        "phone": phone,
        "email": email
    }
    customer_id = company.add_stakeholders(
        status="Customer",
        data=data
    )
    print(f"Customer added successfully. ID: {customer_id}")


def add_supplier(company: Company) -> None:
    print("\n--- Add Supplier ---")

    name = get_string("Name: ")
    age = get_positive_int("Age: ")
    address = get_string("Address: ")
    national_id = get_string("National ID: ")
    phone = get_string("Phone: ")
    email = get_string("Email: ")
    data:IndividualInfo = {
        "name": name,
        "age": age,
        "address": address,
        "email": email,
        "phone": phone,
        "national_id": national_id
    }
    supplier_id = company.add_stakeholders(
        status="Supplier",
        data=data
    )
    print(f"Supplier added successfully. ID: {supplier_id}")


def process_invalid_items(possible: dict[str, bool|None|tuple[int, int]]) -> dict[str, None|bool|tuple[int, int]]:
    """Filter out invalid items from purchase validation.
    
    Returns
    ------
    
    Only the items that are either assigned 
    * None : if id is not present
    * tuple : if quantity is exceeding max capacity"""

    return {
        product_id: status for product_id, status in possible.items()
        if status is not True 
    }



def display_invalid_items(invalid_items: dict[str, bool|None|tuple[int, int]]) -> None:
    """Print validation errors for products."""
    print("Purchase cannot be completed")

    for product_id, status in invalid_items.items():
        if status is None:
            print(f"Product with ID {product_id} is not found!")

        elif isinstance(status, tuple):
            print(f"Error for product {product_id}: Requested {status[0]}, max allowed is {status[1]}")



def make_purchase(company: Company) -> None:
    print("\n--- Make Purchase ---")

    supplier_id = get_string("Supplier ID: ")
    payment_method = get_string("Payment method: ")
    input_date_time = get_date_time()
    
    print("Purchase options:\n 1. Old products\n 2. New products\n 3. Both\n (Press Enter to escape)")
    choice = get_choice("Enter choice: ", ["1", "2", "3"])
    
    if choice is None:
        return

    old_items:list[dict[str, OldItemsInfo]] = []
    new_items: list[NewItemsinfo] = []

    # Fetch old items if choice is 1 or 3
    if choice in ("1", "3"):
        old_items, possible = purchase_old_items(company, payment_method)
        invalid_items = process_invalid_items(possible)
        if invalid_items:
            display_invalid_items(invalid_items)
            return

    # Fetch new items if choice is 2 or 3
    if choice in ("2", "3"):
        new_items = purchase_new_items(payment_method)

    # Execute purchase
    result = company.make_purchase(
        supplier_id=supplier_id,
        input_date_time=input_date_time,
        payment_method=payment_method,
        old_items=old_items,
        new_items=new_items
    )
    # Show results for new items if any were created
    if choice in ("2", "3") and isinstance(result, dict):
        print("Product name : Product id")
    
        for name, pid in result.items():
            print(f"{name} : {pid}")

    print("Purchase completed successfully.")


    

def purchase_old_items(company:Company, payment_method:str) -> tuple[
    list[dict[str, OldItemsInfo]],  dict[str, bool|None|tuple[int, int]]
                        ]:
    old_items: list[dict[str, OldItemsInfo]] = []
    iteration = 0

    while True:
        single_item: dict[str, OldItemsInfo] = {}
        if iteration>0:
            choice = input(
                "\nPress Enter if you don't want to purchase more"
                " or anyother key if you want so: ")
        
            if not choice:
                break

        product_id = get_string(
            "\nEnter existing product ID "
        )

        quantity = get_positive_int("Quantity: ")
        purchase_price = get_positive_float("Cost per unit: ")
        sale_price = get_positive_float("Selling price per unit: ")
        single_item[product_id] = {
            "quantity": quantity,
            "purchase_price": purchase_price,
            "sale_price": sale_price,
            'payment_method':payment_method
        }

        old_items.append(single_item)
        iteration+=1

    id_quantity = {
        key:int(data['quantity']) 
        for item in old_items
        for key, data in item.items() 
        }
    possible = company.purchase_possible(id_quantity)
    return (old_items, possible)



def purchase_new_items(payment_method:str) -> list[NewItemsinfo]:
    new_items:list[NewItemsinfo] = []
    iteration = 0

    while True:
        if iteration>0:
            choice = input(
                "\nPress Enter if you don't want to purchase more"
                " or anyother key if you want so: ")

            if not choice:
                break

        
        product_name = get_string("Product name: ")
        category = get_string("Category name: ")
        quantity = get_positive_int("Quantity: ")
        purchase_price = get_positive_float("Cost per unit: ")
        sale_price = get_positive_float("Price per unit: ")
        max_capacity = get_positive_int("Maximum quantity level for inventory: ")
        reorder_level = get_positive_int("Reorder level for inventory: ")
        
        new_item:NewItemsinfo = {
            "product_name" : product_name,
            "category" : category, 
            "sale_price" : sale_price,
            "purchase_price":purchase_price,
            "quantity" : quantity,
            "max_capacity" : max_capacity,
            "reorder_level" : reorder_level,
            'payment_method': payment_method
                }

        new_items.append(new_item) 
        iteration+=1  

    return new_items




def make_sale(company: Company) -> None:
    print("\n--- Make Sale ---")

    customer_id = get_string("Customer ID: ")
    payment_method = get_string("Payment method: ")
    
    items: list[dict[str, int]] = [] # A list that will prevent 
                            # data overwiriting in case of product_ids repitetion
    final_items:dict[str, int] = {}  # Final dictionary that will be passed to the company for sale processing

    while True:
        product_id = input(
            "\nEnter product ID "
            "(press Enter when finished): "
        )
        item: dict[str, int] = {}
        if not product_id:
            break

        quantity = get_positive_int("Quantity: ")
        item[product_id] = quantity
        items.append(item)

    if not items:
        print("No products were entered.")
        return

    final_items = {
        key: quantity
        for item in items
        for key, quantity in item.items()
    }

    # Company should perform the final validation itself.
    possible = company.check_sale_possible(final_items)

    invalid_items = [
        product_id
        for product_id, status in possible.items()
        if status is not True
    ]

    if invalid_items:
        print("\nSale cannot be completed.")

        for product_id in invalid_items:
            status = possible[product_id]

            if status is None:
                print(f"{product_id}: Product does not exist.")
            else:
                print(f"{product_id}: Not enough stock.")

        return

    sale_id = company.make_sale(
        customer_id=customer_id,
        payment_method=payment_method,
        input_date_time=get_date_time(),
        items=final_items,
    )

    print(f"\nSale completed successfully. Sale ID: {sale_id}")


def main() -> None:
    company = Company()
    company.load_data()

    while True:
        show_menu()

        try:
            
            choice = get_choice("Select an option: ", choices=['1', '2', '3', '4', '5'])

            if choice == "1":
                add_customer(company)

            elif choice == "2":
                add_supplier(company)

            elif choice == "3":
                make_purchase(company)

            elif choice == "4":
                make_sale(company)

            elif choice == "5":
                print("Exiting program...")
                break

            elif choice is None:
                print("Press 5 if you want to exit.")

        except ApplicationError as e:
            print("A problem is detected: ", e)

    company.save_data()

if __name__ == "__main__":
    main()