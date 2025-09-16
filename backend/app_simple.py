from fastapi import FastAPI, UploadFile, File, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime, timedelta
import json
import uuid
import os
from pathlib import Path
from jose import JWTError, jwt
from passlib.context import CryptContext
import zipfile
import xml.etree.ElementTree as ET
from io import BytesIO
import pandas as pd
import numpy as np

app = FastAPI(title="Excel SaaS MVP", version="1.0.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security
SECRET_KEY = "your-secret-key-change-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

# Storage
STORAGE_PATH = Path("./storage")
STORAGE_PATH.mkdir(exist_ok=True)

# In-memory database (for demo)
users_db = {
    "admin@demo.com": {
        "id": str(uuid.uuid4()),
        "email": "admin@demo.com",
        "hashed_password": pwd_context.hash("admin123"),
        "full_name": "Admin User",
        "tenant_id": "demo-tenant",
        "is_active": True,
        "is_admin": True
    }
}

files_db = []

# Pydantic models
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: dict

class UserCreate(BaseModel):
    email: str
    password: str
    full_name: Optional[str] = None

class FileResponse(BaseModel):
    id: str
    filename: str
    original_name: str
    file_size: int
    status: str
    sheets_count: Optional[int] = None
    rows_count: Optional[int] = None
    created_at: datetime
    predictions: List[dict] = []

# Helper functions
def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

async def get_current_user(token: str = Depends(oauth2_scheme)):
    credentials_exception = HTTPException(
        status_code=401,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    user = users_db.get(email)
    if user is None:
        raise credentials_exception
    return user

# Excel processing functions (simplified version without pandas)
def determine_category_from_filename(filename):
    """Determine document category based on filename"""
    filename_lower = filename.lower()
    
    if any(keyword in filename_lower for keyword in ['invoice', 'bill', 'factura']):
        return 'invoice'
    elif any(keyword in filename_lower for keyword in ['financial', 'finance', 'revenue', 'profit']):
        return 'financial_report'
    elif any(keyword in filename_lower for keyword in ['inventory', 'stock', 'warehouse']):
        return 'inventory'
    elif any(keyword in filename_lower for keyword in ['sales', 'ventas', 'customer']):
        return 'sales_report'
    else:
        return 'general_data'

def analyze_excel_detailed(file_content, filename):
    """Detailed Excel analysis with pandas - Real column-by-column insights"""
    try:
        # Read Excel/CSV with pandas
        if filename.endswith('.csv'):
            df_dict = {'Sheet1': pd.read_csv(BytesIO(file_content))}
        else:
            df_dict = pd.read_excel(BytesIO(file_content), sheet_name=None)
        
        all_predictions = []
        total_rows = 0
        categories = []
        
        for sheet_name, df in df_dict.items():
            if df.empty:
                continue
            
            total_rows += len(df)
            
            # ANÁLISIS DETALLADO POR COLUMNA
            column_analysis = analyze_columns_detailed(df, sheet_name)
            all_predictions.extend(column_analysis)
            
            # ANÁLISIS DE ACTIVIDADES ESPECÍFICAS
            activity_analysis = analyze_activities_by_cost(df, sheet_name)
            all_predictions.extend(activity_analysis)
            
            # CATEGORIZACIÓN INTELIGENTE
            category = determine_category_smart(df)
            categories.append(category)
            
            # INSIGHTS DE NEGOCIO ESPECÍFICOS
            business_insights = generate_business_insights(df, category, sheet_name)
            all_predictions.extend(business_insights)
        
        return {
            'predictions': all_predictions,
            'sheets_count': len(df_dict),
            'rows_count': total_rows,
            'primary_category': max(set(categories), key=categories.count) if categories else 'general_data'
        }
        
    except Exception as e:
        print(f"Error analyzing Excel content: {e}")
        return {
            'predictions': [{
                "type": "error",
                "value": f"Error processing file: {str(e)}",
                "confidence": 1.0
            }],
            'sheets_count': 1,
            'rows_count': 0,
            'primary_category': 'general_data'
        }

def analyze_columns_detailed(df, sheet_name):
    """Análisis detallado columna por columna"""
    predictions = []
    
    for col in df.columns:
        col_lower = col.lower()
        col_data = df[col]
        
        # Análisis por tipo de columna
        if pd.api.types.is_numeric_dtype(col_data):
            # COLUMNAS NUMÉRICAS - Análisis de costos/valores
            total_value = col_data.sum()
            avg_value = col_data.mean()
            max_value = col_data.max()
            
            predictions.append({
                "type": "column_analysis",
                "value": f"Columna '{col}': Total ${total_value:,.2f}, Promedio ${avg_value:,.2f}, Máximo ${max_value:,.2f}",
                "confidence": 0.95,
                "sheet": sheet_name,
                "column": col
            })
            
            # Detectar actividades costosas
            if any(keyword in col_lower for keyword in ['cost', 'price', 'amount', 'total', 'value']):
                predictions.append({
                    "type": "high_cost_activity",
                    "value": f"Actividad de alto costo en '{col}': ${total_value:,.2f} total",
                    "confidence": 0.88,
                    "sheet": sheet_name,
                    "column": col
                })
        
        elif pd.api.types.is_datetime64_any_dtype(col_data) or 'date' in col_lower or 'fecha' in col_lower:
            # COLUMNAS DE FECHA
            date_range = f"{col_data.min()} a {col_data.max()}"
            predictions.append({
                "type": "date_analysis",
                "value": f"Periodo en '{col}': {date_range}",
                "confidence": 0.92,
                "sheet": sheet_name,
                "column": col
            })
        
        else:
            # COLUMNAS DE TEXTO
            unique_values = col_data.nunique()
            most_common = col_data.mode().iloc[0] if not col_data.mode().empty else "N/A"
            
            predictions.append({
                "type": "text_analysis",
                "value": f"Columna '{col}': {unique_values} valores únicos, más común: '{most_common}'",
                "confidence": 0.90,
                "sheet": sheet_name,
                "column": col
            })
    
    return predictions

def analyze_activities_by_cost(df, sheet_name):
    """Analiza qué actividades específicas cuestan más"""
    predictions = []
    
    # Buscar columnas de costo/precio
    cost_columns = []
    for col in df.columns:
        col_lower = col.lower()
        if any(keyword in col_lower for keyword in ['cost', 'price', 'amount', 'total', 'value', 'precio', 'costo']):
            if pd.api.types.is_numeric_dtype(df[col]):
                cost_columns.append(col)
    
    if cost_columns:
        # Analizar por actividad/categoría si existe
        activity_columns = []
        for col in df.columns:
            col_lower = col.lower()
            if any(keyword in col_lower for keyword in ['category', 'type', 'activity', 'product', 'service', 'categoria', 'tipo']):
                activity_columns.append(col)
        
        if activity_columns and cost_columns:
            for activity_col in activity_columns:
                for cost_col in cost_columns:
                    # Agrupar por actividad y sumar costos
                    activity_costs = df.groupby(activity_col)[cost_col].sum().sort_values(ascending=False)
                    
                    if len(activity_costs) > 0:
                        top_activity = activity_costs.index[0]
                        top_cost = activity_costs.iloc[0]
                        
                        predictions.append({
                            "type": "top_cost_activity",
                            "value": f"Actividad más costosa: '{top_activity}' = ${top_cost:,.2f}",
                            "confidence": 0.93,
                            "sheet": sheet_name,
                            "activity": top_activity,
                            "cost": top_cost
                        })
                        
                        # Top 3 actividades más costosas
                        if len(activity_costs) >= 3:
                            top_3 = activity_costs.head(3)
                            breakdown = ", ".join([f"{act}: ${cost:,.0f}" for act, cost in top_3.items()])
                            predictions.append({
                                "type": "cost_breakdown",
                                "value": f"Top 3 actividades por costo: {breakdown}",
                                "confidence": 0.90,
                                "sheet": sheet_name
                            })
    
    return predictions

def determine_category_smart(df):
    """Categorización inteligente basada en contenido real"""
    columns_lower = [col.lower() for col in df.columns]
    columns_text = ' '.join(columns_lower)
    
    # Análisis más sofisticado
    invoice_score = sum([1 for kw in ['invoice', 'bill', 'amount', 'total', 'price', 'factura'] if kw in columns_text])
    financial_score = sum([1 for kw in ['revenue', 'profit', 'loss', 'expense', 'asset', 'liability'] if kw in columns_text])
    inventory_score = sum([1 for kw in ['inventory', 'stock', 'quantity', 'product', 'sku'] if kw in columns_text])
    sales_score = sum([1 for kw in ['sales', 'customer', 'order', 'transaction', 'ventas'] if kw in columns_text])
    
    scores = {
        'invoice': invoice_score,
        'financial_report': financial_score,
        'inventory': inventory_score,
        'sales_report': sales_score
    }
    
    max_category = max(scores, key=scores.get)
    return max_category if scores[max_category] > 0 else 'general_data'

def generate_business_insights(df, category, sheet_name):
    """Genera insights de negocio específicos y detallados"""
    predictions = []
    
    # Insight de completitud de datos por columna
    for col in df.columns:
        completeness = (df[col].notna().sum() / len(df)) * 100
        if completeness < 80:
            predictions.append({
                "type": "data_quality_warning",
                "value": f"Columna '{col}' solo {completeness:.1f}% completa - requiere limpieza",
                "confidence": 0.95,
                "sheet": sheet_name,
                "column": col
            })
    
    # Insights específicos por categoría
    if category == 'invoice':
        # Buscar patrones en facturas
        amount_cols = [col for col in df.columns if any(kw in col.lower() for kw in ['amount', 'total', 'price'])]
        if amount_cols:
            total_invoiced = df[amount_cols[0]].sum()
            avg_invoice = df[amount_cols[0]].mean()
            predictions.append({
                "type": "invoice_summary",
                "value": f"Total facturado: ${total_invoiced:,.2f}, Promedio por factura: ${avg_invoice:,.2f}",
                "confidence": 0.92,
                "sheet": sheet_name
            })
    
    elif category == 'sales_report':
        # Análisis de ventas
        date_cols = [col for col in df.columns if 'date' in col.lower() or 'fecha' in col.lower()]
        if date_cols:
            predictions.append({
                "type": "sales_period",
                "value": f"Periodo de ventas: {df[date_cols[0]].min()} a {df[date_cols[0]].max()}",
                "confidence": 0.90,
                "sheet": sheet_name
            })
    
    return predictions

# Routes
@app.get("/")
async def root():
    return {"message": "Excel SaaS MVP API", "version": "1.0.0", "docs": "/docs"}

@app.post("/api/auth/register", response_model=Token)
async def register(user_data: UserCreate):
    if user_data.email in users_db:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    user = {
        "id": str(uuid.uuid4()),
        "email": user_data.email,
        "hashed_password": get_password_hash(user_data.password),
        "full_name": user_data.full_name or user_data.email.split('@')[0],
        "tenant_id": str(uuid.uuid4()),
        "is_active": True,
        "is_admin": False
    }
    users_db[user_data.email] = user
    
    access_token = create_access_token(data={"sub": user["email"]})
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {k: v for k, v in user.items() if k != "hashed_password"}
    }

@app.post("/api/auth/login", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = users_db.get(form_data.username)
    if not user or not verify_password(form_data.password, user["hashed_password"]):
        raise HTTPException(
            status_code=401,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token = create_access_token(data={"sub": user["email"]})
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {k: v for k, v in user.items() if k != "hashed_password"}
    }

@app.get("/api/auth/me")
async def get_me(current_user: dict = Depends(get_current_user)):
    return {k: v for k, v in current_user.items() if k != "hashed_password"}

@app.post("/api/files/upload")
async def upload_excel(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user)
):
    if not file.filename.endswith(('.xlsx', '.xls', '.csv')):
        raise HTTPException(status_code=400, detail="Only Excel/CSV files allowed")
    
    # Save file
    file_content = await file.read()
    file_id = str(uuid.uuid4())
    tenant_path = STORAGE_PATH / current_user["tenant_id"]
    tenant_path.mkdir(exist_ok=True)
    file_path = tenant_path / f"{file_id}_{file.filename}"
    
    with open(file_path, 'wb') as f:
        f.write(file_content)
    
    # Analyze Excel content for real predictions
    analysis_result = analyze_excel_detailed(file_content, file.filename)
    
    # Create file record with real analysis
    file_record = {
        "id": file_id,
        "tenant_id": current_user["tenant_id"],
        "user_id": current_user["id"],
        "filename": file.filename,
        "original_name": file.filename,
        "file_size": len(file_content),
        "storage_path": str(file_path),
        "status": "completed",
        "sheets_count": analysis_result['sheets_count'],
        "rows_count": analysis_result['rows_count'],
        "created_at": datetime.now(),
        "predictions": analysis_result['predictions'],
        "primary_category": analysis_result['primary_category']
    }
    
    files_db.append(file_record)
    return file_record

@app.get("/api/files/", response_model=List[FileResponse])
async def list_files(current_user: dict = Depends(get_current_user)):
    user_files = [f for f in files_db if f["tenant_id"] == current_user["tenant_id"]]
    return sorted(user_files, key=lambda x: x["created_at"], reverse=True)

@app.get("/api/files/{file_id}")
async def get_file(file_id: str, current_user: dict = Depends(get_current_user)):
    file = next((f for f in files_db if f["id"] == file_id and f["tenant_id"] == current_user["tenant_id"]), None)
    if not file:
        raise HTTPException(status_code=404, detail="File not found")
    return file

@app.delete("/api/files/{file_id}")
async def delete_file(file_id: str, current_user: dict = Depends(get_current_user)):
    global files_db
    file = next((f for f in files_db if f["id"] == file_id and f["tenant_id"] == current_user["tenant_id"]), None)
    if not file:
        raise HTTPException(status_code=404, detail="File not found")
    
    # Delete physical file
    if os.path.exists(file["storage_path"]):
        os.remove(file["storage_path"])
    
    # Remove from database
    files_db = [f for f in files_db if f["id"] != file_id]
    return {"message": "File deleted successfully"}

@app.delete("/api/files/")
async def delete_all_files(current_user: dict = Depends(get_current_user)):
    global files_db
    user_files = [f for f in files_db if f["tenant_id"] == current_user["tenant_id"]]
    
    if not user_files:
        return {"message": "No files to delete", "deleted_count": 0}
    
    deleted_count = 0
    # Delete physical files
    for file in user_files:
        if os.path.exists(file["storage_path"]):
            try:
                os.remove(file["storage_path"])
                deleted_count += 1
            except OSError:
                pass  # Continue even if file deletion fails
    
    # Remove from database
    files_db = [f for f in files_db if f["tenant_id"] != current_user["tenant_id"]]
    
    return {"message": f"All files deleted successfully", "deleted_count": deleted_count}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
