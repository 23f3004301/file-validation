from fastapi import FastAPI, File, UploadFile, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import csv
from io import StringIO

app = FastAPI()

# Enable CORS with explicit headers
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
)

VALID_TOKEN = "thprwpbo5jdu65r4"
MAX_FILE_SIZE = 56 * 1024  # 56KB in bytes
ALLOWED_EXTENSIONS = [".csv", ".json", ".txt"]

@app.options("/upload")
async def upload_options():
    return JSONResponse(
        content={"message": "OK"},
        headers={
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "POST, OPTIONS",
            "Access-Control-Allow-Headers": "*",
        }
    )

@app.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    x_upload_token_2241: str = Header(None)
):
    # 1. Authentication check
    if x_upload_token_2241 != VALID_TOKEN:
        raise HTTPException(status_code=401, detail="Unauthorized")
    
    # 2. File extension check
    filename_lower = file.filename.lower()
    file_ext = None
    for ext in ALLOWED_EXTENSIONS:
        if filename_lower.endswith(ext):
            file_ext = ext
            break
    
    if not file_ext:
        raise HTTPException(status_code=400, detail="Bad Request - Invalid file type")
    
    # 3. Read file and check size
    contents = await file.read()
    file_size = len(contents)
    
    if file_size > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="Payload Too Large")
    
    # 4. Process CSV file
    if file_ext == ".csv":
        try:
            csv_content = contents.decode('utf-8')
            csv_reader = csv.DictReader(StringIO(csv_content))
            
            rows = list(csv_reader)
            row_count = len(rows)
            columns = list(rows[0].keys()) if rows else []
            
            # Calculate totalValue (sum of "value" column)
            total_value = sum(float(row.get("value", 0)) for row in rows)
            
            # Calculate categoryCounts
            category_counts = {}
            for row in rows:
                category = row.get("category", "")
                if category:
                    category_counts[category] = category_counts.get(category, 0) + 1
            
            response_data = {
                "email": "23f3004301@ds.study.iitm.ac.in",
                "filename": file.filename,
                "rows": row_count,
                "columns": columns,
                "totalValue": round(total_value, 2),
                "categoryCounts": category_counts
            }
            
            return JSONResponse(
                content=response_data,
                headers={
                    "Access-Control-Allow-Origin": "*",
                    "Access-Control-Allow-Methods": "POST, OPTIONS",
                    "Access-Control-Allow-Headers": "*",
                }
            )
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Error processing CSV: {str(e)}")
    
    # For .json and .txt files, return basic info
    return {
        "email": "23f3004301@ds.study.iitm.ac.in",
        "filename": file.filename,
        "size": file_size,
        "type": file_ext
    }

@app.get("/")
async def root():
    return {"message": "File Validation Service", "email": "23f3004301@ds.study.iitm.ac.in"}