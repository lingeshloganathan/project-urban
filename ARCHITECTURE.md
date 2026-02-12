# Urban Company Backend - Project Architecture

## 📁 Project Structure

```
project-urban/
├── apps/
│   ├── accounts/        # User, Professional, OTP models
│   ├── bookings/        # Booking, BookingAssignment models
│   ├── core/            # Permissions, utils, exceptions
│   ├── notifications/   # Notification, DeviceToken models
│   ├── payments/        # Payment, Refund + Razorpay integration
│   ├── reviews/         # Review model
│   └── services/        # Category, Service models
├── config/
│   ├── settings/        # base.py, dev.py, prod.py
│   ├── urls.py          # Main URL router
│   └── celery.py        # Celery configuration
├── .env                 # Environment variables
├── manage.py
├── requirements.txt
└── postman_collection.json
```

---

## 🔐 User Roles & Permissions

| Role | Description | Example Actions |
|------|-------------|-----------------|
| `user` | Regular customer | Book services, leave reviews |
| `professional` | Service provider | Accept/complete jobs, view earnings |
| `admin` | System administrator | Manage users, categories, services |

---

## 📊 Database Schema

### User Model (`accounts.User`)
| Field | Type | Description |
|-------|------|-------------|
| `id` | AutoField | Primary key |
| `phone` | CharField(17) | Unique, primary auth identifier |
| `role` | CharField(20) | `user` / `professional` / `admin` |
| `full_name` | CharField(255) | Display name |
| `email` | EmailField | Optional |
| `is_phone_verified` | Boolean | OTP verification status |
| `is_active` | Boolean | Account active status |
| `firebase_uid` | CharField | Firebase Auth integration |

---

### Professional Model (`accounts.Professional`)
| Field | Type | Description |
|-------|------|-------------|
| `id` | AutoField | Primary key |
| `user` | OneToOne → User | Linked user account |
| `is_verified` | Boolean | Admin verification status |
| `skills` | ManyToMany → Service | Services offered |
| `latitude/longitude` | Decimal | GPS location |
| `is_available` | Boolean | Currently accepting jobs |
| `average_rating` | Decimal(3,2) | Calculated rating (1-5) |
| `total_jobs_completed` | Integer | Completed jobs count |
| `experience_years` | Integer | Years of experience |

---

### OTP Model (`accounts.OTP`)
| Field | Type | Description |
|-------|------|-------------|
| `phone` | CharField | Phone number |
| `otp` | CharField(6) | 6-digit OTP code |
| `expires_at` | DateTime | OTP expiration time |
| `is_used` | Boolean | Already verified |

---

### Category Model (`services.Category`)
| Field | Type | Description |
|-------|------|-------------|
| `id` | AutoField | Primary key |
| `name` | CharField(100) | Category name (e.g., Plumbing) |
| `slug` | SlugField | URL-friendly name |
| `icon/image` | ImageField | Category media |
| `is_active` | Boolean | Visibility status |
| `is_featured` | Boolean | Featured on homepage |

---

### Service Model (`services.Service`)
| Field | Type | Description |
|-------|------|-------------|
| `id` | AutoField | Primary key |
| `category` | ForeignKey → Category | Parent category |
| `name` | CharField(100) | Service name (e.g., Tap Repair) |
| `price` | Decimal(8,2) | Base price |
| `discounted_price` | Decimal | Optional sale price |
| `duration_minutes` | Integer | Estimated duration |
| `inclusions` | JSONField | What's included |
| `exclusions` | JSONField | What's not included |

---

### Booking Model (`bookings.Booking`)
| Field | Type | Description |
|-------|------|-------------|
| `booking_id` | CharField(30) | Unique ID (BK20260203...) |
| `user` | ForeignKey → User | Customer |
| `professional` | ForeignKey → Professional | Assigned professional |
| `service` | ForeignKey → Service | Booked service |
| `status` | CharField | `pending` → `searching` → `accepted` → `in_progress` → `completed` |
| `scheduled_at` | DateTime | Appointment time |
| `address` | TextField | Service location |
| `total_amount` | Decimal | Final price |
| `completion_otp` | CharField(6) | Job completion OTP |

**Status Flow:**
```
pending → searching → accepted → in_progress → completed
              ↓           ↓            ↓
          cancelled   cancelled    cancelled
```

---

### Payment Model (`payments.Payment`)
| Field | Type | Description |
|-------|------|-------------|
| `order_id` | CharField | Unique (PAY20260203...) |
| `booking` | OneToOne → Booking | Related booking |
| `razorpay_order_id` | CharField | Razorpay order ID |
| `razorpay_payment_id` | CharField | Razorpay payment ID |
| `amount` | Decimal | Payment amount |
| `status` | CharField | `pending` / `completed` / `refunded` |
| `payment_method` | CharField | `upi` / `card` / `netbanking` |

---

### Refund Model (`payments.Refund`)
| Field | Type | Description |
|-------|------|-------------|
| `payment` | ForeignKey → Payment | Related payment |
| `razorpay_refund_id` | CharField | Razorpay refund ID |
| `amount` | Decimal | Refund amount |
| `status` | CharField | `pending` / `completed` / `failed` |
| `reason` | TextField | Refund reason |

