import os
import json
import time
import redis
import pandas as pd
from io import BytesIO
from minio import Minio
from sqlalchemy import create_engine, text
from datetime import datetime
import traceback

# Configuration
DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql://postgres:postgres123@localhost:5432/excel_saas')
REDIS_URL = os.getenv('REDIS_URL', 'redis://localhost:6379')
MINIO_ENDPOINT = os.getenv('MINIO_ENDPOINT', 'localhost:9000')
MINIO_ACCESS_KEY = os.getenv('MINIO_ACCESS_KEY', 'minioadmin')
MINIO_SECRET_KEY = os.getenv('MINIO_SECRET_KEY', 'minioadmin123')

# Initialize connections
redis_client = redis.from_url(REDIS_URL)
engine = create_engine(DATABASE_URL)
minio_client = Minio(
    MINIO_ENDPOINT,
    access_key=MINIO_ACCESS_KEY,
    secret_key=MINIO_SECRET_KEY,
    secure=False
)

def process_excel_file(job_data):
    """Process an Excel file: extract data, clean it, and store structured data"""
    file_id = job_data['file_id']
    storage_path = job_data['storage_path']
    tenant_id = job_data['tenant_id']
    
    print(f"Processing file {file_id}...")
    
    try:
        # Update status to processing
        with engine.connect() as conn:
            conn.execute(text("""
                UPDATE excel_files 
                SET status = 'processing', updated_at = CURRENT_TIMESTAMP 
                WHERE id = :file_id
            """), {"file_id": file_id})
            conn.commit()
        
        # Download file from MinIO
        response = minio_client.get_object('excel-files', storage_path)
        file_data = response.read()
        
        # Read Excel file with pandas
        if storage_path.endswith('.csv'):
            df_dict = {'Sheet1': pd.read_csv(BytesIO(file_data))}
        else:
            df_dict = pd.read_excel(BytesIO(file_data), sheet_name=None)
        
        total_rows = 0
        sheets_count = len(df_dict)
        
        # Process each sheet
        for sheet_name, df in df_dict.items():
            total_rows += len(df)
            
            # Store raw data
            for row_idx, row in df.iterrows():
                for col_name, value in row.items():
                    if pd.notna(value):
                        with engine.connect() as conn:
                            conn.execute(text("""
                                INSERT INTO excel_data 
                                (file_id, sheet_name, row_number, column_name, cell_value, data_type)
                                VALUES (:file_id, :sheet_name, :row_number, :column_name, :cell_value, :data_type)
                            """), {
                                "file_id": file_id,
                                "sheet_name": sheet_name,
                                "row_number": row_idx,
                                "column_name": str(col_name),
                                "cell_value": str(value),
                                "data_type": str(type(value).__name__)
                            })
                            conn.commit()
            
            # Extract structured data
            structured_data = extract_structured_data(df, sheet_name)
            
            # Store structured data
            with engine.connect() as conn:
                conn.execute(text("""
                    INSERT INTO structured_data 
                    (file_id, tenant_id, data_category, extracted_data, metadata)
                    VALUES (:file_id, :tenant_id, :data_category, :extracted_data, :metadata)
                """), {
                    "file_id": file_id,
                    "tenant_id": tenant_id,
                    "data_category": structured_data['category'],
                    "extracted_data": json.dumps(structured_data['data']),
                    "metadata": json.dumps(structured_data['metadata'])
                })
                conn.commit()
        
        # Update file status
        with engine.connect() as conn:
            conn.execute(text("""
                UPDATE excel_files 
                SET status = 'completed', 
                    sheets_count = :sheets_count,
                    rows_count = :rows_count,
                    updated_at = CURRENT_TIMESTAMP 
                WHERE id = :file_id
            """), {
                "file_id": file_id,
                "sheets_count": sheets_count,
                "rows_count": total_rows
            })
            conn.commit()
        
        # Enqueue ML prediction job
        redis_client.lpush('ml_prediction_queue', json.dumps({
            'file_id': file_id,
            'tenant_id': tenant_id
        }))
        
        print(f"Successfully processed file {file_id}")
        
    except Exception as e:
        error_msg = f"Error processing file: {str(e)}\n{traceback.format_exc()}"
        print(error_msg)
        
        # Update file status with error
        with engine.connect() as conn:
            conn.execute(text("""
                UPDATE excel_files 
                SET status = 'error', 
                    error_message = :error_message,
                    updated_at = CURRENT_TIMESTAMP 
                WHERE id = :file_id
            """), {
                "file_id": file_id,
                "error_message": error_msg[:500]
            })
            conn.commit()

def extract_structured_data(df, sheet_name):
    """Extract and structure data from DataFrame"""
    structured_data = {
        'category': determine_category(df),
        'data': {},
        'metadata': {}
    }
    
    # Basic statistics
    structured_data['metadata']['columns'] = df.columns.tolist()
    structured_data['metadata']['shape'] = list(df.shape)
    structured_data['metadata']['sheet_name'] = sheet_name
    
    # Numeric columns statistics
    numeric_cols = df.select_dtypes(include=['number']).columns
    if len(numeric_cols) > 0:
        stats = df[numeric_cols].describe().to_dict()
        structured_data['data']['statistics'] = stats
    
    # Date columns
    date_cols = df.select_dtypes(include=['datetime64']).columns
    if len(date_cols) > 0:
        date_ranges = {}
        for col in date_cols:
            date_ranges[col] = {
                'min': str(df[col].min()),
                'max': str(df[col].max())
            }
        structured_data['data']['date_ranges'] = date_ranges
    
    # Sample data (first 10 rows)
    structured_data['data']['sample'] = df.head(10).to_dict('records')
    
    # Column types
    structured_data['metadata']['column_types'] = {
        col: str(dtype) for col, dtype in df.dtypes.items()
    }
    
    return structured_data

def determine_category(df):
    """Determine the category of data based on column names and content"""
    columns_lower = [col.lower() for col in df.columns]
    
    # Invoice detection
    invoice_keywords = ['invoice', 'bill', 'amount', 'total', 'price', 'cost', 'payment']
    if any(keyword in ' '.join(columns_lower) for keyword in invoice_keywords):
        return 'invoice'
    
    # Financial report detection
    financial_keywords = ['revenue', 'profit', 'loss', 'expense', 'asset', 'liability']
    if any(keyword in ' '.join(columns_lower) for keyword in financial_keywords):
        return 'financial_report'
    
    # Inventory detection
    inventory_keywords = ['inventory', 'stock', 'quantity', 'product', 'sku', 'warehouse']
    if any(keyword in ' '.join(columns_lower) for keyword in inventory_keywords):
        return 'inventory'
    
    # Sales report detection
    sales_keywords = ['sales', 'customer', 'order', 'transaction', 'purchase']
    if any(keyword in ' '.join(columns_lower) for keyword in sales_keywords):
        return 'sales_report'
    
    # Default
    return 'general_data'

def main():
    """Main worker loop"""
    print("ETL Worker started. Waiting for jobs...")
    
    while True:
        try:
            # Get job from queue (blocking with timeout)
            result = redis_client.brpop('excel_processing_queue', timeout=5)
            
            if result:
                job_data = json.loads(result[1])
                
                if job_data['type'] == 'process_excel':
                    process_excel_file(job_data['data'])
                
        except Exception as e:
            print(f"Worker error: {e}")
            time.sleep(5)

if __name__ == "__main__":
    main()
