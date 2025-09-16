import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
import os
from faker import Faker
import uuid

fake = Faker()

# Create output directory
OUTPUT_DIR = "generated_excel_files"
os.makedirs(OUTPUT_DIR, exist_ok=True)

def generate_invoice_data(num_rows=50):
    """Generate invoice/billing data"""
    data = []
    for i in range(num_rows):
        invoice_date = fake.date_between(start_date='-2y', end_date='today')
        due_date = invoice_date + timedelta(days=random.randint(15, 60))
        
        unit_price = round(random.uniform(10, 1000), 2)
        quantity = random.randint(1, 20)
        subtotal = unit_price * quantity
        tax_rate = random.choice([0.08, 0.10, 0.12, 0.15])
        tax_amount = round(subtotal * tax_rate, 2)
        total_amount = subtotal + tax_amount
        
        data.append({
            'Invoice_ID': f"INV-{random.randint(10000, 99999)}",
            'Customer_Name': fake.company(),
            'Invoice_Date': invoice_date,
            'Due_Date': due_date,
            'Product_Description': fake.catch_phrase(),
            'Unit_Price': unit_price,
            'Quantity': quantity,
            'Subtotal': subtotal,
            'Tax_Rate': tax_rate,
            'Tax_Amount': tax_amount,
            'Total_Amount': total_amount,
            'Payment_Status': random.choice(['Paid', 'Pending', 'Overdue']),
            'Payment_Method': random.choice(['Credit Card', 'Bank Transfer', 'Check', 'Cash'])
        })
    return pd.DataFrame(data)

def generate_financial_report_data(num_rows=30):
    """Generate financial report data"""
    data = []
    for i in range(num_rows):
        month = fake.date_between(start_date='-2y', end_date='today').replace(day=1)
        
        revenue = round(random.uniform(50000, 500000), 2)
        cogs = round(revenue * random.uniform(0.3, 0.6), 2)
        gross_profit = revenue - cogs
        
        operating_expenses = round(revenue * random.uniform(0.15, 0.35), 2)
        ebitda = gross_profit - operating_expenses
        
        depreciation = round(revenue * random.uniform(0.02, 0.08), 2)
        interest_expense = round(revenue * random.uniform(0.01, 0.05), 2)
        
        net_income = ebitda - depreciation - interest_expense
        
        data.append({
            'Period': month,
            'Revenue': revenue,
            'Cost_of_Goods_Sold': cogs,
            'Gross_Profit': gross_profit,
            'Operating_Expenses': operating_expenses,
            'EBITDA': ebitda,
            'Depreciation': depreciation,
            'Interest_Expense': interest_expense,
            'Net_Income': net_income,
            'Assets': round(revenue * random.uniform(1.5, 3.0), 2),
            'Liabilities': round(revenue * random.uniform(0.8, 1.8), 2),
            'Equity': round(revenue * random.uniform(0.7, 1.2), 2),
            'Cash_Flow': round(net_income * random.uniform(0.8, 1.3), 2)
        })
    return pd.DataFrame(data)

def generate_inventory_data(num_rows=100):
    """Generate inventory/stock data"""
    data = []
    categories = ['Electronics', 'Clothing', 'Home & Garden', 'Sports', 'Books', 'Automotive']
    
    for i in range(num_rows):
        unit_cost = round(random.uniform(5, 200), 2)
        quantity_in_stock = random.randint(0, 500)
        reorder_level = random.randint(10, 50)
        
        data.append({
            'SKU': f"SKU-{random.randint(100000, 999999)}",
            'Product_Name': fake.catch_phrase(),
            'Category': random.choice(categories),
            'Supplier': fake.company(),
            'Unit_Cost': unit_cost,
            'Selling_Price': round(unit_cost * random.uniform(1.2, 2.5), 2),
            'Quantity_in_Stock': quantity_in_stock,
            'Reorder_Level': reorder_level,
            'Warehouse_Location': f"WH-{random.choice(['A', 'B', 'C'])}-{random.randint(1, 50)}",
            'Last_Restocked': fake.date_between(start_date='-6m', end_date='today'),
            'Expiry_Date': fake.date_between(start_date='today', end_date='+2y') if random.random() > 0.7 else None,
            'Status': 'Low Stock' if quantity_in_stock < reorder_level else 'In Stock'
        })
    return pd.DataFrame(data)

