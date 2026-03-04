# Kakumbi Agri AI — Admin Dashboard: Complete Function Reference

## 🚀 How to Start

```bat
# Run this bat file — it does everything automatically:
START_ADMIN.bat

# What it does:
# 1. Installs all dependencies
# 2. Initialises the SQLite database + default admin user
# 3. Starts the FastAPI backend on http://localhost:8000
# 4. Starts the Streamlit dashboard on http://localhost:8503
# 5. Opens the browser automatically
```

**Default login:** `admin` / `Admin@123` — **change this immediately after first login**

---

## 🔐 Section 1 — Authentication (`/api/admin/auth/`)

| Function | How to Use in Dashboard |
|---|---|
| **Login** | Enter username + password on the login page and click **Login** |
| **Logout** | Click **🚪 Logout** in the sidebar |
| **Change Password** | Go to **⚙️ Settings → Change Password** |
| **Enable 2FA** | Go to **⚙️ Settings → Two-Factor Authentication → Enable 2FA** |
| **Disable 2FA** | Go to **⚙️ Settings → Two-Factor Authentication → Disable 2FA** |
| **View My Profile** | Go to **⚙️ Settings** — shows username, email, role |
| **Refresh Token** | Handled automatically in the background |

### API Endpoints (for direct use / curl)

```bash
# Login
POST /api/admin/auth/login
Body: { "username": "admin", "password": "Admin@123" }
Returns: { "access_token": "...", "refresh_token": "...", "admin": {...} }

# Get my profile / validate token
GET /api/admin/auth/me
Header: Authorization: Bearer <token>

# Change password
POST /api/admin/auth/change-password
Body: { "current_password": "old", "new_password": "new" }

# Enable 2FA (returns QR code)
POST /api/admin/auth/2fa/enable
Body: { "password": "your_password" }

# Verify 2FA setup
POST /api/admin/auth/2fa/verify
Body: { "totp_code": "123456" }

# Disable 2FA
POST /api/admin/auth/2fa/disable
Body: { "totp_code": "123456" }

# Logout
POST /api/admin/auth/logout

# Refresh token
POST /api/admin/auth/refresh
Body: { "refresh_token": "..." }
```

### 2FA Setup Steps
1. Settings → Enable 2FA → enter your password
2. Scan the QR code with **Google Authenticator** or **Authy**
3. Enter the 6-digit code from the app to confirm
4. Done — next login will require the 6-digit code

---

## 👥 Section 2 — User Management (`/api/admin/users/`)

### 2A — App Users (Farmers)

Navigate to: **👥 Users → App Users tab**

| Function | How to Use |
|---|---|
| **List farmers** | Opens automatically — shows all registered farmers |
| **Search farmers** | Type name, phone, or email in the 🔍 search box |
| **Filter by Province** | Use the Province dropdown |
| **Filter by Status** | Use the Status dropdown (Active / Blocked / All) |
| **Block a farmer** | Expand a user → type a reason → click **Block User** |
| **Unblock a farmer** | Expand a blocked user → click **Unblock** |
| **View farmer details** | Click the expand arrow on any user row |
| **Reset password** | Via API only (see below) |

**What you see per farmer:**
- Full name, province, district
- Farm size (hectares), primary crop
- Language preference (en/bem/ny/to/lo)
- Last active date, block status + reason

```bash
# List all farmers
GET /api/admin/users/app-users

# Search + filter
GET /api/admin/users/app-users?search=John&province=Lusaka&is_blocked=false&limit=50

# View one farmer
GET /api/admin/users/app-users/{user_id}

# Block a farmer
POST /api/admin/users/app-users/{user_id}/block
Body: { "reason": "Spam behaviour" }

# Unblock
POST /api/admin/users/app-users/{user_id}/unblock

# Reset password
POST /api/admin/users/app-users/{user_id}/reset-password
Body: { "new_password": "TempPass123" }
```

### 2B — Admin Users

Navigate to: **👥 Users → Admin Users tab**

| Function | How to Use |
|---|---|
| **List admins** | Shows a table of all admin accounts |
| **Create new admin** | Scroll to **➕ Create New Admin** form, fill all fields, click Create |
| **Edit admin** | Via API only (see below) |
| **Delete admin** | Via API only |
| **View roles** | Shown in the admin table (role column) |

```bash
# List admins
GET /api/admin/users/admins

# Create admin
POST /api/admin/users/admins
Body: {
  "username": "john_mod",
  "email": "john@kakumbi.ai",
  "password": "Secure@123",
  "full_name": "John Banda",
  "role_id": 2
}

# Update admin
PUT /api/admin/users/admins/{admin_id}
Body: { "full_name": "John M. Banda", "is_active": true }

# Delete admin (cannot delete yourself)
DELETE /api/admin/users/admins/{admin_id}

# List all roles
GET /api/admin/users/roles

# List all permissions
GET /api/admin/users/permissions
```

