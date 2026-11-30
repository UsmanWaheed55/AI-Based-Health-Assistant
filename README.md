# AI-Based Health Assistant

A comprehensive full-stack health assistant application powered by AI, featuring real-time symptom analysis, health recommendations, and integration with medical databases.

## Features

- **AI-Powered Symptom Analysis**: Analyze symptoms and receive health insights
- **Real-Time Chat Interface**: Interactive chatbot for health queries
- **Health Recommendations**: Personalized health recommendations based on symptoms and profile
- **Hospital Locator**: Find nearby hospitals and medical facilities using Google Maps integration
- **Health History**: Track medical history and past consultations
- **User Authentication**: Secure user authentication with JWT tokens
- **Admin Dashboard**: Administrative tools for managing content and user data

## Technology Stack

### Frontend
- **Next.js 14** - React framework with TypeScript
- **React 18** - UI library
- **TypeScript** - Type-safe JavaScript
- **Tailwind CSS** - Utility-first CSS framework
- **React Hook Form** - Efficient form handling
- **TanStack Query (React Query)** - Server state management
- **Axios** - HTTP client

### Backend
- **Python 3.11** - Programming language
- **FastAPI** - Modern async web framework
- **Uvicorn** - ASGI server
- **SQLAlchemy 2** - Async ORM
- **Pydantic** - Data validation and settings management
- **Alembic** - Database migrations
- **asyncpg** - PostgreSQL async driver
- **Redis** - Caching and session management
- **Groq API** - LLM integration for AI responses

### Database & Infrastructure
- **PostgreSQL 16** - Primary database with pgvector extension
- **Redis 7** - Caching layer
- **Docker** - Containerization
- **Docker Compose** - Multi-container orchestration

### ML/Data Science
- **pandas** - Data manipulation
- **NumPy** - Numerical computing
- **scikit-learn** - Machine learning algorithms
- **XGBoost** - Gradient boosting
- **matplotlib/seaborn** - Visualization
- **Jupyter** - Interactive notebooks

## Project Structure

```
AI-Based Health Assistant/
├── backend/                    # FastAPI backend
│   ├── app/
│   │   ├── core/              # Configuration, logging, error handling
│   │   ├── db/                # Database session, models, Redis
│   │   ├── auth/              # Authentication endpoints
│   │   ├── users/             # User management
│   │   ├── symptoms/          # Symptom analysis endpoints
│   │   ├── chat/              # Chatbot endpoints
│   │   ├── recommendations/   # Health recommendations
│   │   ├── hospitals/         # Hospital locator
│   │   ├── prediction/        # ML model predictions
│   │   ├── history/           # Health history
│   │   ├── admin/             # Admin endpoints
│   │   ├── common/            # Health check, utilities
│   │   └── main.py            # FastAPI app entry point
│   ├── alembic/               # Database migrations
│   ├── tests/                 # Backend tests
│   ├── requirements.txt       # Python dependencies
│   ├── Dockerfile             # Backend container image
│   └── alembic.ini            # Alembic configuration
├── frontend/                   # Next.js frontend
│   ├── src/
│   │   ├── app/               # App router pages
│   │   ├── components/        # React components
│   │   ├── hooks/             # Custom React hooks
│   │   ├── lib/               # Utilities and helpers
│   │   └── types/             # TypeScript type definitions
│   ├── public/                # Static assets
│   ├── Dockerfile             # Frontend container image
│   ├── package.json           # Node.js dependencies
│   └── tsconfig.json          # TypeScript configuration
├── ml/                        # Machine learning models
│   ├── src/                   # ML code
│   ├── notebooks/             # Jupyter notebooks
│   ├── data/                  # Training data
│   ├── artifacts/             # Trained models
│   └── tests/                 # ML tests
├── infra/                     # Infrastructure code
│   └── postgres/              # PostgreSQL initialization
├── docs/                      # Documentation
├── docker-compose.yml         # Multi-container configuration
├── .env.example               # Environment template
├── .gitignore                 # Git ignore rules
└── README.md                  # This file
```

## Getting Started

### Prerequisites

- Docker and Docker Compose (recommended)
- Python 3.11+ (for local development)
- Node.js 22+ (for local frontend development)
- PostgreSQL 16 (for local database)
- Redis 7 (for local caching)

### Quick Start with Docker Compose

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd AI-Based\ Health\ Assistant
   ```

2. **Create environment file:**
   ```bash
   cp .env.example .env
   # Edit .env with your settings (Groq API key, Google Maps API key, etc.)
   ```

3. **Start all services:**
   ```bash
   docker-compose up -d
   ```

4. **Initialize database:**
   ```bash
   docker-compose exec backend alembic upgrade head
   ```

5. **Access the application:**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

### Local Development Setup

See [Local Development Guide](./docs/local-development.md) for detailed setup instructions.

## API Documentation

The API is self-documenting through Swagger/OpenAPI:
- **Interactive API Docs**: http://localhost:8000/docs
- **ReDoc Documentation**: http://localhost:8000/redoc
- **API Overview**: See [API Overview](./docs/api-overview.md)

## Architecture

For detailed information about the system architecture, design decisions, and component interactions, see [Architecture Guide](./docs/architecture.md).

## Development

### Backend Development

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend Development

```bash
cd frontend
npm install
npm run dev
# Access at http://localhost:3000
```

### Running Tests

**Backend tests:**
```bash
cd backend
pytest
```

**Frontend tests:**
```bash
cd frontend
npm test
```

## Database Migrations

Use Alembic to manage database schema changes:

```bash
cd backend

# Create a new migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Rollback one migration
alembic downgrade -1
```

## Environment Variables

Copy `.env.example` to `.env` and configure:

- `APP_ENV` - Environment (development/staging/production)
- `DATABASE_URL` - PostgreSQL connection string
- `REDIS_URL` - Redis connection string
- `JWT_SECRET` - Secret key for JWT tokens
- `GROQ_API_KEY` - API key for Groq LLM integration
- `GROQ_MODEL` - Groq model name (e.g., mixtral-8x7b-32768)
- `GOOGLE_MAPS_API_KEY` - Google Maps API key for hospital locator
- `CORS_ORIGINS` - Comma-separated list of allowed origins
- `LOG_LEVEL` - Logging level (INFO, DEBUG, WARNING, ERROR)

## Contributing

1. Create a feature branch: `git checkout -b feature/feature-name`
2. Make changes and commit: `git commit -am "description"`
3. Push to remote: `git push origin feature/feature-name`
4. Create a Pull Request

## Code Quality

- **Linting**: Use `ruff` for Python code
- **Formatting**: Use `black` for Python code
- **Type Checking**: Use `mypy` for Python type hints
- **Frontend Linting**: Use `eslint` for TypeScript/React

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For issues, questions, or contributions, please open an issue on GitHub or contact the development team.

## Deployment

See [Local Development Guide](./docs/local-development.md) for deployment instructions to staging/production environments.
