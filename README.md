# Healthcare Backend System

A Django REST Framework backend system for managing healthcare data including patients, doctors, and their relationships.

## Features

- **User Authentication**: JWT-based authentication with registration and login
- **Patient Management**: CRUD operations for patient records with user ownership
- **Doctor Management**: CRUD operations for doctor records (global access)
- **Patient-Doctor Mapping**: Associate patients with doctors with unique constraints
- **Role-based Access**: Users can only access their own patients and related mappings
- **PostgreSQL Database**: Robust database backend
- **RESTful API**: Clean API endpoints following REST conventions

## Tech Stack

- **Django 5.2.6**: Web framework
- **Django REST Framework**: API framework
- **PostgreSQL**: Database
- **JWT Authentication**: Secure token-based authentication
- **Python 3.x**: Programming language

## Project Structure

```
healthcare_backend/
├── healthcare/                 # Main Django app
│   ├── models.py              # Database models
│   ├── serializers.py         # DRF serializers
│   ├── views.py               # API views and ViewSets
│   ├── urls.py                # URL routing
│   ├── admin.py               # Django admin configuration
│   ├── permissions.py         # Custom permissions
│   └── migrations/            # Database migrations
├── healthcare_backend/         # Project settings
│   ├── settings.py            # Django settings
│   ├── urls.py                # Main URL configuration
│   └── wsgi.py                # WSGI configuration
├── manage.py                   # Django management script
├── requirements.txt            # Python dependencies
├── env_template.txt           # Environment variables template
└── README.md                  # This file
```

## Setup Instructions

### 1. Prerequisites

- Python 3.8 or higher
- PostgreSQL database server
- Git

### 2. Environment Setup

1. **Clone or navigate to the project directory**
   ```bash
   cd "D:\Web Development\Whatabytes"
   ```

2. **Create and activate virtual environment**
   ```bash
   python -m venv venv
   venv\Scripts\activate  # On Windows
   # source venv/bin/activate  # On Linux/Mac
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

### 3. Database Setup

1. **Create PostgreSQL database**
   ```sql
   CREATE DATABASE healthcare_db;
   CREATE USER postgres WITH PASSWORD 'your_password';
   GRANT ALL PRIVILEGES ON DATABASE healthcare_db TO postgres;
   ```

2. **Create environment file**
   - Copy `env_template.txt` to `.env`
   - Update the values in `.env`:
   ```
   SECRET_KEY=your-secret-key-here-change-in-production
   DEBUG=True
   DB_NAME=healthcare_db
   DB_USER=postgres
   DB_PASSWORD=your-db-password-here
   DB_HOST=localhost
   DB_PORT=5432
   ```

### 4. Django Setup

1. **Run migrations**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

2. **Create superuser**
   ```bash
   python manage.py createsuperuser
   ```

3. **Run development server**
   ```bash
   python manage.py runserver
   ```

The API will be available at `http://127.0.0.1:8000/`

## API Endpoints

### Authentication Endpoints

| Method | Endpoint | Description | Authentication |
|--------|----------|-------------|----------------|
| POST | `/api/auth/register/` | User registration | None |
| POST | `/api/auth/login/` | User login | None |
| POST | `/api/auth/refresh/` | Refresh JWT token | None |
| GET | `/api/auth/profile/` | Get user profile | Required |
| PATCH | `/api/auth/profile/` | Update user profile | Required |

### Patient Endpoints

| Method | Endpoint | Description | Authentication |
|--------|----------|-------------|----------------|
| GET | `/api/patients/` | List user's patients | Required |
| POST | `/api/patients/` | Create new patient | Required |
| GET | `/api/patients/{id}/` | Get patient details | Required |
| PUT | `/api/patients/{id}/` | Update patient | Required |
| PATCH | `/api/patients/{id}/` | Partial update patient | Required |
| DELETE | `/api/patients/{id}/` | Delete patient | Required |

### Doctor Endpoints

| Method | Endpoint | Description | Authentication |
|--------|----------|-------------|----------------|
| GET | `/api/doctors/` | List all doctors | Required |
| POST | `/api/doctors/` | Create new doctor | Required |
| GET | `/api/doctors/{id}/` | Get doctor details | Required |
| PUT | `/api/doctors/{id}/` | Update doctor | Required |
| PATCH | `/api/doctors/{id}/` | Partial update doctor | Required |
| DELETE | `/api/doctors/{id}/` | Delete doctor | Required |

### Mapping Endpoints

| Method | Endpoint | Description | Authentication |
|--------|----------|-------------|----------------|
| GET | `/api/mappings/` | List user's patient-doctor mappings | Required |
| POST | `/api/mappings/` | Create new mapping | Required |
| GET | `/api/mappings/{id}/` | Get mapping details | Required |
| DELETE | `/api/mappings/{id}/` | Delete mapping | Required |
| GET | `/api/mappings/by_patient/?patient_id={id}` | Get doctors for a patient | Required |
| GET | `/api/mappings/by_doctor/?doctor_id={id}` | Get patients for a doctor | Required |

## API Usage Examples

### 1. User Registration

```bash
curl -X POST http://127.0.0.1:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "user@example.com",
    "email": "user@example.com",
    "password": "securepassword123",
    "password_confirm": "securepassword123",
    "first_name": "John"
  }'
```

### 2. User Login

```bash
curl -X POST http://127.0.0.1:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "user@example.com",
    "password": "securepassword123"
  }'
```

### 3. Create Patient (with JWT token)

```bash
curl -X POST http://127.0.0.1:8000/api/patients/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "name": "Jane Doe",
    "age": 30,
    "gender": "Female",
    "address": "123 Main St, City, State",
    "phone": "123-456-7890"
  }'
```

### 4. Create Doctor (with JWT token)

```bash
curl -X POST http://127.0.0.1:8000/api/doctors/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "name": "Dr. Smith",
    "specialty": "Cardiology",
    "experience_years": 10,
    "phone": "987-654-3210"
  }'
```

### 5. Create Patient-Doctor Mapping

```bash
curl -X POST http://127.0.0.1:8000/api/mappings/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "patient_id": 1,
    "doctor_id": 1
  }'
```

## Testing with Postman

1. **Import the collection**: Create a new Postman collection for the API
2. **Set up environment variables**: 
   - `base_url`: `http://127.0.0.1:8000/api`
   - `access_token`: Your JWT access token
3. **Test workflow**:
   - Register a new user
   - Login to get access token
   - Use the token in Authorization header: `Bearer {access_token}`
   - Test CRUD operations for patients, doctors, and mappings

## Key Features

### Security
- JWT-based authentication
- User ownership validation for patients
- Permission-based access control
- Environment variable configuration

### Data Validation
- Age validation (0-150)
- Phone number format validation
- Unique patient-doctor mapping constraints
- Required field validation

### Error Handling
- Comprehensive error responses
- Proper HTTP status codes
- Detailed validation messages

## Admin Interface

Access the Django admin interface at `http://127.0.0.1:8000/admin/` to:
- View and manage all patients, doctors, and mappings
- Create superuser accounts
- Monitor system data

## Production Deployment

For production deployment:

1. Set `DEBUG=False` in `.env`
2. Use a strong `SECRET_KEY`
3. Configure proper database credentials
4. Set up proper web server (nginx + gunicorn)
5. Use HTTPS
6. Set up proper logging
7. Configure static files serving

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

This project is licensed under the MIT License.
