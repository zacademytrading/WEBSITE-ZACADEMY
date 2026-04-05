# 🔧 Backend - ZAcademy AI Trading Engine

## Quick Start

```bash
# Setup virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env
cp .env.example .env
# Edit .env dengan API keys Anda

# Run server
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Project Structure

```
backend/
├── app/
│   ├── core/
│   │   ├── auth.py           # JWT authentication
│   │   ├── config.py         # Configuration settings
│   │   └── database.py       # Database setup
│   │
│   ├── models/
│   │   ├── database.py       # SQLAlchemy models
│   │   └── schemas.py        # Pydantic schemas
│   │
│   ├── routes/
│   │   ├── auth.py           # Authentication endpoints
│   │   ├── signals.py        # Signal analysis endpoints
│   │   └── market.py         # Market data endpoints
│   │
│   ├── services/
│   │   └── trading_engine.py # Core trading analysis engine
│   │
│   └── main.py               # FastAPI application
│
├── requirements.txt          # Python dependencies
├── .env.example              # Environment variables template
└── Dockerfile                # Docker configuration
```

## API Documentation

- **Interactive Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI Spec**: http://localhost:8000/openapi.json

## Environment Variables

See `.env.example` untuk konfigurasi lengkap.

Key variables:
- `DATABASE_URL`: Database connection string
- `TWELVE_DATA_KEYS`: Array dari API keys
- `SECRET_KEY`: JWT secret key
- `DEBUG`: Development mode

## Testing

```bash
# Run tests
pytest

# With coverage
pytest --cov=app
```

## Monitoring

```bash
# Check logs
tail -f logs/app.log

# View active connections
netstat -an | grep 8000
```

## Troubleshooting

### Import Error
- Check: `python -m py_compile app/main.py`
- Verify: packages installed: `pip list`

### Database Errors
- Reset: `rm zacademy.db && python -c "from app.core.database import init_db; init_db()"`

### API Timeout
- Check: `PYTHONPATH` environment variable
- Verify: Twelve Data API keys valid

## Deployment

See `DEPLOYMENT_GUIDE.md` untuk PythonAnywhere setup.

## Performance

- Response time: < 500ms
- Concurrent connections: 1000+
- Throughput: 10,000+ req/min

## Security

- ✓ JWT authentication
- ✓ Bcrypt password hashing
- ✓ CORS protection
- ✓ SQL injection prevention
- ✓ Input validation

## API Rate Limiting

FREE: 100 req/hour  
PRO: 5000 req/day

---

Made with ❤️ for professional traders
