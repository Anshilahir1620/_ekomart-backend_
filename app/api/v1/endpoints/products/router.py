from app.db.connections import get_db
from fastapi import APIRouter,HTTPException,Depends
from app.schemas.products.schemas import ProductCreate,ProductUpdate,ProductOut
from app.repositories.products.product import get_all_products,Insert_product,get_product_by_id,update_product,delete_product

from sqlalchemy.orm import Session

router = APIRouter(prefix="/product", tags=["Product"])


@router.get("/",response_model=list[ProductOut])
def get_products(db:Session=Depends(get_db)):
    products = get_all_products(db)
    return products
    

@router.get("/{product_id}", response_model=ProductOut)
def get_by_Id_product(product_id: int, db: Session = Depends(get_db)):
    product = get_product_by_id(db, product_id)

    if not product:
        raise HTTPException(404, "Product not found")

    return product


@router.post("/add", response_model=ProductOut)
def add_product(product: ProductCreate, db: Session = Depends(get_db)):
    created = Insert_product(db, product)
    return created 


@router.put("/update/{product_id}", response_model=ProductOut)
def update_product_api(product_id: int,product: ProductUpdate,db: Session = Depends(get_db)):
    updated = update_product(db, product_id, product)

    if not updated:
        raise HTTPException(404, "Product not found")

    return updated


@router.delete("/{product_id}")
def remove_product(product_id: int, db: Session = Depends(get_db)):
    product = get_product_by_id(db, product_id)

    if not product:
        raise HTTPException(404, "Product not found")

    delete_product(db, product)

    return {"message": "Product deleted successfully"}