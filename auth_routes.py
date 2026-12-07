from fastapi import APIRouter, Depends, HTTPException
from models import User, db
from sqlalchemy.orm import sessionmaker
from dependencies import get_session
from main import CRYPT_CONTEXT, ALGORITHM, SECRET_KEY, ACCESS_TOKEN_EXPIRE_MINUTES
from schemas import UserSchema, loginSchema
import jose import jwt, JWTError
from datetime import datetime, timedelta, timezone

auth_router = APIRouter(prefix="/auth",tags=["auth"])

@auth_router.get("/") # http://127.0.0.1:8000/auth/
async def index():
    return { "message": "Auth router begins here"}

def create_token(user_id: int):
    expiration_date = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    dic_info = {"sub": user_id, "exp": expiration_date}
    encoded_jwt = jwt.encode(dic_info, SECRET_KEY, ALGORITHM)
    return encoded_jwt

def authenticate_user(email: str, password: str, session= Depends(get_session)):
    user = session.query(User).filter(User.email==email).first()
    if not user:
        return False
    elif not CRYPT_CONTEXT.verify(password, user.password):
        return False
    return True

@auth_router.post("/register")
async def register(u: UserSchema, session = Depends(get_session)):
    # Abrir uma sessão
    Session = sessionmaker(bind=db)
    session = Session()

    # Saber se já tenho na tabela de utilizadores um utilizador
    # com este email
    user = session.query(User).filter(User.email==u.email).first()

    if user: # Se já existe o utilizador
        raise HTTPException(status_code=400, detail="An user with this email address already exists")
    else:
        password_crypted = CRYPT_CONTEXT.hash(u.password)
        new_user  = User(u.name, u.email, password_crypted, u.active if u.admin is not None else False)
        session.add(new_user)
        session.commit()
        return { "message": "User registered with success" }

@auth_router.post("/login")
async def login(data_login: loginSchema, session = Depends(get_session)):
    user = authenticate_user(data_login.email, data_login.password, session)
    if not user:
        raise HTTPException(status_code=400, detail="User not found")
    else:
        acess_token = create_token(user.id)
        return { "access_token": acess_token, "token_type": "bearer" }, 200

