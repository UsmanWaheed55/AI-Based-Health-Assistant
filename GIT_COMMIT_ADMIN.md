# Git Commit Instructions - Admin Dashboard

## 📋 Quick Summary
Secure admin dashboard with role-based access control. Admin users can view registered users, usage stats, and recent symptom check activity.

---

## 📁 Files to Commit

### Backend Files (3 new, 1 modified)
```
✅ backend/app/presentation/schemas/admin.py (NEW - 44 lines)
✅ backend/app/presentation/api/v1/admin.py (NEW - 194 lines)
✅ backend/app/presentation/api/router.py (MODIFIED - added admin router)
```

### Frontend Files (1 new, 2 modified)
```
✅ frontend/src/app/admin/page.tsx (NEW - 353 lines)
✅ frontend/src/lib/api.ts (MODIFIED - added admin API methods)
✅ frontend/src/app/page.tsx (MODIFIED - added admin nav link)
```

### Documentation Files (3 new)
```
✅ ADMIN_DASHBOARD_IMPLEMENTATION.md (Complete docs)
✅ MAKE_ADMIN_SQL.md (SQL query reference)
✅ GIT_COMMIT_ADMIN.md (This file)
```

**Total**: 7 code files, 3 documentation files

---

## 🚀 Git Commands

### Stage All Files
```powershell
# Backend
git add backend/app/presentation/schemas/admin.py
git add backend/app/presentation/api/v1/admin.py
git add backend/app/presentation/api/router.py

# Frontend
git add frontend/src/app/admin/page.tsx
git add frontend/src/lib/api.ts
git add frontend/src/app/page.tsx

# Documentation
git add ADMIN_DASHBOARD_IMPLEMENTATION.md
git add MAKE_ADMIN_SQL.md
git add GIT_COMMIT_ADMIN.md
```

### Commit
```powershell
git commit -m "feat: Add secure admin dashboard with role-based access control

Backend:
- Create admin API endpoints (/api/v1/admin/dashboard, /api/v1/admin/users)
- Add AdminUser dependency for role-based protection
- Implement dashboard stats (users, checks, emergencies)
- Add recent users endpoint with check counts
- Add recent activity endpoint with predictions
- Ensure password hashes never exposed in responses

Frontend:
- Create /admin dashboard page with stats cards and tables
- Add admin link to navbar (visible only to admin users)
- Implement access control (redirect non-admin users)
- Display registered users with status badges
- Show recent symptom checks with predictions
- Add responsive design for mobile/tablet/desktop

Security:
- JWT token verification required
- UserRole.ADMIN check on all admin endpoints
- 403 Forbidden for non-admin access attempts
- Frontend page-level redirect for non-admin users

REQUIRES: SQL query to set user role to 'admin' (see MAKE_ADMIN_SQL.md)"
```

### Push
```powershell
git push origin main
```

---

## 🔐 After Deployment: Make Yourself Admin

### Step 1: Open Neon PostgreSQL Console
Go to your Neon dashboard → Select your database → Click "SQL Editor"

### Step 2: Run This Query
```sql
UPDATE users 
SET role = 'admin' 
WHERE email = 'your-actual-email@example.com';
```

### Step 3: Verify
```sql
SELECT email, role FROM users WHERE email = 'your-actual-email@example.com';
```

Should show: `role = admin`

### Step 4: Re-login
1. Logout from the app
2. Login again with your email/password
3. Look for 🛡️ Admin button in navbar
4. Click to access dashboard at `/admin`

---

## ✅ Testing After Deployment

### Test 1: Non-Admin User
- [ ] Login as regular user
- [ ] Admin button should NOT appear in navbar
- [ ] Try accessing `/admin` directly → should redirect to home
- [ ] Try API: `GET /api/v1/admin/dashboard` → should return 403

### Test 2: Admin User (After SQL Query)
- [ ] Logout and login again
- [ ] Admin button (🛡️) should appear in navbar
- [ ] Click Admin button → should load dashboard
- [ ] Stats cards should show real data
- [ ] Recent users table should display
- [ ] Recent activity table should show checks
- [ ] "Back to App" button should return home

