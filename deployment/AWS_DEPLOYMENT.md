# AWS Deployment Guide

## EC2 Setup

### 1. Launch EC2 Instance

- Choose Ubuntu 22.04 LTS
- Instance type: t3.micro (free tier) or larger
- Security group: Allow HTTP (80), HTTPS (443), SSH (22)

### 2. Connect and Setup

```bash
ssh -i your-key.pem ubuntu@your-ec2-ip

# Update system
sudo apt update && sudo apt upgrade -y

# Install required packages
sudo apt install -y python3-pip python3-venv postgresql postgresql-contrib nginx redis-server git
```

### 3. Setup PostgreSQL

```bash
sudo -u postgres psql
CREATE DATABASE stock_alerts;
CREATE USER stock_user WITH PASSWORD 'your_secure_password';
ALTER ROLE stock_user SET client_encoding TO 'utf8';
ALTER ROLE stock_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE stock_user SET timezone TO 'UTC';
GRANT ALL PRIVILEGES ON DATABASE stock_alerts TO stock_user;
\q
```

### 4. Clone and Setup Application

```bash
cd /opt
sudo git clone <your-repo-url> stock_alerting_system
sudo chown -R ubuntu:ubuntu stock_alerting_system
cd stock_alerting_system

# Create virtual environment
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 5. Environment Configuration

```bash
# Create production .env file
sudo nano .env
```

Add production environment variables:

```env
SECRET_KEY=your-very-secure-secret-key-for-production
DEBUG=False
ALLOWED_HOSTS=your-domain.com,your-ec2-ip,localhost

# Database
DB_NAME=stock_alerts
DB_USER=stock_user
DB_PASSWORD=your_secure_password
DB_HOST=localhost
DB_PORT=5432

# Email
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password

# API Keys
TWELVE_DATA_API_KEY=your-api-key

# Redis
REDIS_URL=redis://localhost:6379/0
```

### 6. Database Migration

```bash
source venv/bin/activate
python manage.py makemigrations
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py createsuperuser
python manage.py init_stocks --fetch-data
```

## Service Configuration

### 1. Gunicorn Service

Create `/etc/systemd/system/stock-alerting.service`:

```ini
[Unit]
Description=Stock Alerting System Django
After=network.target

[Service]
Type=notify
User=ubuntu
Group=ubuntu
RuntimeDirectory=stock-alerting
WorkingDirectory=/opt/stock_alerting_system
Environment=PATH=/opt/stock_alerting_system/venv/bin
EnvironmentFile=/opt/stock_alerting_system/.env
ExecStart=/opt/stock_alerting_system/venv/bin/gunicorn \
    --access-logfile - \
    --workers 3 \
    --bind unix:/run/stock-alerting/stock-alerting.sock \
    stock_alerting_system.wsgi:application
ExecReload=/bin/kill -s HUP $MAINPID
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

### 2. Celery Worker Service

Create `/etc/systemd/system/celery-worker.service`:

```ini
[Unit]
Description=Celery Worker Service
After=network.target

[Service]
Type=forking
User=ubuntu
Group=ubuntu
EnvironmentFile=/opt/stock_alerting_system/.env
WorkingDirectory=/opt/stock_alerting_system
ExecStart=/opt/stock_alerting_system/venv/bin/celery multi start worker1 \
    -A stock_alerting_system \
    --pidfile=/var/run/celery/%n.pid \
    --logfile=/var/log/celery/%n%I.log \
    --loglevel=INFO
ExecStop=/opt/stock_alerting_system/venv/bin/celery multi stopwait worker1 \
    --pidfile=/var/run/celery/%n.pid
ExecReload=/opt/stock_alerting_system/venv/bin/celery multi restart worker1 \
    -A stock_alerting_system \
    --pidfile=/var/run/celery/%n.pid \
    --logfile=/var/log/celery/%n%I.log \
    --loglevel=INFO
Restart=always

[Install]
WantedBy=multi-user.target
```

### 3. Celery Beat Service

Create `/etc/systemd/system/celery-beat.service`:

