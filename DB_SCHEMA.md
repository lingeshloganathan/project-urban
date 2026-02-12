# Urban Company Backend - Database Schema & Entity Structure

## 📊 Entity Relationship Diagram

```mermaid
erDiagram
    USER ||--o| PROFESSIONAL : "1:1 (role=professional)"
    USER ||--o{ BOOKING : "creates bookings"
    USER ||--o{ REVIEW : "writes reviews"
    USER ||--o{ NOTIFICATION : "receives"
    USER ||--o{ OTP : "verifies with"
    USER ||--o{ DEVICE_TOKEN : "has devices"
    
    PROFESSIONAL }o--o{ SERVICE : "offers skills"
    PROFESSIONAL ||--o{ BOOKING : "accepts jobs"
    PROFESSIONAL ||--o{ REVIEW : "receives reviews"
    PROFESSIONAL ||--o{ BOOKING_ASSIGNMENT : "gets job requests"
    
    CATEGORY ||--o{ SERVICE : "contains"
    SERVICE ||--o{ BOOKING : "is booked"
    
    BOOKING ||--|| PAYMENT : "has payment"
    BOOKING ||--o| REVIEW : "can be reviewed"
    BOOKING ||--o{ BOOKING_ASSIGNMENT : "has assignments"
    
    PAYMENT ||--o{ REFUND : "can have refunds"
    
    USER ||--o| NOTIFICATION_PREFERENCE : "has preferences"
```

---

## 🧑‍💼 ACCOUNTS APP

### User Model
**Table:** `accounts_user`
**Purpose:** Core authentication and user identity

| Field | Type | Constraints | Usage in Program |
|-------|------|-------------|------------------|
| `id` | BigAutoField | PK | Internal reference |
| `phone` | VARCHAR(17) | UNIQUE, NOT NULL | **Login identifier** - Used for authentication instead of username |
| `password` | VARCHAR(128) | NOT NULL | Hashed password for login |
| `role` | VARCHAR(20) | DEFAULT 'user' | **Permission control** - Determines API access (`IsUser`, `IsProfessional`, `IsAdmin`) |
| `full_name` | VARCHAR(255) | BLANK OK | Display name in app, booking cards |
| `email` | VARCHAR(254) | UNIQUE, NULL OK | Optional, for email notifications |
| `profile_image` | VARCHAR(100) | NULL OK | Profile photo URL |
| `is_phone_verified` | BOOLEAN | DEFAULT FALSE | **OTP verification status** - Set TRUE after OTP verify |
| `is_active` | BOOLEAN | DEFAULT FALSE | **Account status** - Set TRUE after OTP verify, blocks login if FALSE |
| `firebase_uid` | VARCHAR(128) | UNIQUE, NULL OK | Firebase Auth integration for social login |
| `is_staff` | BOOLEAN | DEFAULT FALSE | Django admin access |
| `is_superuser` | BOOLEAN | DEFAULT FALSE | Full admin permissions |
| `created_at` | DATETIME | AUTO | User registration timestamp |
| `updated_at` | DATETIME | AUTO | Last profile update |
| `is_deleted` | BOOLEAN | DEFAULT FALSE | Soft delete flag |

**Relationships:**
- `→ Professional` (1:1) - If role='professional'
- `→ Booking` (1:N) - User creates bookings
- `→ Review` (1:N) - User writes reviews
- `→ Notification` (1:N) - User receives notifications

**Used In:**
- `RegisterView` - Creates new user
- `LoginView` - Authenticates user
- `OTPVerifyView` - Activates user after OTP
- All authenticated endpoints via JWT token

---

### Professional Model
**Table:** `accounts_professional`
**Purpose:** Extended profile for service providers

| Field | Type | Constraints | Usage in Program |
|-------|------|-------------|------------------|
| `id` | BigAutoField | PK | Internal reference |
| `user_id` | BigInt | FK → User, UNIQUE | **Links to User** - 1:1 relationship |
| `is_verified` | BOOLEAN | DEFAULT FALSE | **Admin verification** - Only verified pros can receive jobs |
| `verification_documents` | JSONB | DEFAULT {} | Stores uploaded ID/certificate paths |
| `verified_at` | DATETIME | NULL OK | Admin verification timestamp |
| `latitude` | DECIMAL(9,6) | NULL OK | **GPS location** - For finding nearby pros |
| `longitude` | DECIMAL(9,6) | NULL OK | GPS location |
| `address` | TEXT | BLANK OK | Display address |
| `city` | VARCHAR(100) | BLANK OK | City filter |
| `is_available` | BOOLEAN | DEFAULT TRUE | **Availability toggle** - Pro can go offline |
| `availability_radius_km` | INT | DEFAULT 10 | Max distance for job matching |
| `average_rating` | DECIMAL(3,2) | DEFAULT 0.00 | **Calculated field** - Updated after each review |
| `total_jobs_completed` | INT | DEFAULT 0 | Completed bookings count |
| `total_earnings` | DECIMAL(12,2) | DEFAULT 0.00 | Cumulative earnings |
| `experience_years` | INT | DEFAULT 0 | Professional experience |
| `bio` | TEXT | BLANK OK | Profile description |

