from fastapi import APIRouter, HTTPException, status
from passlib.context import CryptContext
from pymongo.errors import DuplicateKeyError

from models.auth_schema import SignupRequest, LoginRequest
from models.user_model import get_user_by_email, create_user
from utils.jwt import create_access_token

# Create router with prefix
router = APIRouter(prefix="/auth", tags=["Authentication"])

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str) -> str:
    """Hash password using bcrypt"""
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify password against hash"""
    return pwd_context.verify(plain_password, hashed_password)

@router.post("/signup", status_code=status.HTTP_201_CREATED)
async def signup(data: SignupRequest):
    """
    Register a new user
    
    Args:
        data: SignupRequest with name, email, password
    
    Returns:
        Success message with JWT token
    """
    # Check if user already exists
    if get_user_by_email(data.email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    try:
        # Hash password and create user
        hashed = hash_password(data.password)
        create_user(data.name, data.email, hashed)
        
        # Generate JWT token
        token = create_access_token({"email": data.email})
        
        return {
            "success": True,
            "message": "Signup successful",
            "token": token,
            "user": {
                "name": data.name,
                "email": data.email
            }
        }
        
    except DuplicateKeyError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Signup failed: {str(e)}"
        )

@router.post("/login", status_code=status.HTTP_200_OK)
async def login(data: LoginRequest):
    """
    Login existing user
    
    Args:
        data: LoginRequest with email and password
    
    Returns:
        Success message with JWT token and user info
    """
    # Get user from database
    user = get_user_by_email(data.email)

    # Verify credentials
    if not user or not verify_password(data.password, user["password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    # Generate JWT token
    token = create_access_token({"email": user["email"]})
    
    return {
        "success": True,
        "message": "Login successful",
        "token": token,
        "user": {
            "name": user["name"],
            "email": user["email"]
        }
    }

@router.get("/verify", status_code=status.HTTP_200_OK)
async def verify_token():
    """
    Verify if token is valid (optional - for future use)
    This would require JWT authentication middleware
    """
    return {
        "success": True,
        "message": "Token is valid"
    }