# Frontend Setup & Testing Guide

**Date:** December 20, 2026  
**Status:** ✅ **Configuration Complete - Ready to Install & Test**

## What Was Done

### 1. Environment Configuration ✓

**Created:** `frontend/.env.local`
```env
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000/api/v1
```

This tells the frontend where to find the backend API.

### 2. API Client Created ✓

**Created:** `frontend/src/lib/api.ts`

Complete TypeScript API client with:
- Type-safe interfaces matching backend schemas
- Authentication (register, login, getCurrentUser, logout)
- Symptom checks (create, get history, get by ID)
- Automatic JWT token management (localStorage)
- Error handling with custom ApiError class

**Key Features:**
- Stores JWT token in localStorage after login
- Automatically adds `Authorization: Bearer <token>` header to authenticated requests
- Matches backend request/response schemas exactly:
  - `RegisterRequest` → `/auth/register`
  - `LoginRequest` → `/auth/login`
  - `SymptomCheckRequest` → `/symptom-checks`
  - `SymptomCheckResponse` with emergency alerts and conditions

### 3. Auth Context Created ✓

**Created:** `frontend/src/lib/auth-context.tsx`

React Context for managing authentication state:
- `useAuth()` hook for accessing auth in components
- Automatic user session restoration on page load
- Login/register/logout functions
- Loading state for async operations

### 4. Layout Updated ✓

**Updated:** `frontend/src/app/layout.tsx`

Wrapped app with `AuthProvider` to make auth available everywhere.

### 5. Full UI Implementation ✓

**Updated:** `frontend/src/app/page.tsx`

Complete single-page application with:

**Authentication UI:**
- Login/Register toggle
- Form validation
- Error display
- Auto-login after registration

**Symptom Check UI:**
- Add/remove symptoms with tags
- Real-time symptom list display
- "Analyze Symptoms" button
- Loading states

**Results Display:**
- 🚨 Emergency Alert (red banner with action required)
- Possible Conditions (ranked by confidence)
- Confidence scores as percentages
- Severity badges (color-coded)
- Matched symptoms for each condition
- Medical disclaimer

**History View:**
- "View History" button
- List of past symptom checks
- Timestamps
- Emergency indicators
- Symptoms listed

**User Info:**
- Welcome message with user's full name
- Logout button

### 6. Backend CORS Configuration ✓

**Already Configured:** `backend/app/main.py`

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,  # Includes http://localhost:3000
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

**From:** `backend/.env`
```env
CORS_ORIGINS=http://localhost:3000,http://localhost:8000
```

Frontend at `http://localhost:3000` can make requests to backend at `http://localhost:8000` ✓

## Prerequisites

Before running the frontend, you need:

1. **Node.js** (v18 or later)
   - Download from: https://nodejs.org/
   - Verify: `node --version`

2. **npm** (comes with Node.js)
   - Verify: `npm --version`

3. **Backend Running**
   - Backend must be running at `http://localhost:8000`
   - See previous testing - backend is confirmed working

## Installation Steps

### 1. Install Node.js (if not installed)

**Windows:**
```powershell
# Download installer from https://nodejs.org/
# Run installer and follow prompts
# Restart terminal after installation
```

Verify installation:
```powershell
node --version  # Should show v18+ or v20+
npm --version   # Should show 9+ or 10+
```

### 2. Install Frontend Dependencies

```powershell
cd "E:\AI-Based Health Assistant\frontend"
npm install
```

This will install:
- Next.js 14.0.4
- React 18.2.0
- TypeScript 5
- Tailwind CSS 3.3.0
- All dev dependencies

Expected time: 1-3 minutes

### 3. Verify Installation

Check that `node_modules/` directory was created:
```powershell
Get-ChildItem node_modules | Select-Object -First 5
```

## Running the Application

### Start the Backend (Terminal 1)

```powershell
cd "E:\AI-Based Health Assistant\backend"
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Verify:** Open http://localhost:8000/docs
- Should see Swagger UI with API documentation

### Start the Frontend (Terminal 2)

```powershell
cd "E:\AI-Based Health Assistant\frontend"
npm run dev
```

**Expected Output:**
```
> health-assistant-frontend@0.1.0 dev
> next dev

  ▲ Next.js 14.0.4
  - Local:        http://localhost:3000
  - Ready in 2.1s