**Junction Table:** `accounts_professional_skills` (M2M → Service)
| Field | Type | Description |
|-------|------|-------------|
| `professional_id` | FK → Professional | Links professional |
| `service_id` | FK → Service | Links service skill |

**Used In:**
- `CurrentProfessionalView` - Get/update own profile
- `ProfessionalDetailView` - Public profile view
- `ProfessionalJobRequestsView` - Filter available jobs
- `AcceptJobView` - Assign pro to booking
- `AdminProfessionalListView` - Admin view all pros

---

### OTP Model
**Table:** `accounts_otp`
**Purpose:** Phone verification codes

| Field | Type | Constraints | Usage in Program |
|-------|------|-------------|------------------|
| `id` | BigAutoField | PK | Internal reference |
| `phone` | VARCHAR(17) | NOT NULL | Target phone number |
| `otp` | VARCHAR(6) | NOT NULL | **6-digit code** - Randomly generated |
| `created_at` | DATETIME | AUTO | OTP creation time |
| `expires_at` | DATETIME | NOT NULL | **Validity check** - 10 min from creation |
| `is_used` | BOOLEAN | DEFAULT FALSE | **Single use** - Marked TRUE after verify |

**Used In:**
- `RegisterView` - Creates OTP after user creation
- `OTPSendView` - Resend OTP
- `OTPVerifyView` - Validates OTP, activates user

---

## 🛠️ SERVICES APP

### Category Model
**Table:** `services_category`
**Purpose:** Service type grouping

| Field | Type | Constraints | Usage in Program |
|-------|------|-------------|------------------|
| `id` | BigAutoField | PK | Internal reference |
| `name` | VARCHAR(100) | NOT NULL | Display name (e.g., "Plumbing") |
| `slug` | VARCHAR(120) | UNIQUE | **URL path** - Auto-generated from name |
| `description` | TEXT | BLANK OK | Category details |
| `icon` | VARCHAR(100) | NULL OK | Icon image path |
| `image` | VARCHAR(100) | NULL OK | Banner image path |
| `display_order` | INT | DEFAULT 0 | **Sort order** - Lower = higher priority |
| `is_active` | BOOLEAN | DEFAULT TRUE | **Visibility filter** - Hide inactive |
| `is_featured` | BOOLEAN | DEFAULT FALSE | **Homepage featured** - Show on main screen |

**Used In:**
- `CategoryListView` - Public category grid
- `CategoryDetailView` - Category page with services
- `AdminCategoryView` - Admin CRUD operations

---

### Service Model
**Table:** `services_service`
**Purpose:** Individual bookable services

| Field | Type | Constraints | Usage in Program |
|-------|------|-------------|------------------|
| `id` | BigAutoField | PK | Internal reference |
| `category_id` | BigInt | FK → Category | **Parent category** |
| `name` | VARCHAR(100) | NOT NULL | Service name (e.g., "Tap Repair") |
| `slug` | VARCHAR(120) | UNIQUE per category | URL path |
| `description` | TEXT | NOT NULL | Full description |
| `short_description` | VARCHAR(255) | BLANK OK | Card preview text |
| `price` | DECIMAL(8,2) | NOT NULL | **Base price** - INR |
| `discounted_price` | DECIMAL(8,2) | NULL OK | **Sale price** - If set, shows strikethrough |
| `duration_minutes` | INT | DEFAULT 60 | **Estimated time** - Used for scheduling |
| `image` | VARCHAR(100) | NULL OK | Service image |
| `display_order` | INT | DEFAULT 0 | Sort order |
| `is_active` | BOOLEAN | DEFAULT TRUE | Visibility filter |
| `is_featured` | BOOLEAN | DEFAULT FALSE | Featured services list |
| `inclusions` | JSONB | DEFAULT [] | **What's included** - e.g., ["Parts", "Labour"] |
| `exclusions` | JSONB | DEFAULT [] | **What's not included** |

