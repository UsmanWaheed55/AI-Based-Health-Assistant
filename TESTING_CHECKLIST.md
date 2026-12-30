# MediNova AI - Urdu Localization Testing Checklist

## 🎯 Quick Testing Guide

### 1. Language Toggle Test (EN ⟷ UR)

**Steps:**
1. Open the application in browser
2. Look for EN / UR toggle in top navbar
3. Click UR to switch to Urdu

**Expected Results:**
- [ ] Navbar buttons change:
  - "Check Symptoms" → "علامات کی جانچ"
  - "History" → "سابقہ ریکارڈ"
  - "Logout" → "لاگ آؤٹ"
  
- [ ] Dashboard stats change:
  - "Total Checks" → "کل جانچیں"
  - "Symptoms Logged" → "ریکارڈ شدہ علامات"
  - "Emergency Alerts" → "ایمرجنسی الرٹ"
  - "Last Check" → "آخری جانچ"

- [ ] Symptom checker section changes:
  - "Enter your symptoms..." → "اپنی علامات درج کریں..."
  - "Add Symptom" → "علامت شامل کریں"
  - "Analyze Symptoms" → "علامات کا تجزیہ کریں"
  - Quick symptom buttons show Urdu text

- [ ] Text alignment switches to RTL (right-to-left)
  - Text starts from right side
  - UI elements flip appropriately

4. Refresh the page (F5 or Ctrl+R)

