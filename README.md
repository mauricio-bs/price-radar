# PriceRadar

A FastAPI-based price monitoring application that tracks product prices and sends notifications when prices drop below desired thresholds.

## Features

- 🔐 JWT-based authentication
- 📊 Product price monitoring with configurable intervals
- 🌐 Web scraping with fallback support (httpx + Playwright)
- 📧 Email notifications via SMTP
- 📱 Telegram notifications via Bot API
- 🗄️ PostgreSQL support with SQLite for development
- 🐳 Docker and Docker Compose support
- 🧪 Comprehensive test suite

## Quick Start

### Prerequisites

- Python 3.11+
- Docker and Docker Compose (for containerized setup)

### Local Development

1. **Clone and setup environment:**
```bash
git clone <repository-url>
cd PriceRadar
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

2. **Configure environment:**
```bash
cp .env.example .env
# Edit .env with your settings
```

3. **Run the application:**
```bash
uvicorn app.main:app --reload
```

4. **Access the API:**
- API Documentation: http://localhost:8000/docs
- Health Check: http://localhost:8000/health

### Docker Setup

1. **Build and run with Docker Compose:**
```bash
docker-compose up --build
```

2. **Access the application:**
- API: http://localhost:8000
- Database: localhost:5432

## API Endpoints

### Authentication
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - Login and get JWT token

### Product Monitoring
- `POST /api/v1/watch` - Create new price watch (requires auth)
- `GET /api/v1/watch` - List user's watches (requires auth)

## Configuration

### Environment Variables

Create a `.env` file based on `.env.example`:

```env
# Application
SECRET_KEY=your-super-secret-key-here
DEBUG=false

# Database
DATABASE_URL=sqlite+aiosqlite:///./priceradar.db  # Development
# DATABASE_URL=postgresql+asyncpg://user:pass@localhost:5432/priceradar  # Production

# Email Settings
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-specific-password
EMAILS_FROM_EMAIL=your-email@gmail.com
EMAILS_FROM_NAME=PriceRadar

# Telegram Settings
TELEGRAM_BOT_TOKEN=your-telegram-bot-token

# Scraping Settings
SCRAPING_MODE=simple  # or "playwright"
SCRAPING_TIMEOUT=30
SCRAPING_MAX_RETRIES=3

# Scheduler Settings
SCHEDULER_ENABLED=true
SCHEDULER_INTERVAL_MINUTES=30
```

### Email Setup (Gmail)

1. Enable 2-factor authentication
2. Generate an App Password
3. Use the App Password in `SMTP_PASSWORD`

### Telegram Bot Setup

1. Create a bot with @BotFather
2. Get your bot token
3. Add the token to `TELEGRAM_BOT_TOKEN`
4. Users need to send `/start` to your bot to get their chat ID

## Usage Examples

### Register a User
```bash
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "password123"}'
```

### Login
```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=user@example.com&password=password123"
```

### Create a Price Watch
```bash
curl -X POST "http://localhost:8000/api/v1/watch" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "iPhone 15",
    "url": "https://example.com/iphone15",
    "desired_price": 5000.0,
    "notify_email": "user@example.com",
    "css_selector": ".price-value"
  }'
```

## Testing

Run the test suite:

```bash
# Install test dependencies
pip install pytest pytest-asyncio

# Run tests
pytest tests/

# Run with coverage
pytest --cov=app tests/
```

## Development

### Project Structure
```
PriceRadar/
├── app/
│   ├── main.py              # FastAPI application
│   ├── core/                # Configuration and security
│   ├── db/                  # Database setup
│   ├── models/              # SQLAlchemy models
│   ├── schemas/             # Pydantic schemas
│   ├── routers/             # API endpoints
│   ├── services/            # Business logic
│   └── tasks/               # Background tasks
├── tests/                   # Test files
├── requirements.txt          # Python dependencies
├── Dockerfile               # Container configuration
├── docker-compose.yml       # Multi-container setup
└── README.md               # This file
```

### Key Components

- **Scraper Service**: Handles web scraping with httpx and Playwright fallback
- **Notifier Service**: Manages email and Telegram notifications
- **Scheduler**: Runs price checks every 30 minutes (configurable)
- **Authentication**: JWT-based with password hashing

## Production Deployment

### Environment Variables
- Change `SECRET_KEY` to a strong random string
- Use PostgreSQL for production database
- Configure proper SMTP settings
- Set `DEBUG=false`

### Docker Production
```bash
# Build production image
docker build -t priceradar:latest .

# Run with production settings
docker run -d \
  -p 8000:8000 \
  -e DATABASE_URL=postgresql+asyncpg://... \
  -e SECRET_KEY=your-production-secret \
  priceradar:latest
```

## Troubleshooting

### Common Issues

1. **Database connection errors**: Check `DATABASE_URL` format
2. **Email not sending**: Verify SMTP settings and app passwords
3. **Telegram notifications failing**: Check bot token and chat ID
4. **Price extraction failing**: Try different CSS selectors or enable Playwright mode

### Logs
- Application logs are printed to stdout
- Scheduler logs show price check progress
- Scraper logs show extraction attempts

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

This project is licensed under the MIT License.

## Next Steps

1. **Add Dashboard**: Create a React frontend for better UX
2. **Migrate to Celery**: Move scheduler to distributed task queue
3. **Add Analytics**: Track price history and trends
4. **Multi-currency**: Support different currencies
5. **Mobile App**: Create native mobile applications
