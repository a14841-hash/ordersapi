from fastapi import FastAPI
from passlib.context import CryptContext
from dotenv import load_dotenv
import os

load_dotenv()
SECRET_KEY = os.getenv("SECRET_KEY")
CRYPT_CONTEXT = CryptContext(schemes=["bcrypt"], deprecated="auto")
app = FastAPI()

from auth_routes import auth_router
from order_routes import orders_router


app.include_router(auth_router)
app.include_router(orders_router)





