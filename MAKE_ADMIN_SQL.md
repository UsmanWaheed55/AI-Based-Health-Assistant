# Make Your Account Admin - SQL Query

## 🔐 Run This in Neon PostgreSQL Console

```sql
-- Replace 'your-email@example.com' with your actual registered email
UPDATE users 
SET role = 'admin' 
WHERE email = 'your-email@example.com';
```

## ✅ Verify It Worked

```sql
SELECT id, email, full_name, role, created_at 
FROM users 
WHERE email = 'your-email@example.com';
```

**Expected Output:**
```
role
-----
admin
```

## 🚀 After Running the Query

1. **Logout** from the app (clear your session)
2. **Login again** with your email/password
3. Look for the **🛡️ Admin** button in the navbar
4. Click it to access the admin dashboard at `/admin`

---

## 📝 Examples

### Single User
```sql
-- Make john@example.com an admin
UPDATE users SET role = 'admin' WHERE email = 'john@example.com';
```

### Multiple Users (if needed)
```sql
-- Make multiple accounts admin
UPDATE users SET role = 'admin' 
WHERE email IN ('user1@example.com', 'user2@example.com');
```

### Revoke Admin (downgrade to user)
```sql
UPDATE users SET role = 'user' WHERE email = 'old-admin@example.com';
```

---

## 🔍 Check All Admins

```sql
SELECT id, email, full_name, role, created_at 
FROM users 
WHERE role = 'admin'
ORDER BY created_at DESC;
```

---

## ⚠️ Important Notes

1. **Restart Not Required**: Changes take effect immediately
2. **Re-login Required**: You must logout and login again to get new JWT token with admin role
3. **Password Unchanged**: This only changes the role, not your password
4. **Case Sensitive**: Email must match exactly (lowercase/uppercase)

---

## 🎯 Access After Becoming Admin

**Admin Dashboard URL**: `https://your-domain.com/admin`

**Available Features**:
- View all registered users
- See total symptom checks count
- Monitor emergency alerts
- Track recent activity
- View user statistics

**Protected**: Only accounts with `role = 'admin'` can access
