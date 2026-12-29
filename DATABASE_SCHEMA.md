# Database Schema Documentation

## Overview

MediNova AI Health Assistant uses a **dual-database strategy**:
- **Production**: Neon PostgreSQL (serverless Postgres with asyncpg driver)
- **Development**: SQLite (local file-based database)

The database schema is defined using **SQLAlchemy ORM** with declarative models and supports automatic table creation on startup.

---

## Database Configuration

### Connection Setup

**Location**: `backend/app/infrastructure/config/settings.py`

**Default Database URL**: `sqlite+aiosqlite:///./local_dev.db`

**PostgreSQL Support** (via `DATABASE_URL` environment variable):
1. Automatically converts `postgres://` → `postgresql+asyncpg://`
2. Strips unsupported asyncpg parameters (`sslmode`, `channel_binding`)
3. Adds `ssl: "require"` for Neon PostgreSQL connections
4. Enables `pool_pre_ping=True` for automatic reconnection

**Session Factory**: `backend/app/infrastructure/database/session.py`
- PostgreSQL: Connection pooling with `pool_size=5`, `max_overflow=10`, `pool_timeout=30s`
- SQLite: Single connection with `check_same_thread=False`

### Custom Type Adapters

**Location**: `backend/app/infrastructure/database/types.py`

#### GUID Type
- **PostgreSQL**: Native `UUID` type
- **SQLite**: `CHAR(36)` storing UUIDs as strings
- Automatic conversion between `uuid.UUID` objects and storage format

#### StringArray Type
- **PostgreSQL**: Native `ARRAY(String)` type
- **SQLite**: JSON-encoded string array
- Transparent list[str] handling in both databases

---

## Database Models

### Base Models and Mixins

**Location**: `backend/app/infrastructure/database/models/base.py`

#### Base
- Declarative base class for all models

#### TimestampMixin
- `created_at`: `DateTime` (default: `datetime.utcnow()`)
- `updated_at`: `DateTime` (auto-updates on modification)

#### UUIDMixin
- `id`: `UUID` primary key (default: `uuid.uuid4()`)

---

## Tables

### 1. users

**Model**: `backend/app/infrastructure/database/models/user.py`

**Purpose**: User accounts and authentication

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | UUID | PRIMARY KEY | Unique user identifier |
| `email` | String(255) | UNIQUE, NOT NULL, INDEX | User email address |
| `password_hash` | String(255) | NOT NULL | Bcrypt hashed password |
| `full_name` | String(255) | NOT NULL | User's full name |
| `role` | Enum(UserRole) | NOT NULL, DEFAULT='user' | User role (user/admin/doctor) |
| `is_active` | Boolean | NOT NULL, DEFAULT=True | Account active status |
| `is_verified` | Boolean | NOT NULL, DEFAULT=False | Email verification status |
| `created_at` | DateTime | NOT NULL | Account creation timestamp |
| `updated_at` | DateTime | NOT NULL | Last update timestamp |

**Indexes**:
- `ix_users_email_active` (email, is_active)
- `ix_users_email` (email)

**Relationships**:
- `symptom_checks` → One-to-Many (SymptomCheck)
- `predictions` → One-to-Many (Prediction)

**Enums** (`UserRole`):
- `USER` = "user"
- `ADMIN` = "admin"
- `DOCTOR` = "doctor"

---

### 2. symptoms

**Model**: `backend/app/infrastructure/database/models/symptom.py`

**Purpose**: Medical symptoms catalog

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | UUID | PRIMARY KEY | Unique symptom identifier |
| `name` | String(255) | UNIQUE, NOT NULL, INDEX | Normalized symptom name (e.g., "fever") |
| `description` | Text | NULLABLE | Detailed symptom description |
| `common_name` | String(255) | NULLABLE | Layman-friendly name |
| `created_at` | DateTime | NOT NULL | Creation timestamp |
| `updated_at` | DateTime | NOT NULL | Last update timestamp |

**Indexes**:
- `ix_symptoms_name` (name)

**Relationships**:
- `condition_symptoms` → One-to-Many (ConditionSymptom)

