from fastapi import APIRouter, HTTPException, status, Depends
from models.user import UserCreate, UserResponse, UserInDB
from database import get_database
from auth import get_password_hash, verify_password, create_access_token
from datetime import timedelta, datetime

router = APIRouter()

@router.post("/signup", response_model=UserResponse)
async def signup(user: UserCreate):
    db = await get_database()
    existing_user = await db.users.find_one({"email": user.email})
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    hashed_password = get_password_hash(user.password)
    user_dict = user.dict()
    user_dict.pop("password")
    user_dict["password_hash"] = hashed_password
    user_dict["created_at"] = datetime.utcnow()
    
    new_user = await db.users.insert_one(user_dict)
    created_user = await db.users.find_one({"_id": new_user.inserted_id})
    
    # Convert _id to str for response
    created_user["id"] = str(created_user["_id"])
    return created_user

@router.post("/login")
async def login(user_data: dict):
    # user_data expects email and password
    email = user_data.get("email")
    password = user_data.get("password")
    
    db = await get_database()
    user = await db.users.find_one({"email": email})
    if not user or not verify_password(password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    access_token = create_access_token(data={"sub": user["email"], "role": user["role"]})
    return {"access_token": access_token, "token_type": "bearer", "role": user["role"]}
