from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import os
from contextlib import asynccontextmanager # --- ADDED ---

from routes import analyze_router
from service import load_retriever # --- ADDED ---

load_dotenv()

# --- ADDED LIFESPAN FUNCTION ---
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Code to run on startup
    print("Application startup...")
    load_retriever() # Load the RAG retriever into memory
    yield
    # Code to run on shutdown (if any)
    print("Application shutdown...")


app = FastAPI(
    title="SocraCode API", 
    version="1.0.0",
    lifespan=lifespan # --- ADDED ---
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(analyze_router)

@app.get("/")
async def root():
    return {"message": "SocraCode API is running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)