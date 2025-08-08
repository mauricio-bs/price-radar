import asyncio
from typing import Optional
import aiosmtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import httpx
from app.core.config import settings

class Notifier:
    def __init__(self):
        self.smtp_host = settings.SMTP_HOST
        self.smtp_port = settings.SMTP_PORT
        self.smtp_user = settings.SMTP_USER
        self.smtp_password = settings.SMTP_PASSWORD
        self.smtp_tls = settings.SMTP_TLS
        self.from_email = settings.EMAILS_FROM_EMAIL
        self.from_name = settings.EMAILS_FROM_NAME
        self.telegram_token = settings.TELEGRAM_BOT_TOKEN
    
    async def send_email(self, to_email: str, subject: str, body: str) -> bool:
        if not all([self.smtp_host, self.smtp_port, self.smtp_user, self.smtp_password]):
            return False
        
        try:
            message = MIMEMultipart()
            message["From"] = f"{self.from_name} <{self.from_email}>"
            message["To"] = to_email
            message["Subject"] = subject
            
            message.attach(MIMEText(body, "html"))
            
            await aiosmtplib.send(
                message,
                hostname=self.smtp_host,
                port=self.smtp_port,
                username=self.smtp_user,
                password=self.smtp_password,
                use_tls=self.smtp_tls,
            )
            return True
        except Exception as e:
            print(f"Failed to send email: {e}")
            return False
    
    async def send_telegram(self, chat_id: str, message: str) -> bool:
        if not self.telegram_token:
            return False
        
        try:
            url = f"https://api.telegram.org/bot{self.telegram_token}/sendMessage"
            async with httpx.AsyncClient() as client:
                response = await client.post(url, json={
                    "chat_id": chat_id,
                    "text": message,
                    "parse_mode": "HTML"
                })
                return response.status_code == 200
        except Exception as e:
            print(f"Failed to send Telegram message: {e}")
            return False
    
    async def send_price_alert(
        self,
        product_name: str,
        current_price: float,
        desired_price: float,
        url: str,
        email: Optional[str] = None,
        telegram_id: Optional[str] = None
    ) -> dict:
        if not product_name or not url:
            return {"error": "Missing required parameters"}
        
        if current_price <= 0 or desired_price <= 0:
            return {"error": "Invalid price values"}
        subject = f"🚨 Price Alert: {product_name}"
        body = f"""
        <h2>Price Alert!</h2>
        <p><strong>Product:</strong> {product_name}</p>
        <p><strong>Current Price:</strong> R$ {current_price:.2f}</p>
        <p><strong>Desired Price:</strong> R$ {desired_price:.2f}</p>
        <p><strong>Savings:</strong> R$ {desired_price - current_price:.2f}</p>
        <p><a href="{url}">View Product</a></p>
        """
        
        message = f"""
🚨 <b>Price Alert!</b>

<b>Product:</b> {product_name}
<b>Current Price:</b> R$ {current_price:.2f}
<b>Desired Price:</b> R$ {desired_price:.2f}
<b>Savings:</b> R$ {desired_price - current_price:.2f}

<a href="{url}">View Product</a>
        """
        
        results = {}
        
        if email:
            results["email"] = await self.send_email(email, subject, body)
        
        if telegram_id:
            results["telegram"] = await self.send_telegram(telegram_id, message)
        
        return results

notifier = Notifier()
