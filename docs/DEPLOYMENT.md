# Deployment Guide

Complete guide for deploying Image to Excel/Word Converter to production.

## Deployment Options

Choose one of the following deployment methods:

1. **Traditional Server** (Nginx + Gunicorn)
2. **Docker** (Docker + Docker Compose)
3. **Cloud** (AWS, Google Cloud, Azure)
4. **Serverless** (AWS Lambda, Google Cloud Functions)

---

## Option 1: Traditional Server Deployment (Ubuntu/Debian)

### 1.1 Server Setup

```bash
# Update system
sudo apt-get update
sudo apt-get upgrade -y

# Install dependencies
sudo apt-get install -y \
  python3.11 \
  python3.11-venv \
  python3.11-dev \
  nodejs \
  npm \
  nginx \
  supervisor \
  tesseract-ocr \
  libsm6 \
  libxext6

# Create application user
sudo useradd -m -s /bin/bash app-user
sudo su - app-user
```

### 1.2 Backend Setup

```bash
# Clone repository
git clone https://github.com/yourusername/image-to-excel-word.git
cd image-to-excel-word

# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate

# Install dependencies
cd backend
pip install --upgrade pip
pip install -r requirements.txt
pip install gunicorn

# Create .env for production
cp .env.example .env
# Edit .env with production values

# Test backend
gunicorn main:app --workers 4 --bind 0.0.0.0:8000
```

### 1.3 Frontend Setup

```bash
# Build frontend
cd ../frontend
npm install
npm run build

# Verify build
ls -la dist/
```

### 1.4 Nginx Configuration

Create `/etc/nginx/sites-available/image-to-excel`:

```nginx
upstream backend {
    server 127.0.0.1:8000;
}

server {
    listen 80;
    server_name yourdomain.com;

    # Redirect HTTP to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name yourdomain.com;

    # SSL certificates
    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;

    # SSL configuration
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;

    # Security headers
    add_header Strict-Transport-Security "max-age=31536000" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-XSS-Protection "1; mode=block" always;

    # Frontend
    location / {
        root /home/app-user/image-to-excel-word/frontend/dist;
        try_files $uri $uri/ /index.html;
    }

    # Backend API
    location /api/ {
        proxy_pass http://backend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 60s;
        proxy_connect_timeout 60s;
    }

    # File uploads
    client_max_body_size 50M;
}
```

Enable site:
```bash
sudo ln -s /etc/nginx/sites-available/image-to-excel \
          /etc/nginx/sites-enabled/
sudo systemctl restart nginx
```

### 1.5 SSL Certificate (Let's Encrypt)

```bash
sudo apt-get install certbot python3-certbot-nginx
sudo certbot certonly --nginx -d yourdomain.com
```

### 1.6 Supervisor Configuration

Create `/etc/supervisor/conf.d/image-to-excel.conf`:

```ini
[program:image-to-excel-backend]
directory=/home/app-user/image-to-excel-word/backend
command=/home/app-user/image-to-excel-word/venv/bin/gunicorn \
    --workers 4 \
    --worker-class uvicorn.workers.UvicornWorker \
    --bind 127.0.0.1:8000 \
    main:app
user=app-user
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/var/log/image-to-excel/backend.log

[group:image-to-excel]
programs=image-to-excel-backend
```

### 1.7 Start Services

```bash
sudo systemctl reload supervisor
sudo supervisorctl status
```

---

## Option 2: Docker Deployment

### 2.1 Build Images

```bash
# Build all images
docker-compose build

# Verify builds
docker images | grep image-to-excel
```

### 2.2 Docker Compose for Production

`docker-compose.prod.yml`:

```yaml
version: '3.8'

services:
  backend:
    build:
      context: .
      dockerfile: Dockerfile.backend
    image: image-to-excel:backend-latest
    ports:
      - "8000:8000"
    environment:
      - FLASK_ENV=production
      - MAX_FILE_SIZE=52428800
    volumes:
      - backend-uploads:/app/uploads
      - backend-temp:/app/temp
      - backend-logs:/app/logs
    restart: always
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/"]
      interval: 30s
      timeout: 10s
      retries: 3

  frontend:
    build:
      context: .
      dockerfile: Dockerfile.frontend
    image: image-to-excel:frontend-latest
    ports:
      - "5173:5173"
    restart: always

  nginx:
    image: nginx:latest
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
      - ./ssl:/etc/nginx/ssl:ro
    depends_on:
      - backend
      - frontend
    restart: always

volumes:
  backend-uploads:
  backend-temp:
  backend-logs:
```

### 2.3 Deploy

```bash
docker-compose -f docker-compose.prod.yml up -d
docker-compose -f docker-compose.prod.yml logs -f
```