def generate_sales_report_data(num_rows=80):
    """Generate sales report data"""
    data = []
    for i in range(num_rows):
        sale_date = fake.date_between(start_date='-1y', end_date='today')
        unit_price = round(random.uniform(20, 800), 2)
        quantity = random.randint(1, 10)
        total_sale = unit_price * quantity
        commission_rate = random.uniform(0.05, 0.15)
        commission = round(total_sale * commission_rate, 2)
        
        data.append({
            'Transaction_ID': f"TXN-{random.randint(100000, 999999)}",
            'Sale_Date': sale_date,
            'Customer_ID': f"CUST-{random.randint(1000, 9999)}",
            'Customer_Name': fake.name(),
            'Product_Name': fake.catch_phrase(),
            'Salesperson': fake.name(),
            'Unit_Price': unit_price,
            'Quantity_Sold': quantity,
            'Total_Sale_Amount': total_sale,
            'Discount_Applied': round(total_sale * random.uniform(0, 0.2), 2),
            'Commission_Rate': round(commission_rate, 3),
            'Commission_Amount': commission,
            'Payment_Method': random.choice(['Credit Card', 'Debit Card', 'Cash', 'Bank Transfer']),
            'Region': random.choice(['North', 'South', 'East', 'West', 'Central'])
        })
    return pd.DataFrame(data)

def generate_general_data(num_rows=60):
    """Generate general business data"""
    data = []
    for i in range(num_rows):
        data.append({
            'ID': i + 1,
            'Name': fake.name(),
            'Email': fake.email(),
            'Phone': fake.phone_number(),
            'Address': fake.address().replace('\n', ', '),
            'City': fake.city(),
            'State': fake.state(),
            'Zip_Code': fake.zipcode(),
            'Registration_Date': fake.date_between(start_date='-3y', end_date='today'),
            'Status': random.choice(['Active', 'Inactive', 'Pending']),
            'Score': round(random.uniform(0, 100), 1),
            'Notes': fake.text(max_nb_chars=100)
        })
    return pd.DataFrame(data)

def generate_excel_files(num_files=1000):
    """Generate specified number of Excel files with different data types"""
    
    # Distribution of file types
    file_types = [
        ('invoice', 250),
        ('financial_report', 200), 
        ('inventory', 250),
        ('sales_report', 200),
        ('general_data', 100)
    ]
    
    file_count = 0
    
    for file_type, count in file_types:
        print(f"Generating {count} {file_type} files...")
        
        for i in range(count):
            # Generate data based on type
            if file_type == 'invoice':
                df = generate_invoice_data(random.randint(20, 100))
                filename = f"invoice_{i+1:04d}_{fake.company().replace(' ', '_').replace(',', '')}.xlsx"
                
            elif file_type == 'financial_report':
                df = generate_financial_report_data(random.randint(12, 36))
                filename = f"financial_report_{i+1:04d}_{fake.company().replace(' ', '_').replace(',', '')}.xlsx"
                
            elif file_type == 'inventory':
                df = generate_inventory_data(random.randint(50, 200))
                filename = f"inventory_{i+1:04d}_{fake.company().replace(' ', '_').replace(',', '')}.xlsx"
                
            elif file_type == 'sales_report':
                df = generate_sales_report_data(random.randint(30, 150))
                filename = f"sales_report_{i+1:04d}_{fake.company().replace(' ', '_').replace(',', '')}.xlsx"
                
            else:  # general_data
                df = generate_general_data(random.randint(25, 100))
                filename = f"general_data_{i+1:04d}_{fake.company().replace(' ', '_').replace(',', '')}.xlsx"
            
            # Save to Excel
            filepath = os.path.join(OUTPUT_DIR, filename)
            
            # Randomly decide if multi-sheet (30% chance)
            if random.random() < 0.3:
                with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
                    df.to_excel(writer, sheet_name='Main_Data', index=False)
                    
                    # Add a summary sheet for some file types
                    if file_type in ['financial_report', 'sales_report']:
                        summary_df = df.describe()
                        summary_df.to_excel(writer, sheet_name='Summary')
            else:
                df.to_excel(filepath, index=False)
            
            file_count += 1
            
            if file_count % 50 == 0:
                print(f"Generated {file_count} files...")
    
    print(f"\n✅ Successfully generated {file_count} Excel files in '{OUTPUT_DIR}' directory!")
    print(f"📊 File distribution:")
    for file_type, count in file_types:
        print(f"  - {file_type}: {count} files")

if __name__ == "__main__":
    print("🚀 Starting Excel file generation...")
    print("📁 Installing required packages...")
    
    # Check if faker is installed
    try:
        import faker
    except ImportError:
        print("Installing faker package...")
        os.system("pip install faker")
        from faker import Faker
        fake = Faker()
    
    generate_excel_files(1000)
    
    print("\n🎉 Generation complete!")
    print(f"📂 Files saved in: {os.path.abspath(OUTPUT_DIR)}")
