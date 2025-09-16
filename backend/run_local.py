import uvicorn
from app.main_local import app

if __name__ == "__main__":
    uvicorn.run("app.main_local:app", host="0.0.0.0", port=8000, reload=True)
