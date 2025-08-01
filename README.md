# Stock Price Alerting System

A comprehensive Django-based stock price monitoring and alerting system that allows users to set up custom alerts for stock price movements and receive notifications via email.

## 🚀 Features

### Core Functionality

- **Stock Data Fetching**: Real-time stock price data from Twelve Data API (with mock data fallback)
- **Alert Types**:
  - Threshold Alerts: Trigger when price goes above/below/equals target
  - Duration Alerts: Trigger when condition persists for specified time
- **Email Notifications**: Gmail SMTP integration for alert notifications
- **Scheduled Tasks**: Automated data fetching and alert checking using Celery
- **JWT Authentication**: Secure user registration and login

### API Features

- **RESTful API**: Complete REST API with pagination and filtering
- **User Management**: Registration, login, profile management
- **Alert Management**: Create, read, update, delete alerts
- **Stock Management**: Browse stocks, view price history
- **Analytics**: Alert statistics and performance metrics

### Monitoring & Administration

- **Django Admin**: Full admin interface for system management
- **Notification Logs**: Track all sent notifications
- **Alert History**: Complete history of triggered alerts
- **Data Cleanup**: Automated cleanup of old data

## 🛠️ Tech Stack

- **Backend**: Django 5.2.4 + Django REST Framework
- **Database**: SQLite (development) / PostgreSQL (production)
- **Authentication**: JWT (djangorestframework-simplejwt)
- **Task Queue**: Celery with Redis broker
- **Stock Data**: Twelve Data API
- **Email**: SMTP (Gmail)
- **Deployment**: AWS-ready configuration

## 📋 Installation & Setup

### Prerequisites

- Python 3.8+
- Redis (for Celery)
- PostgreSQL (for production)

### 1. Clone and Setup

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Environment Configuration

Create a `.env` file in the project root:

```env
# Django Settings
SECRET_KEY=your-secret-key-change-this-in-production
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1,0.0.0.0

# Database Configuration (Production)
DB_NAME=stock_alerts
DB_USER=postgres
DB_PASSWORD=your-db-password
DB_HOST=localhost
DB_PORT=5432

# Email Configuration
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password

# Stock API Configuration
TWELVE_DATA_API_KEY=your-twelve-data-api-key

# Redis Configuration
REDIS_URL=redis://localhost:6379/0

# AWS Configuration (for deployment)
AWS_ACCESS_KEY_ID=your-aws-access-key
AWS_SECRET_ACCESS_KEY=your-aws-secret-key
AWS_STORAGE_BUCKET_NAME=your-s3-bucket
AWS_S3_REGION_NAME=us-east-1
```

### 3. Database Setup

```bash
# Run migrations
python manage.py makemigrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Initialize stock data
python manage.py init_stocks --fetch-data
```

### 4. Start Services

#### Development

```bash
# Terminal 1: Django server
python manage.py runserver

# Terminal 2: Celery worker
celery -A stock_alerting_system worker --loglevel=info

# Terminal 3: Celery beat (scheduler)
celery -A stock_alerting_system beat --loglevel=info
```

#### With Redis (required for Celery)

```bash
# Start Redis server
redis-server
```

## 📚 API Documentation

### Authentication Endpoints

```
POST /api/users/register/          - User registration
POST /api/users/login/             - User login
POST /api/users/logout/            - User logout
POST /api/auth/token/              - Get JWT token
POST /api/auth/token/refresh/      - Refresh JWT token
```

### User Management

```
GET  /api/users/profile/           - Get user profile
PUT  /api/users/profile/           - Update user profile
GET  /api/users/profile/settings/  - Get user settings
PUT  /api/users/profile/settings/  - Update user settings
POST /api/users/change-password/   - Change password
GET  /api/users/stats/             - Get user statistics
```

### Stock Endpoints

```
GET  /api/stocks/                  - List all stocks
GET  /api/stocks/{symbol}/         - Get stock details
GET  /api/stocks/{symbol}/prices/  - Get stock prices
GET  /api/stocks/{symbol}/history/ - Get price history
POST /api/stocks/actions/refresh/  - Refresh stock data
GET  /api/stocks/actions/summary/  - Get stock summary
```

### Alert Endpoints

```
GET  /api/alerts/                  - List user alerts
POST /api/alerts/                  - Create new alert
GET  /api/alerts/{id}/             - Get alert details
PUT  /api/alerts/{id}/             - Update alert
DELETE /api/alerts/{id}/           - Delete alert
POST /api/alerts/{id}/pause/       - Pause/activate alert
POST /api/alerts/{id}/test/        - Send test notification
POST /api/alerts/{id}/duplicate/   - Duplicate alert
GET  /api/alerts/history/          - Get alert history
GET  /api/alerts/notifications/    - Get notification logs
GET  /api/alerts/summary/          - Get alert summary
GET  /api/alerts/analytics/        - Get alert analytics
POST /api/alerts/bulk-action/      - Bulk alert actions
```