---

### 3. conditions

**Model**: `backend/app/infrastructure/database/models/condition.py`

**Purpose**: Medical conditions/diseases catalog

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | UUID | PRIMARY KEY | Unique condition identifier |
| `name` | String(255) | UNIQUE, NOT NULL, INDEX | Condition name (e.g., "influenza") |
| `description` | Text | NULLABLE | Detailed condition description |
| `severity` | Enum(Severity) | NOT NULL, DEFAULT='moderate' | Severity level |
| `icd_code` | String(50) | NULLABLE, INDEX | ICD-10 diagnosis code |
| `common_name` | String(255) | NULLABLE | Layman-friendly name |
| `created_at` | DateTime | NOT NULL | Creation timestamp |
| `updated_at` | DateTime | NOT NULL | Last update timestamp |

**Indexes**:
- `ix_conditions_name` (name)
- `ix_conditions_severity` (severity)
- `ix_conditions_icd_code` (icd_code)

**Relationships**:
- `condition_symptoms` → One-to-Many (ConditionSymptom)
- `emergency_rules` → One-to-Many (EmergencyRule)
- `recommendations` → One-to-Many (Recommendation)
- `predictions` → One-to-Many (Prediction)

**Enums** (`Severity`):
- `LOW` = "low"
- `MODERATE` = "moderate"
- `HIGH` = "high"
- `CRITICAL` = "critical"

---

### 4. condition_symptoms

**Model**: `backend/app/infrastructure/database/models/condition_symptom.py`

**Purpose**: Many-to-many association between conditions and symptoms with diagnostic weights

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | UUID | PRIMARY KEY | Unique association identifier |
| `condition_id` | UUID | FOREIGN KEY(conditions.id), NOT NULL, CASCADE | Condition reference |
| `symptom_id` | UUID | FOREIGN KEY(symptoms.id), NOT NULL, CASCADE | Symptom reference |
| `weight` | Float | NOT NULL, DEFAULT=1.0 | Diagnostic weight (0.0-1.0) |
| `is_primary` | Boolean | NOT NULL, DEFAULT=False | Is key/primary symptom |
| `created_at` | DateTime | NOT NULL | Creation timestamp |
| `updated_at` | DateTime | NOT NULL | Last update timestamp |

**Indexes**:
- `ix_condition_symptoms_condition` (condition_id)
- `ix_condition_symptoms_symptom` (symptom_id)
- `ix_condition_symptoms_weight` (weight)

**Relationships**:
- `condition` → Many-to-One (Condition)
- `symptom` → Many-to-One (Symptom)

---

### 5. symptom_checks

**Model**: `backend/app/infrastructure/database/models/symptom_check.py`

**Purpose**: User symptom check sessions (audit trail)

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | UUID | PRIMARY KEY | Unique check identifier |
| `user_id` | UUID | FOREIGN KEY(users.id), NOT NULL, CASCADE | User reference |
| `reported_symptoms` | StringArray | NOT NULL | List of raw symptom strings |
| `session_data` | String | NULLABLE | JSON session metadata |
| `created_at` | DateTime | NOT NULL | Check submission timestamp |
| `updated_at` | DateTime | NOT NULL | Last update timestamp |

**Indexes**:
- `ix_symptom_checks_user` (user_id)
- `ix_symptom_checks_created` (created_at)

**Relationships**:
- `user` → Many-to-One (User)
- `predictions` → One-to-Many (Prediction)

**Notes**:
- `reported_symptoms`: Stores user's exact input (supports Urdu/Roman Urdu/English)
- `session_data`: Stores normalized symptoms, emergency flags, etc. as JSON

---

### 6. predictions

**Model**: `backend/app/infrastructure/database/models/prediction.py`