```ini
[Unit]
Description=Celery Beat Service
After=network.target

[Service]
Type=simple
User=ubuntu
Group=ubuntu
EnvironmentFile=/opt/stock_alerting_system/.env
WorkingDirectory=/opt/stock_alerting_system
ExecStart=/opt/stock_alerting_system/venv/bin/celery beat \
    -A stock_alerting_system \
    --loglevel=INFO \
    --pidfile=/var/run/celery/beat.pid \
    --schedule=/var/run/celery/celerybeat-schedule
Restart=always

[Install]
WantedBy=multi-user.target
```

### 4. Create Required Directories

```bash
sudo mkdir -p /var/run/celery /var/log/celery
sudo chown ubuntu:ubuntu /var/run/celery /var/log/celery
```

### 5. Enable and Start Services

```bash
sudo systemctl daemon-reload
sudo systemctl enable stock-alerting celery-worker celery-beat
sudo systemctl start stock-alerting celery-worker celery-beat
```

## Nginx Configuration

Create `/etc/nginx/sites-available/stock-alerting`:

```nginx
server {
    listen 80;
    server_name your-domain.com www.your-domain.com;

    location = /favicon.ico { access_log off; log_not_found off; }

    location /static/ {
        root /opt/stock_alerting_system;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }

    location /media/ {
        root /opt/stock_alerting_system;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }

    location / {
        include proxy_params;
        proxy_pass http://unix:/run/stock-alerting/stock-alerting.sock;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

Enable the site:

```bash
sudo ln -s /etc/nginx/sites-available/stock-alerting /etc/nginx/sites-enabled
sudo nginx -t
sudo systemctl restart nginx
```

## SSL Setup with Let's Encrypt

```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com -d www.your-domain.com
```

## Monitoring and Logs

### Check Service Status

```bash
sudo systemctl status stock-alerting
sudo systemctl status celery-worker
sudo systemctl status celery-beat
sudo systemctl status nginx
```

### View Logs

```bash
# Django logs
sudo journalctl -u stock-alerting -f

# Celery logs
sudo tail -f /var/log/celery/worker1.log

# Nginx logs
sudo tail -f /var/log/nginx/access.log
sudo tail -f /var/log/nginx/error.log
```

## Backup Strategy

### Database Backup

```bash
# Create backup script
sudo nano /usr/local/bin/backup-db.sh
```

```bash
#!/bin/bash
BACKUP_DIR="/opt/backups"
DATE=$(date +%Y%m%d_%H%M%S)
sudo -u postgres pg_dump stock_alerts > $BACKUP_DIR/stock_alerts_$DATE.sql
find $BACKUP_DIR -name "stock_alerts_*.sql" -mtime +7 -delete
```

```bash
sudo chmod +x /usr/local/bin/backup-db.sh
sudo mkdir -p /opt/backups

# Add to crontab
sudo crontab -e
# Add: 0 2 * * * /usr/local/bin/backup-db.sh
```

## Scaling Considerations

### Load Balancer Setup

For multiple instances, use AWS Application Load Balancer:

- Target multiple EC2 instances
- Health checks on `/api/stocks/actions/summary/`
- Sticky sessions for admin interface

### Database Scaling

- Use AWS RDS for managed PostgreSQL
- Read replicas for improved performance
- Connection pooling with pgBouncer

### Caching

- Use AWS ElastiCache for Redis
- Cache frequently accessed stock data
- Implement API response caching

## Security Checklist

- [ ] Change default passwords
- [ ] Configure firewall (UFW)
- [ ] Regular security updates
- [ ] Monitor access logs
- [ ] Use strong SSL/TLS configuration
- [ ] Implement rate limiting
- [ ] Regular backup testing
- [ ] Monitor system resources

## Troubleshooting

### Common Issues

1. **502 Bad Gateway**: Check Gunicorn service status
2. **Celery tasks not running**: Verify Redis connection
3. **Database connection errors**: Check PostgreSQL service
4. **Static files not loading**: Run `collectstatic` and check Nginx config

### Debug Commands

```bash
# Test database connection
python manage.py dbshell

# Check Celery status
celery -A stock_alerting_system inspect active

# Test email configuration
python manage.py shell
>>> from django.core.mail import send_mail
>>> send_mail('Test', 'Test message', 'from@example.com', ['to@example.com'])
```
