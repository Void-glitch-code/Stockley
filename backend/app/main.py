from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes import stocks, predict, auth, market, forecast, performance, watchlist

app = FastAPI(
    title="Stockley API",
    description="Stock price prediction platform - backend API",
    version="0.1.0",
)

# Allow the frontend (running on a different port) to call this API.
# Tighten allow_origins to your actual frontend URL before deploying.
app.add_middleware(
    CORSMiddleware,
     allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
 

app.include_router(stocks.router)
app.include_router(predict.router)
app.include_router(auth.router)
app.include_router(market.router)
app.include_router(forecast.router)
app.include_router(performance.router)
app.include_router(watchlist.router)


@app.get("/")
def root():
    return {"message": "Stockley API is running. Visit /docs for Swagger UI."}


@app.get("/health")
def health_check():
    return {"status": "ok"}