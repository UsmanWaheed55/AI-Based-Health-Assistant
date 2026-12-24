# Quick Start - Testing View History Fix

## 🚀 Start the Application

### Terminal 1: Backend
```bash
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Expected Output:**
```
INFO: Application startup complete
```

### Terminal 2: Frontend
```bash
cd frontend
npm run dev
```

**Expected Output:**
```
ready - started server on 0.0.0.0:3000
```

## 🧪 Test the View History Feature

### Step 1: Access the Application
1. Open browser: **http://localhost:3000**
2. You should see the login/register page

### Step 2: Create/Login User
**Option A - Register New User:**
- Click "Register" tab
- Email: `test@example.com`
- Password: `TestPassword123!`
- Full Name: `Test User`
- Click "Register"

**Option B - Login Existing User:**
- Click "Login" tab
- Enter your credentials
- Click "Login"

### Step 3: Create Symptom Checks
1. After login, you'll see the symptom checker dashboard
2. **First Check:**
   - Type "fever" → Click "Add"
   - Type "cough" → Click "Add"
   - Type "headache" → Click "Add"
   - Click "Analyze Symptoms"
   - Wait for results (you'll see possible conditions)

3. **Second Check:**
   - Type "nausea" → Click "Add"
   - Type "vomiting" → Click "Add"
   - Click "Analyze Symptoms"
   - Wait for results

4. **Third Check (Optional):**
   - Add more symptoms and analyze

### Step 4: Test View History Button ✨
1. Click the **"View History"** button in the header (next to Logout)
2. **Expected Results:**
   - Button shows "Loading..." briefly
   - History view opens
   - You see all your symptom checks listed (most recent first)
   - Each check shows:
     - ✅ Check number (Check #1, #2, etc.)
     - ✅ Date and time
     - ✅ Symptoms as colored pills
     - ✅ Top predicted condition
     - ✅ Medical disclaimer at bottom
   - Click "← Back" button returns to main dashboard

## ✅ Verification Checklist

### Before Creating Checks
- [ ] "View History" button is visible and enabled
- [ ] Clicking it shows "No symptom checks yet" message
- [ ] "Back" button closes the history view

### After Creating Checks
- [ ] "View History" button shows "Loading..." when clicked
- [ ] History view displays all created checks
- [ ] Most recent check is at the top
- [ ] Each check shows:
  - [ ] Sequential numbering (Check #3, #2, #1)
  - [ ] Formatted date/time (e.g., "Dec 24, 2026, 04:51 PM")
  - [ ] All symptoms as blue pills
  - [ ] Top condition name
  - [ ] Medical disclaimer
- [ ] Emergency checks (if any) show red "🚨 Emergency" badge
- [ ] "← Back" button returns to symptom checker

### Error Scenarios
- [ ] If network fails: Red error message shown
- [ ] Button disabled while loading
- [ ] Can't click button multiple times rapidly

## 🐛 Troubleshooting

### Backend Issues

**Problem:** Backend won't start
```bash
# Check if port 8000 is in use
netstat -ano | findstr :8000

# If blocked, kill the process or use different port
uvicorn app.main:app --reload --port 8001
```

**Problem:** Database errors
```bash
# Check if local_dev.db exists
cd backend
dir *.db

# If missing, the app will create it on first request
```

### Frontend Issues

**Problem:** Frontend won't start
```bash
# Reinstall dependencies
cd frontend
npm install

# Clear cache and restart
rm -rf .next
npm run dev
```

**Problem:** "View History" button does nothing
1. Open Browser DevTools (F12)
2. Go to Console tab
3. Click "View History"
4. Look for errors:
   - **401 Unauthorized**: Token expired, login again
   - **Network Error**: Backend not running
   - **CORS Error**: Backend CORS not configured (should be fixed)

### API Issues

**Problem:** Empty history despite creating checks
1. Check backend logs for errors
2. Verify predictions are being stored:
   ```bash
   # In backend directory
   python -c "import sqlite3; conn=sqlite3.connect('local_dev.db'); c=conn.cursor(); c.execute('SELECT COUNT(*) FROM predictions'); print(f'Predictions: {c.fetchone()[0]}'); conn.close()"
   ```

## 📊 Sample Data

If you want to test with sample data:

```python
# backend/create_sample_data.py
import requests

