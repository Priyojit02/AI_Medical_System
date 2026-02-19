# Healthcare AI Platform

A comprehensive healthcare management platform powered by AI, featuring intelligent symptom checking, health insights, appointment scheduling, and medical record management.

## 🏗️ Architecture

This is a microservices-based application consisting of:

- **Backend** (Java Spring Boot 3.2) - RESTful API server
- **AI Service** (Python FastAPI) - Machine learning and AI capabilities
- **Frontend** (React 18 + TypeScript) - Modern web interface
- **PostgreSQL** - Primary database
- **Redis** - Caching and session management
- **RabbitMQ** - Message queue for async processing

## 🚀 Quick Start

### Prerequisites

- Docker & Docker Compose
- Node.js 20+ (for local frontend development)
- Java 17+ (for local backend development)
- Python 3.11+ (for local AI service development)

### Running with Docker

```bash
# Clone the repository
cd healthcare-ai-platform

# Start all services
docker-compose up -d

# View logs
docker-compose logs -f
```

The application will be available at:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8080
- AI Service: http://localhost:8000
- RabbitMQ Management: http://localhost:15672

### Local Development

#### Backend (Spring Boot)

```bash
cd backend

# Run with Maven
./mvnw spring-boot:run -Dspring-boot.run.profiles=dev
```

#### AI Service (FastAPI)

```bash
cd ai-service

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the server
uvicorn app.main:app --reload --port 8000
```

#### Frontend (React)

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm start
```

## 📁 Project Structure

```
healthcare-ai-platform/
├── backend/                  # Spring Boot Backend
│   ├── src/main/java/
│   │   └── com/healthcare/
│   │       ├── config/      # Configuration classes
│   │       ├── controller/  # REST controllers
│   │       ├── model/       # JPA entities
│   │       ├── repository/  # Data repositories
│   │       ├── service/     # Business logic
│   │       ├── security/    # JWT & Security
│   │       └── dto/         # Data transfer objects
│   └── Dockerfile
│
├── ai-service/              # Python AI Service
│   ├── app/
│   │   ├── routers/        # API endpoints
│   │   ├── services/       # ML services
│   │   ├── schemas/        # Pydantic models
│   │   └── utils/          # Utilities
│   ├── ml_models/          # Trained models
│   └── Dockerfile
│
├── frontend/                # React Frontend
│   ├── src/
│   │   ├── components/     # Reusable components
│   │   ├── pages/          # Page components
│   │   ├── services/       # API services
│   │   ├── store/          # Redux store
│   │   ├── hooks/          # Custom hooks
│   │   └── utils/          # Utilities
│   └── Dockerfile
│
└── docker-compose.yml       # Docker orchestration
```

## 🔐 Authentication

The platform uses JWT (JSON Web Tokens) for authentication:

1. Register or login to receive a JWT token
2. Include the token in the Authorization header: `Bearer <token>`
3. Tokens expire after 24 hours

### User Roles

- **PATIENT**: Access to personal health data, appointments, symptom checker
- **DOCTOR**: Patient management, appointment handling, medical records
- **ADMIN**: Full system access, user management

## 🤖 AI Features

### Symptom Checker
Analyze symptoms using ML models to get:
- Possible conditions with probability scores
- Urgency level assessment
- Personalized recommendations

### Health Insights
AI-powered analysis of health data:
- Risk factor identification
- Health trend analysis
- Personalized health recommendations

### Medical Report Analysis
NLP-powered report interpretation:
- Lab value extraction and analysis
- Finding summarization
- Abnormality detection

### Image Analysis
Medical image analysis capabilities:
- X-ray interpretation
- CT scan analysis
- Findings and recommendations

## 🛠️ API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - User login
- `GET /api/auth/me` - Get current user

### Patients
- `GET /api/patients/profile` - Get patient profile
- `PUT /api/patients/profile` - Update profile

### Appointments
- `GET /api/appointments` - List appointments
- `POST /api/appointments` - Create appointment
- `PUT /api/appointments/{id}/cancel` - Cancel appointment

### Medical Records
- `GET /api/medical-records` - List records
- `GET /api/medical-records/{id}` - Get record details

### AI Endpoints
- `POST /api/ai/symptom-check` - Symptom analysis
- `POST /api/ai/predict` - Disease prediction
- `GET /api/ai/health-insights/{patientId}` - Health insights
- `POST /api/ai/analyze-report` - Report analysis

## 🔧 Configuration

### Environment Variables

#### Backend
```
SPRING_DATASOURCE_URL=jdbc:postgresql://localhost:5432/healthcare_db
SPRING_DATASOURCE_USERNAME=healthcare_user
SPRING_DATASOURCE_PASSWORD=healthcare_password
JWT_SECRET=your-secret-key
AI_SERVICE_URL=http://localhost:8000
```

#### AI Service
```
DEBUG=false
LOG_LEVEL=INFO
REDIS_URL=redis://localhost:6379/0
```

#### Frontend
```
REACT_APP_API_URL=http://localhost:8080/api
```

## 🧪 Testing

```bash
# Backend tests
cd backend
./mvnw test

# Frontend tests
cd frontend
npm test

# AI Service tests
cd ai-service
pytest
```

## 📊 Monitoring

- **Health Checks**: All services expose `/health` endpoints
- **Actuator**: Backend exposes Spring Boot Actuator at `/actuator`
- **Logs**: Centralized logging with structured JSON format

## 🔒 Security Features

- JWT-based authentication
- Password hashing with BCrypt
- CORS configuration
- Role-based access control
- Input validation and sanitization
- SQL injection protection (JPA/Hibernate)

## 📝 License

This project is licensed under the MIT License.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Open a Pull Request

## 📞 Support

For support, please open an issue in the repository or contact the development team.