**Used In:**
- `ServiceListView` - Public service catalog
- `ServiceDetailView` - Service page
- `BookingCreateView` - Validates service exists
- Professional `skills` - M2M relationship

---

## 📅 BOOKINGS APP

### Booking Model
**Table:** `bookings_booking`
**Purpose:** Service appointment records

| Field | Type | Constraints | Usage in Program |
|-------|------|-------------|------------------|
| `id` | BigAutoField | PK | Internal reference |
| `booking_id` | VARCHAR(30) | UNIQUE | **Display ID** - Format: BK20260203XXXXXX |
| `user_id` | BigInt | FK → User | **Customer** - Who booked |
| `professional_id` | BigInt | FK → Professional, NULL | **Assigned pro** - NULL until accepted |
| `service_id` | BigInt | FK → Service | **Booked service** |
| `status` | VARCHAR(20) | DEFAULT 'pending' | **Workflow state** - See status flow below |
| `scheduled_at` | DATETIME | NOT NULL | **Appointment time** |
| `estimated_duration_minutes` | INT | NOT NULL | Copied from service |
| `address` | TEXT | NOT NULL | **Service location** |
| `address_line2` | VARCHAR(255) | BLANK OK | Apt/floor number |
| `city` | VARCHAR(100) | NOT NULL | City name |
| `pincode` | VARCHAR(10) | NOT NULL | Postal code |
| `latitude` | DECIMAL(9,6) | NULL OK | GPS for pro navigation |
| `longitude` | DECIMAL(9,6) | NULL OK | GPS location |
| `service_price` | DECIMAL(8,2) | NOT NULL | Original service price |
| `discount_amount` | DECIMAL(8,2) | DEFAULT 0 | Applied discount |
| `total_amount` | DECIMAL(8,2) | NOT NULL | **Final price** = service_price - discount |
| `notes` | TEXT | BLANK OK | Customer instructions |
| `cancelled_at` | DATETIME | NULL OK | Cancellation timestamp |
| `cancelled_by` | VARCHAR(20) | BLANK OK | `user` / `professional` / `system` |
| `cancellation_reason` | TEXT | BLANK OK | Why cancelled |
| `started_at` | DATETIME | NULL OK | Job start timestamp |
| `completed_at` | DATETIME | NULL OK | Job completion timestamp |
| `completion_otp` | VARCHAR(6) | BLANK OK | **Verification OTP** - Customer gives to pro |

**Status Flow:**
```
┌─────────┐     ┌───────────┐     ┌──────────┐     ┌─────────────┐     ┌───────────┐
│ pending │ ──► │ searching │ ──► │ accepted │ ──► │ in_progress │ ──► │ completed │
└────┬────┘     └─────┬─────┘     └────┬─────┘     └──────┬──────┘     └───────────┘
     │                │                 │                  │
     └────────────────┴─────────────────┴──────────────────┘
                              │
                        ┌─────▼─────┐
                        │ cancelled │
                        └───────────┘
```

**Used In:**
- `BookingCreateView` - User creates booking
- `BookingListView` - User's booking history
- `ProfessionalJobRequestsView` - Pros see available jobs
- `AcceptJobView` - Pro accepts, sets professional_id
- `StartJobView` - Pro starts, sets started_at
- `CompleteJobView` - Pro completes, sets completed_at
- `CancelBookingView` - User/pro cancels

---

### BookingAssignment Model
**Table:** `bookings_bookingassignment`
**Purpose:** Track job requests to professionals

| Field | Type | Constraints | Usage in Program |
|-------|------|-------------|------------------|
| `id` | BigAutoField | PK | Internal reference |
| `booking_id` | BigInt | FK → Booking | Related booking |
| `professional_id` | BigInt | FK → Professional | Targeted professional |
| `status` | VARCHAR(20) | DEFAULT 'pending' | `pending`/`accepted`/`rejected`/`expired` |
| `distance_km` | DECIMAL(6,2) | NULL OK | Distance from pro to booking location |
| `sent_at` | DATETIME | AUTO | Request sent timestamp |
| `responded_at` | DATETIME | NULL OK | Response timestamp |
| `expires_at` | DATETIME | NOT NULL | Request expiration |

**UNIQUE:** (`booking_id`, `professional_id`) - One request per pro per booking

**Used In:**
- Job assignment notifications
- Tracking acceptance/rejection rates

---

## 💳 PAYMENTS APP

