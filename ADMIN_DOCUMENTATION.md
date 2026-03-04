# Kakumbi Agri AI - Admin Section Documentation

## 📋 Overview

The Admin Section provides a secure dashboard for managing the Kakumbi Agri AI platform. It includes:

- **Secure Authentication** - JWT-based login with optional 2FA
- **Role-Based Access Control** - Granular permissions for different admin roles
- **User Management** - View, search, block/unblock farmers
- **Content Management** - Treatment plans, advice content, translations
- **Market Prices** - Add, edit, import market price data
- **Notifications** - Push alerts and advice to farmers
- **Analytics & Reports** - Usage statistics, export capabilities
- **Audit Logging** - Track all admin actions for security

---

## 🚀 Quick Start

### Option 1: Use the Startup Script (Recommended)
```batch
# Double-click or run:
START_ADMIN.bat
```

### Option 2: Manual Setup

```powershell
# 1. Install dependencies
pip install sqlalchemy passlib[bcrypt] python-jose[cryptography] pyotp qrcode[pil] email-validator

# 2. Initialize database
cd C:\laragon\www\kakumbi-agri-ai
python -c "from backend.init_admin_db import main; main()"

# 3. Start backend
python -m uvicorn backend.main:app --reload --port 8000

# 4. In new terminal, start admin dashboard
streamlit run admin_app.py --server.port 8503
```

### Access Points
- **Admin Dashboard:** http://localhost:8503
- **Backend API:** http://localhost:8000
- **API Documentation:** http://localhost:8000/docs

### Default Credentials
- **Username:** `admin`
- **Password:** `Admin@123`
- ⚠️ **CHANGE THIS PASSWORD IMMEDIATELY!**

---

## 🔐 Authentication System

### JWT Tokens
- Access tokens expire after 60 minutes
- Refresh tokens valid for 7 days
- All admin actions require valid token

### Account Security
- Passwords hashed with bcrypt
- Account lockout after 5 failed attempts (30 min)
- All actions logged with IP address

### Two-Factor Authentication (2FA)
1. Go to Settings → Two-Factor Authentication
2. Click "Enable 2FA"
3. Scan QR code with authenticator app (Google Authenticator, Authy, etc.)
4. Enter verification code to confirm

---

## 👥 User Roles & Permissions

### Default Roles

| Role | Description | Key Permissions |
|------|-------------|-----------------|
| `super_admin` | Full access | All permissions |
| `content_manager` | Content & market | view/manage content, market |
| `moderator` | User management | view/manage users, notifications |
| `viewer` | Read-only | View all dashboards |

### Permission Categories

- **Users:** `view_users`, `manage_users`, `view_admins`, `manage_admins`
- **Content:** `view_content`, `manage_content`, `verify_content`
- **Market:** `view_market`, `manage_market`, `verify_market`
- **Notifications:** `view_notifications`, `manage_notifications`
- **Analytics:** `view_analytics`, `view_audit_logs`, `export_data`
- **System:** `system_settings`

---

## 📁 Project Structure

```
kakumbi-agri-ai/
├── backend/
│   ├── auth/
│   │   ├── __init__.py
│   │   ├── security.py      # JWT, passwords, auth
│   │   └── two_factor.py    # TOTP 2FA
│   ├── models/
│   │   ├── __init__.py
│   │   └── admin.py         # Database models
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── admin_auth.py    # Login, 2FA endpoints
│   │   ├── admin_users.py   # User management
│   │   ├── admin_analytics.py
│   │   ├── admin_content.py
│   │   ├── admin_market.py
│   │   └── admin_notifications.py
│   ├── database.py          # SQLite configuration
│   ├── init_admin_db.py     # Database initialization
│   └── main.py              # Updated with admin routes
├── admin_app.py             # Streamlit admin dashboard
├── START_ADMIN.bat          # Admin startup script
└── ADMIN_DOCUMENTATION.md   # This file
```

---

## 🔌 API Endpoints

