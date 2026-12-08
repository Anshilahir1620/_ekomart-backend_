
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException , UploadFile, File

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from fastapi.middleware.cors import CORSMiddleware

from app.db.connections import engine, Base,get_db
from app.models.user.model import User
from app.schemas.user.schema import UserOut,UserCreate
from app.repositories.user.user import get_all_users

from app.api.v1.endpoints.products.router import router as product_router
from app.api.v1.endpoints.users.router import router as user_router
from app.api.v1.endpoints.cart.router import router as cart_router
from app.api.v1.endpoints.banner.router import router as banner_router
from app.api.v1.endpoints.categores.router import router as categores_router
from app.api.v1.endpoints.orders.router import router as order_router
from app.api.v1.endpoints.payment.router import router as payment_router
from app.api.v1.endpoints.role.router import router as role_router








Base.metadata.create_all(bind=engine)


app = FastAPI(title="Ekomart Backend API")

@app.get("/")
def root():
    return {"message": "Ekomart API Running"}


BASE_DIR = Path(__file__).resolve().parent
PUBLIC_DIR = BASE_DIR / "public"

PUBLIC_DIR.mkdir(parents=True, exist_ok=True)

app.mount(
    "/public",
    StaticFiles(directory=PUBLIC_DIR),
    name="public"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(product_router)
app.include_router(user_router)
app.include_router(cart_router)
app.include_router(banner_router)
app.include_router(categores_router)
app.include_router(order_router)
app.include_router(payment_router)
app.include_router(role_router)




@app.get("/getuser", response_model=list[UserOut])
def get_users(db: Session = Depends(get_db)):
    return get_all_users(db)