### Payment Model
**Table:** `payments_payment`
**Purpose:** Payment transaction records

| Field | Type | Constraints | Usage in Program |
|-------|------|-------------|------------------|
| `id` | BigAutoField | PK | Internal reference |
| `order_id` | VARCHAR(50) | UNIQUE | **Display ID** - Format: PAY20260203XXXXXX |
| `booking_id` | BigInt | FK → Booking, UNIQUE | **1:1 with booking** |
| `razorpay_order_id` | VARCHAR(100) | BLANK OK | Razorpay order reference |
| `razorpay_payment_id` | VARCHAR(100) | BLANK OK | **Payment reference** - Needed for refunds |
| `razorpay_signature` | VARCHAR(255) | BLANK OK | Signature verification |
| `amount` | DECIMAL(10,2) | NOT NULL | Payment amount in INR |
| `currency` | VARCHAR(3) | DEFAULT 'INR' | Currency code |
| `status` | VARCHAR(20) | DEFAULT 'pending' | `pending`/`processing`/`completed`/`failed`/`refunded` |
| `payment_method` | VARCHAR(20) | BLANK OK | `upi`/`card`/`netbanking`/`wallet` |
| `metadata` | JSONB | DEFAULT {} | Razorpay response data |
| `error_message` | TEXT | BLANK OK | Error details if failed |
| `paid_at` | DATETIME | NULL OK | Payment completion timestamp |

**Used In:**
- `InitiatePaymentView` - Creates order, returns Razorpay key
- `VerifyPaymentView` - Verifies signature, marks completed
- `razorpay_webhook` - Handles async payment callbacks
- `CreateRefundView` - Requires razorpay_payment_id

---

### Refund Model
**Table:** `payments_refund`
**Purpose:** Refund transaction tracking

| Field | Type | Constraints | Usage in Program |
|-------|------|-------------|------------------|
| `id` | BigAutoField | PK | Internal reference |
| `payment_id` | BigInt | FK → Payment | Related payment |
| `razorpay_refund_id` | VARCHAR(100) | BLANK OK | Razorpay refund reference |
| `amount` | DECIMAL(10,2) | NOT NULL | Refund amount |
| `status` | VARCHAR(20) | DEFAULT 'pending' | `pending`/`completed`/`failed` |
| `reason` | TEXT | NOT NULL | Refund reason |
| `initiated_by_id` | BigInt | FK → User, NULL | Admin who initiated |
| `notes` | TEXT | BLANK OK | Additional notes |
| `processed_at` | DATETIME | NULL OK | Refund completion timestamp |

**Used In:**
- `CreateRefundView` - Admin creates refund
- `razorpay_webhook` - Handles refund callbacks

---

## ⭐ REVIEWS APP

### Review Model
**Table:** `reviews_review`
**Purpose:** Service quality feedback

| Field | Type | Constraints | Usage in Program |
|-------|------|-------------|------------------|
| `id` | BigAutoField | PK | Internal reference |
| `booking_id` | BigInt | FK → Booking, UNIQUE | **1:1 with booking** - One review per booking |
| `user_id` | BigInt | FK → User | Reviewer (customer) |
| `professional_id` | BigInt | FK → Professional | Reviewed professional |
| `rating` | SmallInt | 1-5 | **Overall rating** - Updates pro's average |
| `punctuality_rating` | SmallInt | 1-5, NULL | Detailed: On-time? |
| `quality_rating` | SmallInt | 1-5, NULL | Detailed: Work quality? |
| `behavior_rating` | SmallInt | 1-5, NULL | Detailed: Professionalism? |
| `comment` | TEXT | BLANK OK | Review text |
| `images` | JSONB | DEFAULT [] | Review photo URLs |
| `is_approved` | BOOLEAN | DEFAULT TRUE | **Moderation flag** - Admin can hide |
| `is_hidden` | BOOLEAN | DEFAULT FALSE | User reported/hidden |
| `response` | TEXT | BLANK OK | **Pro's reply** |
| `responded_at` | DATETIME | NULL OK | Response timestamp |

**Used In:**
- `CreateReviewView` - User submits review after completion
- `ProfessionalReviewsView` - Public reviews list
- `RespondToReviewView` - Pro responds to review
- Signal: `update_professional_rating` - Recalculates average

---

## 🔔 NOTIFICATIONS APP

### Notification Model
**Table:** `notifications_notification`
**Purpose:** In-app notifications

