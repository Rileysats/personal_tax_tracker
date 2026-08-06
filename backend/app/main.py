from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app.routers import assets, imports, income, reports, transactions

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Personal Tax Tracker")

# Local-only app: frontend is static files opened via a separate dev server / file://,
# so allow localhost origins rather than exposing this to the internet.
app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"http://(localhost|127\.0\.0\.1)(:\d+)?",
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(assets.router)
app.include_router(transactions.router)
app.include_router(income.router)
app.include_router(imports.router)
app.include_router(reports.router)


@app.get("/health")
def health():
    return {"status": "ok"}