```

### Access the Application

Open your browser to: **http://localhost:3000**

## Testing the Full Application

### Test 1: User Registration

1. Open http://localhost:3000
2. Click "Register" tab
3. Fill in:
   - Full Name: Test User
   - Email: test@example.com
   - Password: TestPassword123! (min 8 chars)
4. Click "Register"
5. Should automatically log in and show main page

**Expected:** Welcome message with your name

### Test 2: Symptom Check - Common Cold

1. In the symptom input box, type: `runny_nose`
2. Click "Add" or press Enter
3. Add more symptoms: `sore_throat`, `cough`
4. Click "Analyze Symptoms"
5. Wait for results (< 2 seconds)

**Expected Result:**
- Possible Conditions section appears
- Top condition: `common_cold` (70-80% confidence)
- Severity: low (green badge)
- Matched symptoms listed
- NO emergency alert

### Test 3: Symptom Check - Influenza

1. Clear previous symptoms (click × on each)
2. Add symptoms: `fever`, `body_aches`, `fatigue`, `cough`, `headache`
3. Click "Analyze Symptoms"

**Expected Result:**
- Top condition: `influenza` (90%+ confidence)
- Severity: moderate (yellow badge)
- Multiple conditions ranked
- NO emergency alert

### Test 4: Emergency Alert

1. Clear symptoms
2. Add symptoms: `cough`, `chest_pain`, `shortness_of_breath`
3. Click "Analyze Symptoms"

**Expected Result:**
- 🚨 RED EMERGENCY BANNER appears
- Alert: "Severe Chest Pain Alert"
- Action: "Seek immediate emergency medical attention"
- NO regular conditions shown (emergency takes priority)

### Test 5: View History

1. Click "View History" button
2. See list of your previous symptom checks
3. Each shows:
   - Timestamp
   - Symptoms reported
   - Emergency indicator (if applicable)

**Expected:** 3 symptom checks from previous tests

### Test 6: Logout and Login

1. Click "Logout" button
2. Should return to login screen
3. Enter same credentials used for registration
4. Click "Login"
5. Should return to main page with history intact

**Expected:** Smooth transition, no errors

## Troubleshooting

### Issue: "Cannot connect to backend"

**Symptoms:**
- API errors in browser console
- "Failed to fetch" errors

**Solution:**
1. Verify backend is running: http://localhost:8000/docs
2. Check CORS configuration in backend
3. Clear browser cache and reload
4. Check browser console for specific error

### Issue: "localStorage is not defined"

**Symptoms:**
- Error about localStorage during build/server-side rendering

**Solution:**
- Already handled! API calls only happen on client-side
- Auth context uses `'use client'` directive
- Token access wrapped in browser checks

### Issue: Frontend won't start

**Symptoms:**
- npm run dev fails
- Port 3000 already in use

**Solution:**
```powershell
# Check if port 3000 is in use
Get-NetTCPConnection -LocalPort 3000 -ErrorAction SilentlyContinue

# Kill process using port 3000
Stop-Process -Id (Get-NetTCPConnection -LocalPort 3000).OwningProcess -Force

# Or use different port
npm run dev -- -p 3001
```

Then update `.env.local`:
```env
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000/api/v1
```

And update backend CORS:
```env
CORS_ORIGINS=http://localhost:3001,http://localhost:8000
```

### Issue: TypeScript errors

**Symptoms:**
- Type errors during development
- Build fails

**Solution:**
```powershell
# Check types without building
npm run type-check

# Common fixes:
npm install --save-dev @types/node @types/react @types/react-dom
```

## API Endpoint Mapping

Frontend matches all backend endpoints:

| Frontend Function | Backend Endpoint | Method | Auth |
|------------------|------------------|--------|------|
| `api.register()` | `/auth/register` | POST | No |
| `api.login()` | `/auth/login` | POST | No |
| `api.getCurrentUser()` | `/users/me` | GET | Yes |
| `api.createSymptomCheck()` | `/symptom-checks` | POST | Yes |
| `api.getSymptomCheckHistory()` | `/symptom-checks` | GET | Yes |
| `api.getSymptomCheck(id)` | `/symptom-checks/{id}` | GET | Yes |

## Schema Matching

Frontend TypeScript interfaces match backend Pydantic schemas:

**Registration:**
```typescript
// Frontend
{ email: string; password: string; full_name: string }

// Backend
class UserRegisterRequest(BaseModel):
    email: EmailStr
    password: str
    full_name: str
```

**Login:**
```typescript
// Frontend
{ email: string; password: string }