### 2C — Roles & Permissions

| Role | What It Can Do |
|---|---|
| **super_admin** | Everything — all permissions |
| **content_manager** | Manage treatment plans and market prices |
| **moderator** | Manage farmers, send notifications, view analytics |
| **viewer** | Read-only access to all sections |

**Permissions list:**

| Permission | Controls |
|---|---|
| `view_users` | See farmer list |
| `manage_users` | Block/unblock/reset farmers |
| `view_admins` | See admin list |
| `manage_admins` | Create/edit/delete admins |
| `view_content` | See treatment plans |
| `manage_content` | Create/edit/delete treatment plans |
| `verify_content` | Mark content as verified |
| `view_market` | See market prices |
| `manage_market` | Add/edit/delete prices |
| `verify_market` | Mark prices as verified |
| `view_notifications` | See notifications |
| `manage_notifications` | Create/edit/delete/activate notifications |
| `view_analytics` | See dashboard stats and charts |
| `view_audit_logs` | See security audit logs |
| `export_data` | Download CSV exports |
| `system_settings` | Modify system settings |

---

## 📝 Section 3 — Content Management (`/api/admin/content/`)

Navigate to: **📝 Content**

### Treatment Plans

Treatment plans are the farming advice cards shown to farmers (e.g., "Fall Armyworm in Maize → how to treat it").

| Function | How to Use |
|---|---|
| **View all plans** | Opens automatically in Content tab |
| **Search plans** | Type in 🔍 search box (searches crop, disease, symptoms) |
| **Filter by crop** | Use the Crop dropdown |
| **Filter by verification** | Use Verification dropdown (Verified/Unverified/All) |
| **Create new plan** | Scroll to **➕ Add New Treatment Plan** form |
| **Verify a plan** | Expand any plan → click **✅ Verify** |
| **Delete a plan** | Expand any plan → click **🗑️ Delete** |
| **Edit a plan** | Via API only (see below) |

**When creating a treatment plan, fill in:**
- **Crop** — e.g. Maize, Cassava, Groundnuts
- **Disease/Issue Name** — e.g. "Fall Armyworm"
- **Severity** — low / medium / high / critical
- **Symptoms** — what the farmer would see
- **Treatment (English)** — the advice text
- **Prevention Tips** — optional

```bash
# List plans
GET /api/admin/content/treatment-plans
GET /api/admin/content/treatment-plans?crop=Maize&is_verified=false&search=armyworm

# Get one plan
GET /api/admin/content/treatment-plans/{plan_id}

# Create plan
POST /api/admin/content/treatment-plans
Body: {
  "crop": "Maize",
  "disease_or_issue": "Fall Armyworm",
  "symptoms": "Holes in leaves, frass in whorl",
  "treatment_en": "Apply emamectin benzoate spray...",
  "treatment_bem": "Bemba translation here",
  "treatment_ny": "Nyanja translation here",
  "treatment_to": "Tonga translation here",
  "treatment_lo": "Lozi translation here",
  "prevention_tips": "Monitor fields weekly...",
  "severity_level": "high"
}

# Update plan (partial update allowed)
PUT /api/admin/content/treatment-plans/{plan_id}
Body: { "treatment_bem": "Updated Bemba text" }

# Verify plan
POST /api/admin/content/treatment-plans/{plan_id}/verify

# Delete plan
DELETE /api/admin/content/treatment-plans/{plan_id}
```

### Translation Status

Navigate to: **📝 Content → Translation Status tab**

| Function | How to Use |
|---|---|
| **See completion %** | Shown as metrics at top of tab |
| **See missing per language** | Bar chart showing missing counts per language |
| **Get plans needing translation** | Via API only |

```bash
# Get overview
GET /api/admin/content/translation-status

# Get plans missing Bemba translations
GET /api/admin/content/needs-translation?language=bem

# Languages: bem = Bemba, ny = Nyanja, to = Tonga, lo = Lozi

# Get crops summary
GET /api/admin/content/crops
```

---

## 📈 Section 4 — Market Price Management (`/api/admin/market/`)

Navigate to: **📈 Market Prices**

| Function | How to Use |
|---|---|
| **View prices** | Opens in Price Entries tab — filterable by commodity, province, days |
| **Add single price** | Go to **Add Prices tab** → fill form → click **Add Price** |
| **Import from CSV** | Via API only (see below) |
| **Verify a price** | Via API only |
| **Edit a price** | Via API only |
| **Delete a price** | Via API only |
| **Bulk add prices** | Via API only |

**CSV import format** (columns required):
```
commodity,market_name,province,price_per_kg,price_per_50kg,price_date
Maize,Soweto Market,Lusaka,4.50,225.00,2026-02-20
Groundnuts,Chisokone,Copperbelt,12.00,600.00,2026-02-20
```