API_BASE = "http://localhost:8000/api/v1"

# Register user
resp = requests.post(f"{API_BASE}/auth/register", json={
    "email": "demo@example.com",
    "password": "Demo12345!",
    "full_name": "Demo User"
})
print(f"Register: {resp.status_code}")

# Login
resp = requests.post(f"{API_BASE}/auth/login", json={
    "email": "demo@example.com",
    "password": "Demo12345!"
})
token = resp.json()["access_token"]
headers = {"Authorization": f"Bearer {token}"}

# Create checks
checks = [
    ["fever", "cough", "fatigue"],
    ["headache", "sore throat"],
    ["nausea", "vomiting", "diarrhea"],
]

for symptoms in checks:
    resp = requests.post(
        f"{API_BASE}/symptom-checks",
        json={"symptoms": symptoms},
        headers=headers
    )
    print(f"Check created: {resp.status_code}")

print("✓ Sample data created!")
```

## 🎯 Key Features to Test

1. **Empty State**
   - View history with no checks → See friendly empty message

2. **Single Check**
   - Create one check → View history → See it displayed

3. **Multiple Checks**
   - Create 3-5 checks → View history → See all in reverse chronological order

4. **Detailed Information**
   - Each check shows symptoms, conditions, and metadata
   - Top condition displayed prominently

5. **Navigation**
   - "View History" opens the view
   - "← Back" returns to symptom checker
   - Can switch between views multiple times

6. **Loading States**
   - Button shows "Loading..." during API call
   - Button disabled to prevent double-clicks

7. **Error Handling**
   - Network errors display red message
   - Authentication errors redirect to login

## 📱 Mobile Testing (Optional)

1. Open http://localhost:3000 on mobile browser
2. Test all features work on smaller screens
3. Verify buttons are tappable
4. Check scroll behavior in history list

## 🔍 Backend API Testing (Optional)

Test the endpoint directly:

```bash
# Get auth token first
TOKEN=$(curl -s -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"TestPassword123!"}' \
  | jq -r '.access_token')

# Get history
curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:8000/api/v1/symptom-checks \
  | jq '.'
```

**Expected Response:**
```json
[
  {
    "id": "uuid",
    "user_id": "uuid",
    "reported_symptoms": ["fever", "cough"],
    "is_emergency": false,
    "emergency_alert": null,
    "possible_conditions": [
      {
        "condition_id": "uuid",
        "condition_name": "Common Cold",
        "common_name": "Cold",
        "confidence_score": 0.85,
        "severity": "low",
        "matched_symptoms": []
      }
    ],
    "medical_disclaimer": "Historical record...",
    "created_at": "2026-12-24T16:51:32.827584"
  }
]
```

## ✨ Success Criteria

The fix is working correctly when:

✅ "View History" button is clickable and responsive
✅ History view opens and displays symptom checks
✅ Each check shows symptoms and predicted conditions  
✅ Checks are ordered newest → oldest
✅ "Back" button returns to main view
✅ Loading states work correctly
✅ Error messages display when appropriate
✅ Empty state shows helpful message

## 📝 Notes

- History data is stored in SQLite database (`local_dev.db`)
- Predictions are eagerly loaded from database (not recalculated)
- Medical disclaimer reminds users this is historical data
- Emergency flag preserved but not recalculated for history
- Confidence scores from original analysis are displayed

## 🎉 Expected User Experience

1. User performs symptom checks throughout the day
2. Later, user clicks "View History" to review past checks
3. User sees chronological list of all their symptom checks
4. User can review what symptoms they reported and what conditions were suggested
5. User clicks "Back" to perform another check

---

**Last Updated:** December 24, 2026
**Status:** ✅ Ready for Testing
