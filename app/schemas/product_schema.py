from datetime import datetime
from typing import Optional
from pydantic import BaseModel, HttpUrl

class ProductWatchBase(BaseModel):
    name: str
    url: HttpUrl
    desired_price: float
    notify_email: Optional[str] = None
    notify_telegram_id: Optional[str] = None
    css_selector: Optional[str] = None

class ProductWatchCreate(ProductWatchBase):
    pass

class ProductWatchUpdate(BaseModel):
    name: Optional[str] = None
    url: Optional[HttpUrl] = None
    desired_price: Optional[float] = None
    notify_email: Optional[str] = None
    notify_telegram_id: Optional[str] = None
    css_selector: Optional[str] = None
    is_active: Optional[bool] = None

class ProductWatchInDBBase(ProductWatchBase):
    id: int
    user_id: int
    current_price: Optional[float] = None
    is_active: bool
    is_notified: bool
    last_checked: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}

class ProductWatch(ProductWatchInDBBase):
    pass

class ProductWatchInDB(ProductWatchInDBBase):
    pass