```bash
# List prices
GET /api/admin/market/prices
GET /api/admin/market/prices?commodity=Maize&province=Lusaka&days=30

# Get one price
GET /api/admin/market/prices/{price_id}

# Add single price
POST /api/admin/market/prices
Body: {
  "commodity": "Maize",
  "market_name": "Soweto Market",
  "province": "Lusaka",
  "price_per_kg": 4.50,
  "price_per_50kg": 225.00,
  "price_date": "2026-02-20T00:00:00"
}

# Bulk add prices
POST /api/admin/market/prices/bulk
Body: { "prices": [ {...}, {...} ] }

# Update price
PUT /api/admin/market/prices/{price_id}
Body: { "price_per_kg": 4.75, "is_verified": true }

# Verify price
POST /api/admin/market/prices/{price_id}/verify

# Delete price
DELETE /api/admin/market/prices/{price_id}

# Import from CSV file
POST /api/admin/market/import-csv
(multipart/form-data with file field)

# List commodities with counts
GET /api/admin/market/commodities
```

---

## 📢 Section 5 — Notifications (`/api/admin/notifications/`)

Navigate to: **📢 Notifications**

| Function | How to Use |
|---|---|
| **View all notifications** | Shows in Active Notifications tab with status icons |
| **Create notification** | Go to **Create New tab** → fill form → click **Send Notification** |
| **Activate notification** | Expand a notification → click **🟢 Activate** |
| **Deactivate notification** | Expand a notification → click **🔴 Deactivate** |
| **Delete notification** | Expand a notification → click **🗑️ Delete** |

**Notification Types:**
| Type | When to Use |
|---|---|
| `alert` | Urgent warnings — pest outbreaks, floods |
| `advice` | General farming tips |
| `market_update` | Price changes at markets |
| `weather` | Rain forecasts, drought warnings |
| `program` | Government scheme announcements |

**Priority Levels:**
| Priority | Meaning |
|---|---|
| `low` | Informational, not time-sensitive |
| `normal` | Standard update |
| `high` | Important — farmers should read soon |
| `urgent` | Immediate attention needed — shown first |

**Targeting:** Leave provinces/crops empty to send to **all farmers**. Select specific ones to target e.g. only Lusaka maize farmers.

```bash
# List notifications
GET /api/admin/notifications/
GET /api/admin/notifications/?include_expired=true&priority=urgent

# Create notification
POST /api/admin/notifications/
Body: {
  "title": "Fall Armyworm Alert",
  "message": "Fall armyworm detected in Eastern Province...",
  "message_bem": "Bemba version...",
  "message_ny": "Nyanja version...",
  "message_to": "Tonga version...",
  "message_lo": "Lozi version...",
  "notification_type": "alert",
  "priority": "urgent",
  "target_provinces": ["Eastern", "Central"],
  "target_crops": ["Maize"],
  "expires_at": "2026-03-01T00:00:00"
}

# Activate / Deactivate
POST /api/admin/notifications/{id}/activate
POST /api/admin/notifications/{id}/deactivate

# Update
PUT /api/admin/notifications/{id}
Body: { "priority": "high", "message": "Updated message" }

# Delete
DELETE /api/admin/notifications/{id}

# Public endpoint (no auth needed) — what farmers see
GET /api/admin/notifications/active?province=Lusaka&crop=Maize&language=ny

# Stats
GET /api/admin/notifications/stats/overview
```

---

## 📊 Section 6 — Analytics & Reports (`/api/admin/analytics/`)

Navigate to: **📊 Reports**

### Dashboard Stats (also on 📊 Dashboard page)

| Metric | What It Shows |
|---|---|
| Total Users | All registered farmers |
| Active (24h) | Farmers who used the app in last 24 hours |
| Queries Today | API calls made today |
| Provinces | How many provinces have registered farmers |

```bash
GET /api/admin/analytics/dashboard
```

### Charts & Tables

| Chart | Where | Endpoint |
|---|---|---|
| Feature usage bar chart | Dashboard | `/api/admin/analytics/feature-usage?days=30` |
| Usage by province table | Dashboard | `/api/admin/analytics/by-province?days=30` |
| Usage by language table | Dashboard | `/api/admin/analytics/by-language?days=30` |
| Daily usage line chart | Reports | `/api/admin/analytics/usage-over-time?days=30` |
| New user registrations | Reports | `/api/admin/analytics/new-users-over-time?days=30` |

All `?days=` parameters accept 1–365.

### Audit Logs

Navigate to: **📊 Reports → Audit Logs tab**

Shows every admin action: logins, blocks, content changes, etc.

| Filter | How to Use |
|---|---|
| Days | Number input — how far back to look |
| Action filter | Text field — e.g. type `login` or `blocked` |
| Target type | Dropdown — admin / app_user / treatment_plan / etc. |

