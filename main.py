from fastapi import FastAPI
from app.routes.routes import api_router

app = FastAPI()

# Include all API routes
app.include_router(api_router)

@app.get("/")
async def root():
    return {"message": "Hello World"}
