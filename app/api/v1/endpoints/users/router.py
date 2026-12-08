from fastapi import APIRouter, Depends, HTTPException , UploadFile, File
from sqlalchemy.orm import Session
from app.dependencies.auth.auth import get_current_user
from app.models.user.model import User  
import shutil, os, uuid
from app.schemas.user.schema import (UserCreate,UserLogin,UserUpdate,UserOut,)
from app.repositories.user.user import (create_user,authenticate_user,get_user_by_id,update_user,get_all_users,delete_user)
from app.db.connections import get_db
from app.core.utils import sanitize_filename

router = APIRouter(prefix="/users", tags=["Users"])

UPLOAD_DIR = "app/public/profile"

@router.post("/upload-profile/{user_id}")
def upload_profile_photo(
    user_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.id != user_id and getattr(current_user, "role", None) != "admin":
        raise HTTPException(403, "Not allowed")

    if not file.content_type.startswith("image/"):
        raise HTTPException(400, "Only image allowed")

    file.file.seek(0, 2)
    size = file.file.tell()
    file.file.seek(0)

    if size > 2 * 1024 * 1024:
        raise HTTPException(400, "File too large (max 2MB)")

    os.makedirs(UPLOAD_DIR, exist_ok=True)

    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in [".jpg", ".jpeg", ".png", ".webp"]:
        raise HTTPException(400, "Invalid image format")

    filename = sanitize_filename(file.filename)
    file_path = os.path.join(UPLOAD_DIR, filename)

    
    user = get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(404, "User not found")

    
    if user.profile_photo:
        old_path = os.path.join(UPLOAD_DIR, user.profile_photo)
        if os.path.exists(old_path):
            os.remove(old_path)


    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    
    user.profile_photo = filename
    db.commit()
    db.refresh(user)

    return {
        "message": "Uploaded",
        "image_url": f"/public/profile/{filename}"
    }

@router.get("/", response_model=list[UserOut])
def get_users(db: Session = Depends(get_db)):
    return get_all_users(db)


@router.post("/register", response_model=UserOut)
def register_user(user: UserCreate, db: Session = Depends(get_db)):
    return create_user(db, user)


# @router.post("/login")
# def login_user(user: UserLogin, db: Session = Depends(get_db)):
#     db_user = authenticate_user(db, user.email, user.password)
#     if not db_user:
#         raise HTTPException(status_code=401, detail="Invalid credentials")

#     return {
#         "message": "Login successful",
#         "user_id": db_user.id,
#     }


@router.get("/{user_id}", response_model=UserOut)
def get_user_by_id_api(user_id: int, db: Session = Depends(get_db)):
    user = get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.patch("/update/{user_id}", response_model=UserOut)
def update_user_api(
    user_id: int,
    user: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.id != user_id and getattr(current_user, "role", None) != "admin":
        raise HTTPException(status_code=403, detail="Not allowed")

    updated_user = update_user(db, user_id, user)

    if not updated_user:
        raise HTTPException(status_code=404, detail="User not found")

    return updated_user


@router.delete("/{user_id}")
def remove_user(user_id: int, db: Session = Depends(get_db)):
    user = get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    delete_user(db, user)
    return {"message": "User deleted successfully"}