---

### Review Model (`reviews.Review`)
| Field | Type | Description |
|-------|------|-------------|
| `booking` | OneToOne → Booking | Reviewed booking |
| `user` | ForeignKey → User | Reviewer |
| `professional` | ForeignKey → Professional | Reviewed professional |
| `rating` | Integer(1-5) | Overall rating |
| `punctuality_rating` | Integer(1-5) | Punctuality score |
| `quality_rating` | Integer(1-5) | Quality score |
| `comment` | TextField | Review text |
| `response` | TextField | Professional's response |

---

### Notification Model (`notifications.Notification`)
| Field | Type | Description |
|-------|------|-------------|
| `user` | ForeignKey → User | Recipient |
| `notification_type` | CharField | `booking_created` / `payment_success` etc. |
| `title` | CharField | Notification title |
| `message` | TextField | Notification body |
| `is_read` | Boolean | Read status |
| `push_sent` | Boolean | Push notification sent |

---

## 🔗 Entity Relationships

```mermaid
erDiagram
    User ||--o| Professional : has
    User ||--o{ Booking : creates
    User ||--o{ Review : writes
    User ||--o{ Notification : receives
    
    Professional ||--o{ Booking : accepts
    Professional }o--o{ Service : offers
    Professional ||--o{ Review : receives
    
    Category ||--o{ Service : contains
    Service ||--o{ Booking : booked
    
    Booking ||--|| Payment : has
    Booking ||--o| Review : has
    
    Payment ||--o{ Refund : has
```

---

## 🌐 API Endpoints

### Auth (`/api/v1/auth/`)
| Method | Endpoint | Permission | Description |
|--------|----------|------------|-------------|
| POST | `/register/` | Public | Register user/professional/admin |
| POST | `/login/` | Public | Login with phone/password |
| POST | `/otp/verify/` | Public | Verify OTP & get tokens |
| POST | `/token/refresh/` | Public | Refresh access token |

### Professional (`/api/v1/professional/`)
| Method | Endpoint | Permission | Description |
|--------|----------|------------|-------------|
| GET | `/me/` | Professional | Current professional profile |
| PUT | `/me/` | Professional | Update profile |
| GET | `/admin/all/` | Admin | List all professionals |
| GET | `/{id}/` | Public | Professional details |

### Bookings (`/api/v1/bookings/`)
| Method | Endpoint | Permission | Description |
|--------|----------|------------|-------------|
| POST | `/` | User | Create booking |
| GET | `/my/` | User | List user's bookings |
| GET | `/{id}/` | User/Pro | Booking details |
| POST | `/{id}/cancel/` | User/Pro | Cancel booking |
| GET | `/professional/requests/` | Professional | Pending job requests |
| POST | `/professional/accept/{id}/` | Professional | Accept job |
| POST | `/professional/start/{id}/` | Professional | Start job |
| POST | `/professional/complete/{id}/` | Professional | Complete job |

### Payments (`/api/v1/payments/`)
| Method | Endpoint | Permission | Description |
|--------|----------|------------|-------------|
| POST | `/initiate/` | User | Create Razorpay order |
| POST | `/verify/` | User | Verify payment |
| GET | `/my/` | User | List payments |
| POST | `/refunds/create/` | Admin | Create refund |
| POST | `/webhooks/razorpay/` | Public | Razorpay webhook |

### Services (`/api/v1/services/`)
| Method | Endpoint | Permission | Description |
|--------|----------|------------|-------------|
| GET | `/categories/` | Public | List categories |
| GET | `/categories/{slug}/` | Public | Category details |
| GET | `/` | Public | List services |
| GET | `/{id}/` | Public | Service details |

### Reviews (`/api/v1/reviews/`)
| Method | Endpoint | Permission | Description |
|--------|----------|------------|-------------|
| POST | `/` | User | Create review |
| GET | `/my/` | User | My reviews |
| GET | `/professional/{id}/` | Public | Professional reviews |
| POST | `/{id}/respond/` | Professional | Respond to review |

---

## 🔧 Configuration

### Environment Variables (`.env`)
```env
# Django
DJANGO_SETTINGS_MODULE=config.settings.dev
SECRET_KEY=your-secret-key
DEBUG=True

# Database
DATABASE_URL=postgres://user:pass@localhost:5432/urbansercom

# Redis (Celery)
REDIS_URL=redis://localhost:6379/0

# Razorpay
RAZORPAY_KEY_ID=rzp_test_xxx
RAZORPAY_KEY_SECRET=xxx
RAZORPAY_WEBHOOK_SECRET=xxx

# Firebase
FIREBASE_CREDENTIALS_PATH=firebase-adminsdk.json
```

---

## 🚀 Technology Stack

| Component | Technology |
|-----------|------------|
| Backend | Django 5.1 + Django REST Framework |
| Database | PostgreSQL |
| Cache/Queue | Redis + Celery |
| Auth | JWT (SimpleJWT) + Firebase |
| Payments | Razorpay |
| Push Notifications | Firebase Cloud Messaging |