### Test 3: API Endpoints
```bash
# Get dashboard (replace <token> with your JWT)
curl -X GET https://your-api.com/api/v1/admin/dashboard \
  -H "Authorization: Bearer <admin-token>"

# Get all users
curl -X GET "https://your-api.com/api/v1/admin/users?limit=20" \
  -H "Authorization: Bearer <admin-token>"
```

---

## 📊 Expected Dashboard Features

### Stats Cards (Top Row)
1. **Total Users** - Shows count + new users this week
2. **Total Checks** - Shows count + checks in last 24h
3. **Emergency Alerts** - Shows count + active users (30d)

### Recent Users Table
Columns: User | Email | Role | Status | Checks | Registered
- Shows last 20 users
- Status badges: Active, Verified
- Role badges: admin (purple), user (blue)
- Click to sort (future enhancement)

### Recent Activity Table
Columns: User | Symptoms | Top Condition | Confidence | Status | Time
- Shows last 30 symptom checks
- Symptoms displayed as pills (max 3 + counter)
- Status: 🚨 Emergency (red) or ✓ Normal (green)
- Confidence shown as percentage

---

## 🐛 Troubleshooting

### "Admin button not showing"
**Solution**: 
1. Run SQL query to set role = 'admin'
2. Logout completely
3. Login again (get new JWT token)
4. Refresh page

### "403 Forbidden on /admin/dashboard"
**Solution**: Your account is not admin
```sql
-- Check your role
SELECT email, role FROM users WHERE email = 'your-email@example.com';

-- If role != 'admin', update it
UPDATE users SET role = 'admin' WHERE email = 'your-email@example.com';
```

### "Dashboard shows 0 for everything"
**Causes**:
- Database is empty (no users registered)
- Database connection issue
- Wrong database environment

**Solution**: Check backend logs for errors

### "TypeError: user is undefined"
**Solution**: Clear localStorage and login again
```javascript
// In browser console
localStorage.clear();
// Then login again
```

---

## 🎨 UI Preview

```
┌─────────────────────────────────────────────────────┐
│ 🛡️ Admin Dashboard          👤 Your Name [ADMIN]   │
│    MediNova AI                        [← Back to App]│
├─────────────────────────────────────────────────────┤
│                                                      │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐   │
│  │ 👥 Total   │  │ 📊 Total   │  │ 🚨 Emergency│   │
│  │   Users    │  │   Checks   │  │   Alerts   │   │
│  │   150      │  │   1,250    │  │   23       │   │
│  │ +12 this wk│  │ 45 in 24h  │  │ 89 active  │   │
│  └────────────┘  └────────────┘  └────────────┘   │
│                                                      │
│  Recent Users                                       │
│  ┌──────────────────────────────────────────────┐  │
│  │ User       Email         Role   Status  Checks│  │
│  │ John Doe   john@...com   user   Active  5    │  │
│  │ Jane Smith jane@...com   admin  Active  12   │  │
│  └──────────────────────────────────────────────┘  │
│                                                      │
│  Recent Activity                                    │
│  ┌──────────────────────────────────────────────┐  │
│  │ User   Symptoms      Condition   Status      │  │
│  │ John   fever,cough   Common Cold ✓ Normal    │  │
│  │ Jane   chest pain    Angina      🚨 Emergency│  │
│  └──────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────┘
```

---

## 📈 Future Enhancements (Optional)

Ideas for expanding the admin dashboard:
- [ ] User management (edit, deactivate, delete)
- [ ] Export data to CSV
- [ ] Date range filters
- [ ] Search functionality
- [ ] Charts/graphs for trends
- [ ] Email notifications
- [ ] Audit log for admin actions
- [ ] Bulk user operations
- [ ] Advanced analytics

---

## ✨ Success Checklist

Before marking complete:
- [ ] All files committed and pushed
- [ ] SQL query executed in Neon
- [ ] Admin role verified in database
- [ ] Logout and login completed
- [ ] Admin button appears in navbar
- [ ] Dashboard loads without errors
- [ ] Stats cards show real data
- [ ] Tables display correctly
- [ ] Non-admin users cannot access
- [ ] Mobile responsive layout works

---

## 📞 Support

If issues persist:
1. Check browser console for errors
2. Check backend logs for API errors
3. Verify database connection
4. Confirm SQL query executed successfully
5. Try incognito/private window
6. Clear all cookies and localStorage

---

**Ready to commit!** Run the commands above when ready. 🚀