### Authentication (`/api/admin/auth`)
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/login` | Admin login |
| POST | `/refresh` | Refresh access token |
| GET | `/me` | Current admin profile |
| POST | `/change-password` | Change password |
| POST | `/2fa/enable` | Enable 2FA |
| POST | `/2fa/verify` | Verify 2FA setup |
| POST | `/2fa/disable` | Disable 2FA |
| POST | `/logout` | Logout |

### User Management (`/api/admin/users`)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/admins` | List admins |
| POST | `/admins` | Create admin |
| PUT | `/admins/{id}` | Update admin |
| DELETE | `/admins/{id}` | Delete admin |
| GET | `/roles` | List roles |
| GET | `/app-users` | List farmers |
| POST | `/app-users/{id}/block` | Block user |
| POST | `/app-users/{id}/unblock` | Unblock user |

### Content (`/api/admin/content`)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/treatment-plans` | List treatment plans |
| POST | `/treatment-plans` | Create plan |
| PUT | `/treatment-plans/{id}` | Update plan |
| DELETE | `/treatment-plans/{id}` | Delete plan |
| POST | `/treatment-plans/{id}/verify` | Verify plan |
| GET | `/translation-status` | Translation overview |

### Market Prices (`/api/admin/market`)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/prices` | List prices |
| POST | `/prices` | Add price |
| POST | `/prices/bulk` | Bulk add prices |
| POST | `/import-csv` | Import from CSV |
| GET | `/commodities` | List commodities |
| GET | `/price-trends` | Price trends |

### Notifications (`/api/admin/notifications`)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | List notifications |
| GET | `/active` | Active (for users) |
| POST | `/` | Create notification |
| PUT | `/{id}` | Update notification |
| DELETE | `/{id}` | Delete notification |
| POST | `/{id}/activate` | Activate |
| POST | `/{id}/deactivate` | Deactivate |

### Analytics (`/api/admin/analytics`)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/dashboard` | Dashboard stats |
| GET | `/feature-usage` | Feature usage |
| GET | `/by-province` | Province stats |
| GET | `/by-language` | Language stats |
| GET | `/usage-over-time` | Time series |
| GET | `/audit-logs` | Audit logs |
| GET | `/export/users` | Export users CSV |
| GET | `/export/analytics` | Export analytics CSV |

---

## 🗄️ Database Schema

### Tables
- `admin_users` - Admin accounts
- `admin_roles` - Role definitions
- `permissions` - Permission definitions
- `role_permissions` - Role-permission mapping
- `audit_logs` - Action audit trail
- `app_users` - Farmer accounts
- `usage_analytics` - Usage tracking
- `treatment_plans` - Disease/treatment content
- `market_price_feeds` - Market prices
- `notifications` - Push notifications

Database file: `backend/data/kakumbi_admin.db` (SQLite)

---

## 🔒 Security Considerations

### Production Deployment
1. **Change default credentials immediately**
2. **Set strong SECRET_KEY** in `backend/auth/security.py`
3. **Enable HTTPS** for all connections
4. **Restrict CORS origins** in `backend/main.py`
5. **Use PostgreSQL** instead of SQLite
6. **Enable 2FA** for all admin accounts
7. **Regular audit log review**

### Environment Variables (Recommended)
```bash
ADMIN_SECRET_KEY=your-super-secret-key-here
DATABASE_URL=postgresql://user:pass@host/db
```

---

## 🛠️ Troubleshooting

### "Module not found" errors
```powershell
pip install -r requirements.txt
```

### Database errors
```powershell
# Reinitialize database
python -c "from backend.init_admin_db import main; main()"
```

### Login fails
- Check backend is running on port 8000
- Verify credentials (default: admin / Admin@123)
- Check if account is locked (wait 30 min or reset)

### 2FA issues
- Ensure time is synced on your device
- Try regenerating 2FA secret

---

## 📞 Support

For issues or questions:
1. Check audit logs for error details
2. Review API docs at `/docs`
3. Check console output for errors

---

*Last updated: February 2026*

