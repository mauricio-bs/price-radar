from sqlalchemy import Column, Integer, String, Float, Boolean, Text, ForeignKey
from sqlalchemy.orm import relationship
from app.db.base import Base

class ProductWatch(Base):
    __tablename__ = "product_watches"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String, nullable=False)
    url = Column(String, nullable=False)
    desired_price = Column(Float, nullable=False)
    current_price = Column(Float, nullable=True)
    notify_email = Column(String, nullable=True)
    notify_telegram_id = Column(String, nullable=True)
    css_selector = Column(String, nullable=True)  # Custom CSS selector for price extraction
    is_active = Column(Boolean, default=True)
    is_notified = Column(Boolean, default=False)  # Track if notification was sent
    last_checked = Column(String, nullable=True)  # Store last check timestamp
    
    # Relationships
    user = relationship("User", back_populates="watches")
    
    def __repr__(self):
        return f"<ProductWatch(id={self.id}, name='{self.name}', url='{self.url}')>"