**Expected:**
- [ ] Language stays on UR (doesn't reset to EN)
- [ ] All text remains in Urdu after refresh

---

### 2. City Selector Persistence Test

**Steps:**
1. Find the city dropdown in navbar (should show 📍 icon)
2. Current city should be displayed (default: Islamabad)
3. Click dropdown and select a different city (e.g., "Mianwali")
4. Note that city name updates next to 📍 icon

**Expected Results:**
- [ ] Selected city displays correctly in navbar
- [ ] Dropdown closes after selection

5. Refresh the page (F5 or Ctrl+R)

**Expected:**
- [ ] Selected city persists (should still show "Mianwali")
- [ ] Does NOT reset to Islamabad

---

### 3. Google Maps Integration Test

**Steps:**
1. Enter some symptoms (e.g., "fever", "headache", "cough")
2. Click "Analyze Symptoms" button
3. Wait for results to load
4. Scroll down to "Find Nearby Healthcare" section
5. Click on any healthcare option:
   - Emergency Hospitals (🚨)
   - Pharmacies (💊)
   - Diagnostic Labs (🔬)
   - Or recommended specialist if shown

**Expected Results:**
- [ ] Google Maps opens in new tab
- [ ] Search query includes your selected city
- [ ] Example for Mianwali: "emergency hospital in Mianwali Pakistan"
- [ ] Map shows locations in correct city

**Test Multiple Cities:**
- [ ] Change city to "Lahore" and repeat
- [ ] Change city to "Karachi" and repeat
- [ ] Verify each time Google Maps uses the new city

---

### 4. RTL Alignment Visual Check (Urdu Mode)

**Steps:**
1. Switch to Urdu (UR) mode
2. Observe the layout and text flow

**Expected Visual Behavior:**
- [ ] Main text flows from right to left
- [ ] Buttons align to right side appropriately
- [ ] Form inputs show placeholder text RTL
- [ ] Lists and bullet points align from right
- [ ] Numbers (e.g., "1122") remain LTR within RTL text
- [ ] English words (like "AI") remain readable

**Areas to Check:**
- [ ] Navbar layout
- [ ] Symptom input area
- [ ] Results cards
- [ ] Seasonal alerts
- [ ] History view
- [ ] Footer disclaimer

---

### 5. Results View Translation Test

**Steps:**
1. With language set to UR (Urdu)
2. Enter symptoms and analyze
3. Review the results section

**Expected Urdu Text:**
- [ ] "Your Reported Symptoms" → "آپ کی رپورٹ شدہ علامات"
- [ ] "Possible Conditions" → "ممکنہ بیماریاں"
- [ ] "Confidence" → "اعتماد"
- [ ] "Matched Symptoms" → "ملتی جلتی علامات"
- [ ] Triage levels:
  - "Self-Care - Monitor at Home" → "گھر پر نگرانی کریں"
  - "Schedule Doctor Visit" → "ڈاکٹر سے ملاقات کریں"
  - "Seek Medical Care Today" → "آج طبی امداد حاصل کریں"
  - "Emergency - Call Now" → "ایمرجنسی - ابھی کال کریں"

- [ ] Specialist names translate (if shown):
  - "Cardiologist" → "ماہر قلب"
  - "Pulmonologist" → "ماہر پھیپھڑے"
  - etc.

---

### 6. Emergency Alert Test (If Triggered)

**Steps:**
1. Try to trigger emergency alert with severe symptoms:
   - "severe chest pain"
   - "difficulty breathing"
   - "shortness of breath"
2. Analyze symptoms

**Expected in Urdu Mode:**
- [ ] "🚨 EMERGENCY ALERT" → "🚨 ایمرجنسی الرٹ"
- [ ] Emergency instructions show in Urdu
- [ ] Emergency number displays correctly (1122, etc.)

---

### 7. History View Translation Test

**Steps:**
1. Click "History" button in navbar
2. View previous symptom checks

**Expected in Urdu Mode:**
- [ ] "Symptom Check History" → "علامات کی جانچ کی تاریخ"
- [ ] "Back" button shows as "واپس ←" (arrow on left in Urdu)
- [ ] "Symptoms:" → "علامات:"
- [ ] "Top Result:" → "ٹاپ نتیجہ:"
- [ ] Badge texts:
  - "Emergency" → "ایمرجنسی"
  - "Completed" → "مکمل"

---

### 8. Mobile Responsive Test

**Steps:**
1. Open Chrome DevTools (F12)
2. Click device toolbar icon (or Ctrl+Shift+M)
3. Select various device sizes:
   - iPhone SE (375px)
   - iPhone 12 Pro (390px)
   - iPad (768px)

**Expected:**
- [ ] City dropdown remains visible and functional
- [ ] EN/UR toggle remains visible
- [ ] Text wraps properly in both EN and UR modes
- [ ] RTL alignment works on mobile
- [ ] All buttons remain clickable
- [ ] No horizontal scroll on small screens

---

### 9. Cross-Browser Test

**Browsers to Test:**
- [ ] Chrome/Edge (Windows)
- [ ] Firefox (Windows)
- [ ] Safari (Mac/iOS) if available
- [ ] Chrome Mobile (Android) if available

**Check:**
- [ ] localStorage works (persistence)
- [ ] RTL rendering looks correct
- [ ] Urdu fonts render properly
- [ ] All interactions work smoothly

---

### 10. Edge Cases Test

**Test A: Clear localStorage**
```javascript
// Open browser console (F12) and run:
localStorage.clear();
// Refresh page
```
**Expected:**
- [ ] Language defaults to EN
- [ ] City defaults to Islamabad
- [ ] No errors in console

**Test B: Invalid localStorage values**
```javascript
// Open browser console and run:
localStorage.setItem('language', 'invalid');
localStorage.setItem('selectedCity', 'NonExistentCity');
// Refresh page
```
**Expected:**
- [ ] Language falls back to EN
- [ ] City falls back to Islamabad or uses invalid but doesn't crash

**Test C: Rapid Toggle**
1. Click EN/UR toggle 10 times rapidly
**Expected:**
- [ ] No lag or crash
- [ ] Translations update correctly
- [ ] Final state persists on refresh

---

## ✅ Sign-Off Checklist

Before marking as complete:
- [ ] All 10 test sections passed
- [ ] No console errors observed
- [ ] City persistence works reliably
- [ ] Language persistence works reliably
- [ ] RTL alignment looks natural in Urdu
- [ ] Google Maps links include correct city
- [ ] Mobile responsive on small screens
- [ ] Tested in at least 2 browsers

---

## 🐛 Known Issues / Notes

(Document any issues found during testing here)

---

## 📸 Screenshots Recommendation

Consider taking screenshots of:
1. EN mode - Full dashboard view
2. UR mode - Full dashboard view (showing RTL)
3. Results view in Urdu
4. City selector showing Mianwali selected
5. Google Maps opening with correct city
6. Mobile view in Urdu mode

---

## 🎉 Testing Complete

**Tester Name:** ___________________  
**Date:** ___________________  
**Browser(s) Used:** ___________________  
**Device(s) Used:** ___________________  

**Overall Status:** ⬜ PASS  ⬜ FAIL  ⬜ NEEDS REVISION

**Notes:**
_______________________________________________________
_______________________________________________________
_______________________________________________________
