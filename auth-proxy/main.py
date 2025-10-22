from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import uvicorn

from routers import oauth, token, accounts, bot
from config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print(f"Starting Auth Proxy on {settings.HOST}:{settings.PORT}")
    yield
    # Shutdown
    print("Shutting down Auth Proxy")


app = FastAPI(
    title="eBay Auth Proxy",
    description="OAuth and token management service for eBay Listing Manager",
    version="1.0.0",
    lifespan=lifespan
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(oauth.router, prefix="/oauth", tags=["OAuth"])
app.include_router(token.router, prefix="/token", tags=["Token"])
app.include_router(accounts.router, prefix="/accounts", tags=["Accounts"])
app.include_router(bot.router, prefix="/bot", tags=["Bot"])


@app.get("/")
async def root():
    return {"message": "eBay Auth Proxy API", "version": "1.0.0"}


@app.get("/health")
async def health():
    return {"status": "healthy"}


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=True
    )