| Field | Type | Constraints | Usage in Program |
|-------|------|-------------|------------------|
| `id` | BigAutoField | PK | Internal reference |
| `user_id` | BigInt | FK → User | Recipient |
| `notification_type` | VARCHAR(50) | NOT NULL | Type enum (see below) |
| `title` | VARCHAR(255) | NOT NULL | Notification title |
| `message` | TEXT | NOT NULL | Notification body |
| `data` | JSONB | DEFAULT {} | **Related data** - e.g., {"booking_id": "BK..."} |
| `is_read` | BOOLEAN | DEFAULT FALSE | Read status |
| `read_at` | DATETIME | NULL OK | When user read |
| `push_sent` | BOOLEAN | DEFAULT FALSE | FCM push sent? |
| `email_sent` | BOOLEAN | DEFAULT FALSE | Email sent? |
| `sms_sent` | BOOLEAN | DEFAULT FALSE | SMS sent? |

**Notification Types:**
| Type | Trigger |
|------|---------|
| `booking_created` | New booking created |
| `booking_accepted` | Pro accepted booking |
| `booking_started` | Pro started job |
| `booking_completed` | Job completed |
| `booking_cancelled` | Booking cancelled |
| `new_job_request` | Pro receives job offer |
| `payment_success` | Payment completed |
| `payment_failed` | Payment failed |
| `new_review` | Pro receives review |

**Used In:**
- `NotificationListView` - User's notifications
- `MarkNotificationReadView` - Mark as read
- Celery tasks for async sending

---

### DeviceToken Model
**Table:** `notifications_devicetoken`
**Purpose:** FCM push notification tokens

| Field | Type | Constraints | Usage in Program |
|-------|------|-------------|------------------|
| `id` | BigAutoField | PK | Internal reference |
| `user_id` | BigInt | FK → User | Token owner |
| `token` | VARCHAR(500) | UNIQUE | FCM token |
| `platform` | VARCHAR(10) | NOT NULL | `android`/`ios`/`web` |
| `is_active` | BOOLEAN | DEFAULT TRUE | Token validity |

---

### NotificationPreference Model
**Table:** `notifications_notificationpreference`
**Purpose:** User notification settings

| Field | Type | Constraints | Usage in Program |
|-------|------|-------------|------------------|
| `id` | BigAutoField | PK | Internal reference |
| `user_id` | BigInt | FK → User, UNIQUE | **1:1 with user** |
| `push_enabled` | BOOLEAN | DEFAULT TRUE | Master push toggle |
| `push_booking_updates` | BOOLEAN | DEFAULT TRUE | Booking push notifications |
| `push_promotions` | BOOLEAN | DEFAULT TRUE | Marketing push |
| `email_enabled` | BOOLEAN | DEFAULT TRUE | Master email toggle |
| `email_booking_updates` | BOOLEAN | DEFAULT TRUE | Booking emails |
| `email_promotions` | BOOLEAN | DEFAULT FALSE | Marketing emails |
| `sms_enabled` | BOOLEAN | DEFAULT TRUE | Master SMS toggle |
| `sms_booking_updates` | BOOLEAN | DEFAULT TRUE | Booking SMS |

---

## 📐 Indexes & Constraints Summary

| Table | Index/Constraint | Purpose |
|-------|------------------|---------|
| `accounts_user` | UNIQUE(phone) | Login identifier |
| `accounts_user` | UNIQUE(firebase_uid) | Firebase auth |
| `accounts_professional` | UNIQUE(user_id) | 1:1 with user |
| `bookings_booking` | UNIQUE(booking_id) | Display ID |
| `bookings_booking` | INDEX(user_id, status) | User's active bookings |
| `bookings_booking` | INDEX(professional_id, status) | Pro's active jobs |
| `payments_payment` | UNIQUE(order_id) | Payment reference |
| `payments_payment` | UNIQUE(booking_id) | 1:1 with booking |
| `reviews_review` | UNIQUE(booking_id) | 1:1 with booking |
| `services_service` | UNIQUE(category_id, slug) | URL path |

---

## 🔗 Complete Foreign Key Map

```
User (1) ───────────────────┬──────────── (N) Booking
           │                │
           │ (1:1)          └──────────── (N) Review
           ▼                               
    Professional (1) ──────┬──────────── (N) Booking (as assigned pro)
                           │
                           └──────────── (N) Review (as reviewed pro)
                           │
                           └─ (M:N) ──── Service
                                            │
                                            │
Category (1) ──────────────────────────── (N) Service

Booking (1) ───────────────────────────── (1) Payment ──── (N) Refund
       │
       └──────────────────────────────── (1) Review
```
