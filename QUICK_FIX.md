# Quick Fix: Module Not Found Error

## Problem
```
Module not found: Can't resolve '@/lib/auth-context'
```

## Root Cause
The `tsconfig.json` had `"@/*": ["./*"]` instead of `"@/*": ["./src/*"]`

## ✅ Fix Applied

Updated `frontend/tsconfig.json`:
```json
"paths": {
  "@/*": ["./src/*"]  // ✓ Fixed - points to src directory
}
```

## Verification

All files are in the correct location:
- ✓ `src/lib/api.ts`
- ✓ `src/lib/auth-context.tsx`
- ✓ `src/app/page.tsx`
- ✓ `src/app/layout.tsx`
- ✓ `.env.local`

## To Apply the Fix

### If Dev Server is Running:
1. **Stop the server** (Ctrl+C in the terminal)
2. **Restart it:**
   ```powershell
   npm run dev
   ```

### If Not Started Yet:
1. **Install dependencies (first time only):**
   ```powershell
   cd "E:\AI-Based Health Assistant\frontend"
   npm install
   ```

2. **Start dev server:**
   ```powershell
   npm run dev
   ```

The error should be gone! The page should compile successfully and show at http://localhost:3000

## Why This Works

Next.js uses TypeScript path aliases to resolve imports like `@/lib/api`. The `@` symbol is an alias defined in `tsconfig.json`:

```
@/lib/api.ts  →  ./src/lib/api.ts
```

When the path was `"./*"`, Next.js looked in the wrong directory. Now with `"./src/*"`, it correctly finds files in the `src/` folder.

## Expected Output After Fix

```
  ▲ Next.js 14.0.4
  - Local:        http://localhost:3000
  - Ready in 2.1s

○ Compiling / ...
✓ Compiled / in 1.2s
```

No more "Module not found" errors!

## Still Having Issues?

### Error: "npm is not recognized"
**Solution:** Install Node.js from https://nodejs.org/

### Error: "Port 3000 already in use"
**Solution:**
```powershell
# Kill the process
Stop-Process -Id (Get-NetTCPConnection -LocalPort 3000).OwningProcess -Force

# Or use a different port
npm run dev -- -p 3001
```

### TypeScript Errors
**Solution:**
```powershell
# Check for type errors
npm run type-check

# Install missing type definitions
npm install --save-dev @types/node @types/react @types/react-dom
```

## Test After Fix

1. Open: http://localhost:3000
2. You should see the login page
3. Register a new account
4. Test symptom checks

The frontend is now connected to your backend at http://localhost:8000! 🎉