---

## Option 3: AWS Deployment

### 3.1 EC2 Setup

```bash
# Launch EC2 instance (Ubuntu 22.04)
# Security Group: Allow 80, 443, 22

# Connect and setup
ssh -i key.pem ubuntu@ec2-instance

# Follow "Traditional Server Deployment" steps above
```

### 3.2 RDS (if using database in future)

- Create RDS instance (PostgreSQL)
- Update `.env` with connection string
- Run migrations

### 3.3 S3 (File Storage)

- Create S3 bucket for uploads
- Update code to use S3 SDK
- Configure bucket policies

### 3.4 Route 53 (DNS)

- Create hosted zone
- Point domain to ALB or EC2 instance

### 3.5 CloudFront (CDN)

- Create CloudFront distribution
- Set backend as origin
- Cache frontend assets

---

## Option 4: Google Cloud Deployment

### 4.1 Compute Engine

```bash
# Create VM instance
gcloud compute instances create image-to-excel \
  --image-family=ubuntu-2204-lts \
  --image-project=ubuntu-os-cloud \
  --machine-type=n1-standard-1

# SSH into instance
gcloud compute ssh image-to-excel

# Follow "Traditional Server Deployment" steps
```

### 4.2 Cloud Storage

```bash
# Create bucket
gsutil mb gs://image-to-excel-uploads/

# Grant VM access via IAM
```

### 4.3 Cloud Load Balancing

- Create external load balancer
- Point to VM instance
- Enable SSL termination

---

## Option 5: Azure Deployment

### 5.1 App Service

```bash
# Create resource group
az group create --name image-to-excel-rg --location eastus

# Create App Service Plan
az appservice plan create \
  --name image-to-excel-plan \
  --resource-group image-to-excel-rg \
  --sku B2 --is-linux

# Deploy
az webapp create \
  --resource-group image-to-excel-rg \
  --plan image-to-excel-plan \
  --name image-to-excel-app \
  --runtime "PYTHON|3.11"
```

### 5.2 Configure

```bash
# Set environment variables
az webapp config appsettings set \
  --resource-group image-to-excel-rg \
  --name image-to-excel-app \
  --settings FLASK_ENV=production
```

---

## Production Checklist

- [ ] Enable HTTPS/TLS
- [ ] Set strong SECRET_KEY
- [ ] Configure CORS to specific domains
- [ ] Set up logging and monitoring
- [ ] Enable backups
- [ ] Configure rate limiting
- [ ] Set up CDN for static files
- [ ] Enable caching headers
- [ ] Configure security headers
- [ ] Set up error tracking (Sentry)
- [ ] Monitor performance (New Relic)
- [ ] Enable firewall rules
- [ ] Configure WAF rules
- [ ] Set up CI/CD pipeline
- [ ] Document runbook

---

## Monitoring & Maintenance

### Application Monitoring
```bash
# View logs
sudo tail -f /var/log/image-to-excel/backend.log

# Monitor processes
htop

# Check disk usage
df -h
```

### Database Backups (future)
```bash
# Daily backup
0 2 * * * /backup.sh
```

### Security Updates
```bash
# Weekly updates
sudo apt-get update
sudo apt-get upgrade
```

---

## Scaling Considerations

### Horizontal Scaling
- Load balance across multiple backend instances
- Use Redis for distributed rate limiting
- Configure shared storage (S3, NFS)

### Vertical Scaling
- Increase server resources
- Upgrade to larger instance type
- Increase worker processes

### Caching
- Add Redis for session caching
- Cache OCR results for duplicate images
- Cache frontend assets in CDN

---

## Troubleshooting

### High Memory Usage
```bash
# Check process memory
ps aux | grep gunicorn

# Reduce workers if needed
--workers 2
```

### Slow OCR Processing
- Pre-process images to grayscale
- Increase server RAM
- Use GPU acceleration (CUDA)

### Upload Failures
- Check file permissions
- Verify disk space
- Review upload limits

---

## Cost Estimation (AWS Example)

| Service | Type | Estimated Cost |
|---------|------|----------------|
| EC2 | t3.medium | $30/month |
| RDS | db.t3.micro | $20/month |
| S3 | 100GB storage | $2-5/month |
| Data Transfer | 100GB | $10/month |
| **Total** | | **~$60/month** |

Adjust based on actual usage.

---

## Support & Resources

- [AWS Deployment Guide](https://docs.aws.amazon.com)
- [Docker Documentation](https://docs.docker.com)
- [Nginx Documentation](https://nginx.org/en/docs/)
- [FastAPI Production](https://fastapi.tiangolo.com/deployment/)

---

**Last Updated**: November 2025  
**Version**: 1.0.0
