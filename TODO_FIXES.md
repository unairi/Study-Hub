# Study Hub Fixes - TODO List

## Issues to Fix

### 1. Import Error in app.py
- [ ] Fix `from resources_data import resources_data` - the module exports `data` not `resources_data`

### 2. Missing Routes (404 errors)
- [ ] Add `/auth/callback` route (Google OAuth callback)
- [ ] Add `/homework/new` route
- [ ] Add `/activities/new` route

### 3. Error Templates Missing
- [ ] Add 500.html template (only 401 and 404 exist)
- [ ] Add error handlers in app.py

### 4. Test Routes
- [ ] Test all routes return 200 (not 500/404)
- [ ] Test logged-out redirects to login