**Purpose**: ML prediction results linking symptom checks to conditions

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | UUID | PRIMARY KEY | Unique prediction identifier |
| `user_id` | UUID | FOREIGN KEY(users.id), NOT NULL, CASCADE | User reference |
| `symptom_check_id` | UUID | FOREIGN KEY(symptom_checks.id), NOT NULL, CASCADE | Check session reference |
| `condition_id` | UUID | FOREIGN KEY(conditions.id), NOT NULL, RESTRICT | Predicted condition |
| `confidence_score` | Float | NOT NULL | Confidence (0.0-1.0) |
| `model_version` | String(50) | NULLABLE | ML model version used |
| `is_reviewed` | Boolean | NOT NULL, DEFAULT=False | Medical professional review flag |
| `created_at` | DateTime | NOT NULL | Prediction timestamp |
| `updated_at` | DateTime | NOT NULL | Last update timestamp |

**Indexes**:
- `ix_predictions_user` (user_id)
- `ix_predictions_symptom_check` (symptom_check_id)
- `ix_predictions_condition` (condition_id)
- `ix_predictions_confidence` (confidence_score)
- `ix_predictions_created` (created_at)

**Relationships**:
- `user` → Many-to-One (User)
- `symptom_check` → Many-to-One (SymptomCheck)
- `condition` → Many-to-One (Condition)

---

### 7. emergency_rules

**Model**: `backend/app/infrastructure/database/models/emergency_rule.py`

**Purpose**: Emergency detection rules for critical symptom combinations

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | UUID | PRIMARY KEY | Unique rule identifier |
| `condition_id` | UUID | FOREIGN KEY(conditions.id), NOT NULL, CASCADE | Associated condition |
| `rule_name` | String(255) | NOT NULL, INDEX | Rule display name |
| `description` | Text | NOT NULL | Emergency warning description |
| `urgency` | Enum(Urgency) | NOT NULL, DEFAULT='urgent' | Urgency level |
| `action_required` | Text | NOT NULL | Required immediate action instructions |
| `is_active` | Boolean | NOT NULL, DEFAULT=True | Rule active status |
| `created_at` | DateTime | NOT NULL | Creation timestamp |
| `updated_at` | DateTime | NOT NULL | Last update timestamp |

**Indexes**:
- `ix_emergency_rules_condition` (condition_id)
- `ix_emergency_rules_urgency` (urgency)
- `ix_emergency_rules_active` (is_active)
- `ix_emergency_rules_rule_name` (rule_name)

**Relationships**:
- `condition` → Many-to-One (Condition)

**Enums** (`Urgency`):
- `ROUTINE` = "routine"
- `URGENT` = "urgent"
- `EMERGENCY` = "emergency"

---

### 8. recommendations

**Model**: `backend/app/infrastructure/database/models/recommendation.py`

**Purpose**: Health recommendations for each condition

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | UUID | PRIMARY KEY | Unique recommendation identifier |
| `condition_id` | UUID | FOREIGN KEY(conditions.id), NOT NULL, CASCADE | Associated condition |
| `recommendation_type` | Enum(RecommendationType) | NOT NULL | Recommendation category |
| `title` | String(255) | NOT NULL | Recommendation title |
| `content` | Text | NOT NULL | Detailed recommendation content |
| `is_approved` | Boolean | NOT NULL, DEFAULT=False | Medical professional approval flag |
| `priority` | Integer | NOT NULL, DEFAULT=5 | Display priority (1=highest, 10=lowest) |
| `is_active` | Boolean | NOT NULL, DEFAULT=True | Active status |
| `created_at` | DateTime | NOT NULL | Creation timestamp |
| `updated_at` | DateTime | NOT NULL | Last update timestamp |

**Indexes**:
- `ix_recommendations_condition` (condition_id)
- `ix_recommendations_type` (recommendation_type)
- `ix_recommendations_approved` (is_approved)
- `ix_recommendations_active` (is_active)

**Relationships**:
- `condition` → Many-to-One (Condition)

**Enums** (`RecommendationType`):
- `SELF_CARE` = "self_care"
- `DOCTOR_VISIT` = "doctor_visit"
- `EMERGENCY` = "emergency"
- `LIFESTYLE` = "lifestyle"
- `MEDICATION` = "medication"
- `DIAGNOSTIC_TEST` = "diagnostic_test"

---

## Entity Relationship Diagram

