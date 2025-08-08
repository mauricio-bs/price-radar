from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer
from jose import jwt, JWTError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.config import settings
from app.db.session import get_db
from app.models.user import User
from app.models.product import ProductWatch
from app.schemas.product_schema import ProductWatchCreate, ProductWatch as ProductWatchSchema

router = APIRouter()
security = HTTPBearer()

async def get_current_user(
    db: AsyncSession = Depends(get_db),
    token: str = Depends(security)
) -> User:
    """
    Get current user from JWT token.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token.credentials, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    result = await db.execute(select(User).where(User.id == int(user_id)))
    user = result.scalar_one_or_none()
    if user is None:
        raise credentials_exception
    return user

@router.post("/watch", response_model=ProductWatchSchema)
async def create_watch(
    *,
    db: AsyncSession = Depends(get_db),
    watch_in: ProductWatchCreate,
    current_user: User = Depends(get_current_user),
) -> Any:
    """
    Create a new product watch.
    """
    watch = ProductWatch(
        user_id=current_user.id,
        name=watch_in.name,
        url=str(watch_in.url),
        desired_price=watch_in.desired_price,
        notify_email=watch_in.notify_email,
        notify_telegram_id=watch_in.notify_telegram_id,
        css_selector=watch_in.css_selector,
    )
    db.add(watch)
    await db.commit()
    await db.refresh(watch)
    return watch

@router.get("/watch", response_model=List[ProductWatchSchema])
async def list_watches(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Any:
    """
    List all watches for the current user.
    """
    result = await db.execute(
        select(ProductWatch).where(ProductWatch.user_id == current_user.id)
    )
    watches = result.scalars().all()
    return watches
