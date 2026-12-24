# How to Restart & Test After CORS Fix

## What Was Fixed
✅ Updated `backend/.env` to include all CORS origins:
```env
CORS_ORIGINS=http://localhost:3000,http://127.0.0.1:3000,http://localhost:8000,http://127.0.0.1:8000
```

## Start the Application (Both Servers)

### Terminal 1: Backend Server

```powershell
cd "E:\AI-Based Health Assistant\backend"
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Expected Output:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process [XXXXX] using WatchFiles
INFO:     Started server process [XXXXX]
INFO:     Waiting for application startup.
{"timestamp": "...", "level": "INFO", "logger": "app.main", "message": "Starting up application"}
{"timestamp": "...", "level": "INFO", "logger": "app.main", "message": "Application startup complete"}
INFO:     Application startup complete.
```

✅ **Success indicator:** "Application startup complete"

### Terminal 2: Frontend Server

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

○ Compiling / ...
✓ Compiled / in 1.2s
```

✅ **Success indicator:** "Ready in X.Xs"

## Test the Fix

### Step 1: Open Browser
Navigate to: **http://localhost:3000**

### Step 2: Register a New User

**Fill in the form:**
- Full Name: `Test User`
- Email: `test@example.com`
- Password: `TestPassword123!` (min 8 characters)

**Click:** "Register" button

### Step 3: Verify Success

**Expected Result:**
- ✅ No CORS error in console
- ✅ Automatically logged in
- ✅ See welcome message: "Welcome, Test User"
- ✅ Symptom input form visible

**Browser DevTools Check (F12):**
- Open Network tab
- Look at the "register" request
- Status should be: **201 Created**
- Response Headers should include:
  ```
  Access-Control-Allow-Origin: http://localhost:3000
  Access-Control-Allow-Credentials: true
  ```

### Step 4: Test Symptom Check

**Add symptoms:**
1. Type `runny_nose` and click "Add"
2. Type `sore_throat` and click "Add"
3. Type `cough` and click "Add"

**Click:** "Analyze Symptoms"

**Expected Result:**
- ✅ Request succeeds (no CORS error)
- ✅ Results show within 1-2 seconds
- ✅ Top condition: `common_cold` (70-80% confidence)
- ✅ Severity badge: green (low severity)
- ✅ No emergency alert

### Step 5: Test Emergency Detection

**Clear symptoms and add:**
1. `cough`
2. `chest_pain`
3. `shortness_of_breath`

**Click:** "Analyze Symptoms"

**Expected Result:**
- ✅ 🚨 Red emergency banner appears
- ✅ Alert: "Severe Chest Pain Alert"
- ✅ Action: "Seek immediate emergency medical attention"

### Step 6: View History

**Click:** "View History" button

**Expected Result:**
- ✅ Shows 2 previous symptom checks
- ✅ Timestamps displayed
- ✅ Symptoms listed

## If CORS Error Still Appears

### Check 1: Backend Restarted?
Make sure you stopped and restarted the backend server **after** updating the .env file.

```powershell
# Stop: Press Ctrl+C in backend terminal
# Start: Run the command again
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Check 2: Verify .env File
```powershell
cd backend
Get-Content .env | Select-String "CORS"
```

**Should show:**
```
CORS_ORIGINS=http://localhost:3000,http://127.0.0.1:3000,http://localhost:8000,http://127.0.0.1:8000
```

### Check 3: Clear Browser Cache
- Hard refresh: **Ctrl+F5** (Windows) or **Cmd+Shift+R** (Mac)
- Or open in **Incognito/Private window**

### Check 4: Ports Correct?
- Frontend should be on **port 3000** (check browser URL)
- Backend should be on **port 8000** (check terminal output)

### Check 5: Run CORS Test
```powershell
cd backend
python test_cors.py
```

Should show all 4 origins configured correctly.

## Success Checklist

After both servers are running and you've tested:

- ✅ Backend running on port 8000
- ✅ Frontend running on port 3000
- ✅ No CORS errors in browser console
- ✅ User registration works
- ✅ Automatic login after registration
- ✅ Symptom check creates results
- ✅ Emergency detection shows red alert
- ✅ History retrieval works
- ✅ Logout and login works

## Screenshots of Success

### No CORS Error (Browser Console - F12)
```
Network tab:
POST /api/v1/auth/register
Status: 201 Created
✓ No red CORS error messages
```

### Successful Response
```json
{
  "id": "uuid-here",
  "email": "test@example.com",
  "full_name": "Test User",
  "role": "user",
  "is_active": true,
  "is_verified": false
}
```

## Common Questions

### Q: Do I need to restart frontend too?
**A:** Not necessarily for CORS fix, but if you see old cached data, restart it:
```powershell
# In frontend terminal: Ctrl+C
npm run dev
```

### Q: Can I use different ports?
**A:** Yes, but you must update:
1. Frontend `.env.local`:
   ```env
   NEXT_PUBLIC_API_BASE_URL=http://localhost:YOUR_BACKEND_PORT/api/v1
   ```
2. Backend `.env`:
   ```env
   CORS_ORIGINS=http://localhost:YOUR_FRONTEND_PORT,...
   ```
3. Restart both servers

### Q: Why both localhost and 127.0.0.1?
**A:** Some browsers/tools use `localhost`, others use `127.0.0.1` (they both point to the same local machine). By including both, we ensure compatibility.

### Q: Is this secure for production?
**A:** No! For production:
- Use specific domain names (e.g., `https://yourdomain.com`)
- Never use `allow_origins=["*"]`
- Use HTTPS only
- Consider rate limiting and other security measures

## Quick Command Reference

```powershell
# Backend (Terminal 1)
cd backend
uvicorn app.main:app --reload

# Frontend (Terminal 2)
cd frontend
npm run dev

# Test CORS Config
cd backend
python test_cors.py

# Check .env
cd backend
Get-Content .env | Select-String "CORS"

# View Backend Logs
# Just read the terminal where backend is running

# View Frontend Logs
# Browser Console (F12) → Console tab
```

## Next Steps

After confirming everything works:

1. ✅ Create more user accounts
2. ✅ Test different symptom combinations
3. ✅ Verify history persists across logout/login
4. ✅ Test on different browsers (Chrome, Firefox, Edge)
5. ✅ Test mobile responsive design

## Support

If you're still having issues:

1. Check both terminal outputs for errors
2. Check browser console (F12) for detailed error messages
3. Verify both `.env` files are correct
4. Try in incognito/private browsing mode
5. Review `CORS_FIX.md` for detailed troubleshooting

The application should now work without any CORS errors! 🎉