## 🏗️ System Architecture

### Components

1. **Django API Server**: RESTful API with JWT authentication
2. **Celery Workers**: Background task processing
3. **Celery Beat**: Scheduled task management
4. **Redis**: Message broker and cache
5. **Database**: Data persistence (SQLite/PostgreSQL)
6. **External APIs**: Stock data providers

### Data Flow

1. **Stock Data**: Celery fetches stock prices every 5 minutes
2. **Alert Checking**: Celery checks alert conditions every minute
3. **Notifications**: Email alerts sent when conditions are met
4. **Cleanup**: Daily cleanup of old data

## 🔧 Configuration

### Predefined Stocks

The system monitors these stocks by default:

- AAPL (Apple Inc.)
- GOOGL (Alphabet Inc.)
- MSFT (Microsoft Corporation)
- AMZN (Amazon.com Inc.)
- TSLA (Tesla Inc.)
- META (Meta Platforms Inc.)
- NVDA (NVIDIA Corporation)
- NFLX (Netflix Inc.)
- CRM (Salesforce Inc.)
- ADBE (Adobe Inc.)

### Alert Types

1. **Threshold Alerts**: Trigger immediately when condition is met
2. **Duration Alerts**: Trigger when condition persists for specified duration

### Notification Settings

- Email notifications via SMTP (Gmail recommended)
- Test notifications available for debugging
- Notification history tracking

## 🚀 AWS Deployment

### 1. EC2 Setup

```bash
# On EC2 instance
sudo apt update
sudo apt install python3-pip python3-venv postgresql redis-server nginx

# Clone repository
git clone <your-repo-url>
cd stock_alerting_system

# Setup environment
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Environment Variables

```bash
# Set production environment variables
export DEBUG=False
export ALLOWED_HOSTS=your-domain.com,your-ec2-ip
export DATABASE_URL=postgres://user:pass@localhost/dbname
```

### 3. Database Setup

```bash
# Setup PostgreSQL
sudo -u postgres createdb stock_alerts
sudo -u postgres createuser stock_user
python manage.py migrate
python manage.py collectstatic
```

### 4. Services Setup

```bash
# Create systemd services for Django, Celery worker, and Celery beat
# See deployment/ directory for service files
```

### 5. Nginx Configuration

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location /static/ {
        alias /path/to/your/staticfiles/;
    }

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## 📊 Monitoring & Maintenance

### Health Checks

- API endpoint health: `GET /api/stocks/actions/summary/`
- Celery worker status: `celery -A stock_alerting_system inspect active`
- Database connectivity: Django admin panel

### Logs

- Django logs: Check Django's logging configuration
- Celery logs: Worker and beat process logs
- Nginx logs: `/var/log/nginx/`

### Backup

- Database: Regular PostgreSQL backups
- Media files: S3 backup if using file uploads
- Configuration: Environment variables backup

## 🧪 Testing

### API Testing

```bash
# Register user
curl -X POST http://localhost:8000/api/users/register/ \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","username":"testuser","password":"securepass123","password_confirm":"securepass123"}'

# Login
curl -X POST http://localhost:8000/api/users/login/ \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"securepass123"}'

# Create alert (with JWT token)
curl -X POST http://localhost:8000/api/alerts/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -d '{"stock":1,"alert_type":"threshold","condition_type":"above","target_price":"200.00"}'
```

## 🔒 Security

### Production Security

- JWT token expiration and refresh
- HTTPS enforcement
- CORS configuration
- Input validation and sanitization
- Rate limiting (recommended)

### Environment Security

- Secure environment variable management
- Database connection encryption
- API key protection
- Regular security updates

## 📈 Scaling Considerations

### Performance Optimization

- Database indexing on frequently queried fields
- Redis caching for API responses
- Celery task optimization
- API pagination

### Horizontal Scaling

- Multiple Django instances behind load balancer
- Separate Celery workers for different task types
- Database read replicas
- CDN for static files

## 🐛 Troubleshooting

### Common Issues

1. **Celery not processing tasks**: Check Redis connection
2. **Email notifications not sending**: Verify SMTP settings
3. **Stock data not updating**: Check API key and network connectivity
4. **Database migration errors**: Check PostgreSQL connection

### Debug Mode

Set `DEBUG=True` in `.env` for detailed error messages (development only).

## 📞 Support

For issues and questions:

1. Check the logs for error messages
2. Verify environment configuration
3. Test API endpoints individually
4. Check Celery task status

## 📄 License

This project is available for educational and personal use. Please ensure compliance with external API terms of service.

---

Built with ❤️ using Django, Celery, and modern web technologies.