```bash
GET /api/admin/analytics/audit-logs
GET /api/admin/analytics/audit-logs?days=7&action=login&target_type=admin
```

### CSV Exports

Navigate to: **📊 Reports → Analytics tab → Export Data section**

| Export | Button | Endpoint |
|---|---|---|
| All farmers | 📥 Export Users CSV | `/api/admin/analytics/export/users` |
| Usage analytics | 📥 Export Analytics CSV | `/api/admin/analytics/export/analytics?days=30` |
| Audit logs | 📥 Export Audit Logs CSV | `/api/admin/analytics/export/audit-logs?days=30` |

---

## ⚙️ Section 7 — Settings

Navigate to: **⚙️ Settings**

| Function | How to Use |
|---|---|
| **View profile** | Shown at top — username, email, role |
| **Change password** | Fill Current Password + New Password + Confirm → click Update Password |
| **Enable 2FA** | Click Enable 2FA button → scan QR → verify code |
| **Disable 2FA** | Enter current 2FA code → click Disable 2FA |

**Password rules:** minimum 8 characters

---

## 🔒 Security Notes

| Topic | Detail |
|---|---|
| **Account lockout** | After 5 failed logins, account locks for 30 minutes |
| **Token expiry** | Access token expires after **60 minutes** |
| **Refresh token** | Expires after **7 days** |
| **Audit trail** | Every action is logged with timestamp, IP address, admin name |
| **2FA** | Uses TOTP (Google Authenticator / Authy compatible) |
| **Passwords** | Hashed with bcrypt — never stored in plain text |

---

## 🌐 All Service URLs

| Service | URL |
|---|---|
| Backend API | http://localhost:8000 |
| Admin Dashboard | http://localhost:8503 |
| API Docs (Swagger) | http://localhost:8000/docs |
| API Docs (Redoc) | http://localhost:8000/redoc |

---

## 🗂️ Quick Reference — All Endpoints

```
AUTH:
  POST   /api/admin/auth/login
  POST   /api/admin/auth/logout
  POST   /api/admin/auth/refresh
  GET    /api/admin/auth/me
  POST   /api/admin/auth/change-password
  POST   /api/admin/auth/2fa/enable
  POST   /api/admin/auth/2fa/verify
  POST   /api/admin/auth/2fa/disable

USERS:
  GET    /api/admin/users/admins
  POST   /api/admin/users/admins
  PUT    /api/admin/users/admins/{id}
  DELETE /api/admin/users/admins/{id}
  GET    /api/admin/users/roles
  GET    /api/admin/users/permissions
  GET    /api/admin/users/app-users
  GET    /api/admin/users/app-users/{id}
  POST   /api/admin/users/app-users/{id}/block
  POST   /api/admin/users/app-users/{id}/unblock
  POST   /api/admin/users/app-users/{id}/reset-password

CONTENT:
  GET    /api/admin/content/treatment-plans
  GET    /api/admin/content/treatment-plans/{id}
  POST   /api/admin/content/treatment-plans
  PUT    /api/admin/content/treatment-plans/{id}
  DELETE /api/admin/content/treatment-plans/{id}
  POST   /api/admin/content/treatment-plans/{id}/verify
  GET    /api/admin/content/translation-status
  GET    /api/admin/content/needs-translation?language=bem
  GET    /api/admin/content/crops

MARKET:
  GET    /api/admin/market/prices
  GET    /api/admin/market/prices/{id}
  POST   /api/admin/market/prices
  POST   /api/admin/market/prices/bulk
  PUT    /api/admin/market/prices/{id}
  DELETE /api/admin/market/prices/{id}
  POST   /api/admin/market/prices/{id}/verify
  POST   /api/admin/market/import-csv
  GET    /api/admin/market/commodities

NOTIFICATIONS:
  GET    /api/admin/notifications/
  GET    /api/admin/notifications/active   (public - no auth needed)
  GET    /api/admin/notifications/{id}
  POST   /api/admin/notifications/
  PUT    /api/admin/notifications/{id}
  DELETE /api/admin/notifications/{id}
  POST   /api/admin/notifications/{id}/activate
  POST   /api/admin/notifications/{id}/deactivate
  GET    /api/admin/notifications/stats/overview

ANALYTICS:
  GET    /api/admin/analytics/dashboard
  GET    /api/admin/analytics/feature-usage?days=30
  GET    /api/admin/analytics/by-province?days=30
  GET    /api/admin/analytics/by-language?days=30
  GET    /api/admin/analytics/usage-over-time?days=30
  GET    /api/admin/analytics/new-users-over-time?days=30
  GET    /api/admin/analytics/audit-logs
  GET    /api/admin/analytics/export/users
  GET    /api/admin/analytics/export/analytics?days=30
  GET    /api/admin/analytics/export/audit-logs?days=30
```