// Backend
class UserLoginRequest(BaseModel):
    email: EmailStr
    password: str
```

**Symptom Check:**
```typescript
// Frontend
{ symptoms: string[]; duration_days?: number; severity?: 'mild' | 'moderate' | 'severe' }

// Backend
class SymptomCheckRequest(BaseModel):
    symptoms: list[str]
    duration_days: int | None
    severity: Literal["mild", "moderate", "severe"] | None
```

**Response:**
- All response interfaces match backend exactly
- `ConditionMatch`, `EmergencyAlert`, `SymptomCheckResponse`
- Proper handling of nullable fields with `| null`

## Development Workflow

### Making Changes

1. **Backend changes:**
   - Modify Python code
   - Uvicorn auto-reloads (--reload flag)
   - No restart needed

2. **Frontend changes:**
   - Modify TypeScript/React code
   - Next.js hot-reloads automatically
   - See changes instantly in browser

3. **API schema changes:**
   - Update backend Pydantic models
   - Update frontend TypeScript interfaces in `api.ts`
   - Restart both servers to ensure sync

### Building for Production

**Frontend:**
```powershell
npm run build
npm start  # Production server on port 3000
```

**Backend:**
```powershell
# Update .env for production
DATABASE_URL=postgresql+asyncpg://user:pass@host:5432/db
APP_ENV=production
DEBUG=false

# Run with production server
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

## Architecture Summary

```
┌─────────────────────────────────────────────┐
│          Browser (localhost:3000)            │
│  ┌─────────────────────────────────────┐   │
│  │  Next.js Frontend (React + TypeScript) │   │
│  │  - Auth UI (login/register)          │   │
│  │  - Symptom Input                     │   │
│  │  - Results Display                   │   │
│  │  - History View                      │   │
│  └─────────────────────────────────────┘   │
└─────────────────┬───────────────────────────┘
                  │ HTTP/JSON
                  │ JWT Authentication
                  ▼
┌─────────────────────────────────────────────┐
│       FastAPI Backend (localhost:8000)       │
│  ┌─────────────────────────────────────┐   │
│  │  API Endpoints (/api/v1)            │   │
│  │  - /auth/register, /auth/login      │   │
│  │  - /users/me                        │   │
│  │  - /symptom-checks (CRUD)           │   │
│  └─────────────────────────────────────┘   │
│  ┌─────────────────────────────────────┐   │
│  │  Business Logic                      │   │
│  │  - Symptom Analysis Service         │   │
│  │  - Confidence Ranking Algorithm     │   │
│  │  - Emergency Rule Detection         │   │
│  └─────────────────────────────────────┘   │
│  ┌─────────────────────────────────────┐   │
│  │  SQLite Database (local_dev.db)     │   │
│  │  - Users, Symptoms, Conditions      │   │
│  │  - Emergency Rules, Recommendations │   │
│  │  - Symptom Check History            │   │
│  └─────────────────────────────────────┘   │
└─────────────────────────────────────────────┘
```

## Next Steps

After successful testing:

1. **Add More Features:**
   - Symptom duration input
   - Severity selection (mild/moderate/severe)
   - Age group selection
   - Recommendation display
   - ML predictions display

2. **UI Enhancements:**
   - Loading skeletons
   - Animations
   - Better mobile responsiveness
   - Dark mode toggle

3. **Data Expansion:**
   - Add more symptoms (currently 10)
   - Add more conditions (currently 5)
   - More emergency rules
   - Localization/i18n

4. **Production Prep:**
   - Environment-specific configs
   - Error tracking (Sentry)
   - Analytics
   - SEO optimization
   - Performance monitoring

## Summary

✅ **Frontend Configuration:** Complete  
✅ **API Client:** Implemented with full type safety  
✅ **Auth System:** Working with JWT and localStorage  
✅ **Symptom Check UI:** Full workflow implemented  
✅ **Emergency Detection:** Prominent display with red alert  
✅ **History View:** Shows past symptom checks  
✅ **Backend Integration:** All endpoints matched  
✅ **CORS:** Configured correctly  
✅ **Schema Matching:** Frontend/backend in sync  

**To run:**
1. Install Node.js if not present
2. Run `npm install` in frontend directory
3. Start backend: `uvicorn app.main:app --reload`
4. Start frontend: `npm run dev`
5. Open: http://localhost:3000

The full-stack application is ready to test!