```
┌─────────────┐
│   users     │
└──────┬──────┘
       │
       │ 1:N
       │
   ┌───┴──────────────────┐
   │                      │
   ▼                      ▼
┌────────────────┐   ┌──────────────┐
│ symptom_checks │   │ predictions  │
└───────┬────────┘   └──────┬───────┘
        │ 1:N               │ N:1
        │                   │
        └───────────────────┘
                   │
                   │ N:1
                   ▼
            ┌─────────────┐
            │ conditions  │
            └──────┬──────┘
                   │
       ┌───────────┼───────────┬──────────────┐
       │           │           │              │
       │ 1:N       │ 1:N       │ 1:N          │ 1:N
       │           │           │              │
       ▼           ▼           ▼              ▼
┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────────┐
│ condition│ │emergency │ │recommend-│ │   symptoms   │
│ symptoms │ │  rules   │ │ ations   │ └──────────────┘
└─────┬────┘ └──────────┘ └──────────┘        ▲
      │                                        │
      │ N:1                                    │
      └────────────────────────────────────────┘
```

---

## Database Seeding

**Location**: `backend/app/infrastructure/database/seed_service.py`

**Trigger**: Automatic on startup via `init_database()` in `session.py`

**Behavior**: Idempotent seeding - safe to run multiple times
- Checks if `symptoms` table is empty
- If empty, populates all tables from `seed_data.py`
- Uses stable keys to prevent duplicates on re-runs

**Seed Data Location**: `backend/app/infrastructure/database/seed_data.py`

**Initial Dataset**:
- **Symptoms**: 10 common symptoms (fever, cough, headache, fatigue, etc.)
- **Conditions**: 5 medical conditions (common_cold, influenza, migraine, tension_headache, acute_bronchitis)
- **Condition-Symptom Mappings**: Weighted associations with primary symptom flags
- **Emergency Rules**: Critical symptom combination alerts
- **Recommendations**: Health guidance for each condition

---

## Database Migration Support

**Tool**: Alembic (SQLAlchemy migration framework)

**Configuration**: `backend/alembic/`

**Migration Commands**:
```bash
# Generate migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

**Note**: Current deployment uses automatic table creation via `Base.metadata.create_all()` on startup. Alembic is configured but not actively used in production.

---

## PostgreSQL vs SQLite Compatibility

| Feature | PostgreSQL | SQLite |
|---------|-----------|--------|
| UUID Type | Native UUID | CHAR(36) with conversion |
| Array Type | Native ARRAY | JSON-encoded string |
| Enums | Native ENUM | String constraints |
| Connection Pooling | Yes (asyncpg) | Single connection |
| SSL/TLS | Required (Neon) | N/A |
| Concurrent Writes | High concurrency | Single writer |
| Auto-increment | SERIAL/IDENTITY | AUTOINCREMENT |

**Type Adapters** ensure transparent operation across both databases via custom `GUID` and `StringArray` types.

---

## Security Considerations

1. **Password Storage**: Bcrypt hashed passwords (never plain text)
2. **Foreign Key Constraints**: Enforced cascade deletes and restrict policies
3. **SSL Connections**: Required for PostgreSQL production (Neon)
4. **Connection Pooling**: Automatic reconnection with `pool_pre_ping=True`
5. **Prepared Statements**: SQLAlchemy ORM uses parameterized queries (prevents SQL injection)

---

## Performance Optimizations

1. **Indexes**: Strategic indexes on frequently queried columns (email, name, created_at, foreign keys)
2. **Connection Pooling**: PostgreSQL connection reuse (pool_size=5, max_overflow=10)
3. **Lazy Loading**: SQLAlchemy relationships use lazy loading by default
4. **Query Optimization**: Select only needed columns, join optimization
5. **Composite Indexes**: Multi-column indexes on common query patterns

---

## Medical Data Disclaimer

**IMPORTANT**: This database contains preliminary medical information for educational and demonstration purposes only. All recommendations require professional medical review (`is_approved` flag). The system includes prominent medical disclaimers stating this is not a substitute for professional medical advice.
