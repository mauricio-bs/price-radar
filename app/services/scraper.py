import re
import asyncio
from typing import Optional, Tuple
from bs4 import BeautifulSoup
import httpx
from playwright.async_api import async_playwright
from app.core.config import settings

class PriceScraper:
    def __init__(self):
        self.timeout = settings.SCRAPING_TIMEOUT
        self.max_retries = settings.SCRAPING_MAX_RETRIES
    
    async def extract_price(self, url: str, css_selector: Optional[str] = None) -> Tuple[Optional[float], Optional[str]]:
        if not url or not url.strip():
            return None, "Invalid URL provided"
        
        try:
            if settings.SCRAPING_MODE == "playwright":
                return await self._extract_with_playwright(url, css_selector)
            else:
                return await self._extract_with_httpx(url, css_selector)
        except Exception as e:
            return None, f"Unexpected error during scraping: {str(e)}"
    
    async def _extract_with_httpx(self, url: str, css_selector: Optional[str] = None) -> Tuple[Optional[float], Optional[str]]:
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            for attempt in range(self.max_retries):
                try:
                    response = await client.get(url)
                    response.raise_for_status()
                    
                    soup = BeautifulSoup(response.text, 'html.parser')
                    
                    if css_selector:
                        price_element = soup.select_one(css_selector)
                        if price_element:
                            price = self._extract_price_from_text(price_element.get_text())
                            if price:
                                return price, None
                    
                    price = await self._find_price_heuristically(soup)
                    if price:
                        return price, None
                    
                    return None, "No price found on page"
                    
                except httpx.TimeoutException:
                    if attempt == self.max_retries - 1:
                        return None, "Request timeout"
                    await asyncio.sleep(1)
                except Exception as e:
                    if attempt == self.max_retries - 1:
                        return None, f"Request failed: {str(e)}"
                    await asyncio.sleep(1)
        
        return None, "Failed to extract price after all retries"
    
    async def _extract_with_playwright(self, url: str, css_selector: Optional[str] = None) -> Tuple[Optional[float], Optional[str]]:
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            try:
                page = await browser.new_page()
                await page.goto(url, wait_until='networkidle', timeout=self.timeout * 1000)
                
                if css_selector:
                    try:
                        element = await page.wait_for_selector(css_selector, timeout=5000)
                        if element:
                            text = await element.text_content()
                            price = self._extract_price_from_text(text)
                            if price:
                                return price, None
                    except:
                        pass
                
                page_content = await page.content()
                soup = BeautifulSoup(page_content, 'html.parser')
                price = await self._find_price_heuristically(soup)
                
                if price:
                    return price, None
                else:
                    return None, "No price found on page"
                    
            finally:
                await browser.close()
    
    async def _find_price_heuristically(self, soup: BeautifulSoup) -> Optional[float]:
        price_selectors = [
            '[class*="price"]',
            '[class*="Price"]',
            '[id*="price"]',
            '[id*="Price"]',
            '.price',
            '.Price',
            '[data-price]',
            '[data-testid*="price"]',
        ]
        
        for selector in price_selectors:
            elements = soup.select(selector)
            for element in elements:
                price = self._extract_price_from_text(element.get_text())
                if price:
                    return price
        
        text_content = soup.get_text()
        price = self._extract_price_from_text(text_content)
        return price
    
    def _extract_price_from_text(self, text: str) -> Optional[float]:
        patterns = [
            r'R\$\s*([\d.,]+)',
            r'\$\s*([\d.,]+)',
            r'€\s*([\d.,]+)',
            r'£\s*([\d.,]+)',
            r'([\d.,]+)\s*R\$',
            r'([\d.,]+)\s*\$',
            r'([\d.,]+)\s*€',
            r'([\d.,]+)\s*£',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                try:
                    price_str = match.group(1).replace(',', '.')
                    price_str = re.sub(r'[^\d.]', '', price_str)
                    return float(price_str)
                except (ValueError, TypeError):
                    continue
        
        return None

scraper = PriceScraper()
