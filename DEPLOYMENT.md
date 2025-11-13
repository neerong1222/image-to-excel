# Deployment Guide

Deploy Image-to-Excel to production on AWS, Azure, GCP, or on-premise servers.

## Prerequisites

- Docker & Docker Compose installed
- Domain name (recommended)
- SSL/TLS certificate (required for production)
- Environment variables configured
- Tesseract OCR available (in container or system)

## Option 1: Docker Compose (Recommended for Small Deployments)

### Local/On-Premise Server

```bash
# 1. Clone repository
git clone https://github.com/your-username/image-to-excel.git
cd image-to-excel

# 2. Configure environment
cp backend/.env.example backend/.env
# Edit backend/.env with production settings

# 3. Start services
docker-compose up -d

# 4. Check status
docker-compose ps

# 5. View logs
docker-compose logs -f backend
docker-compose logs -f frontend
```

### Production Environment Variables

Edit `backend/.env`:

```env
ENVIRONMENT=production
DEBUG=False
SECRET_KEY=your-very-secret-key-generated-randomly
ALLOWED_ORIGINS=https://yourdomain.com,https://www.yourdomain.com

MAX_FILE_SIZE_MB=50
MAX_TOTAL_FILES_MB=200

RATE_LIMIT_REQUESTS=100
RATE_LIMIT_WINDOW_SECONDS=3600

LOG_LEVEL=WARNING
UPLOAD_TEMP_DIR=/data/uploads/temp
OUTPUT_DIR=/data/uploads/output
LOG_DIR=/data/logs
```

### SSL/TLS with Let's Encrypt

```bash
# 1. Install Certbot
apt-get install certbot python3-certbot-nginx

# 2. Get certificate
certbot certonly --standalone -d yourdomain.com -d www.yourdomain.com

# 3. Auto-renewal (cron job)
certbot renew --quiet
```

## Option 2: Nginx Reverse Proxy (Production Recommended)

### Nginx Configuration

Create `/etc/nginx/sites-available/image-to-excel`:

```nginx
upstream backend {
    server localhost:8000;
}

upstream frontend {
    server localhost:5173;
}

# HTTP to HTTPS redirect
server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;
    return 301 https://$server_name$request_uri;
}

# HTTPS Server
server {
    listen 443 ssl http2;
    server_name yourdomain.com www.yourdomain.com;

    # SSL Configuration
    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;
    
    # Strong SSL
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;
    ssl_session_cache shared:SSL:10m;
    ssl_session_timeout 10m;

    # Security Headers
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;
    add_header Referrer-Policy "no-referrer-when-downgrade" always;

    # Logging
    access_log /var/log/nginx/image-to-excel-access.log;
    error_log /var/log/nginx/image-to-excel-error.log;

    # Frontend
    location / {
        proxy_pass http://frontend;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }

    # API Backend
    location /api {
        proxy_pass http://backend;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # Timeouts
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }

    # API Documentation
    location /docs {
        proxy_pass http://backend/docs;
    }

    location /openapi.json {
        proxy_pass http://backend/openapi.json;
    }
}
```

### Enable Configuration

```bash
# Create symlink
ln -s /etc/nginx/sites-available/image-to-excel /etc/nginx/sites-enabled/

# Test configuration
nginx -t

# Reload Nginx
systemctl reload nginx
```

## Option 3: AWS Deployment

### Using ECS with Docker

```bash
# 1. Build and push images
docker build -t your-registry/image-to-excel-backend:latest ./backend
docker build -t your-registry/image-to-excel-frontend:latest ./frontend

docker push your-registry/image-to-excel-backend:latest
docker push your-registry/image-to-excel-frontend:latest

# 2. Create ECS task definitions
# Use CloudFormation or ECS console

# 3. Create ECS Service
# Use Application Load Balancer (ALB)

# 4. Configure RDS (optional)
# For persistent database if needed
```

### AWS CloudFormation Template

See AWS documentation for ECS deployment via CloudFormation.

## Option 4: Azure Container Instances

```bash
# 1. Login to Azure
az login

# 2. Create resource group
az group create --name image-to-excel-rg --location eastus

# 3. Create container registry
az acr create --resource-group image-to-excel-rg \
  --name imagetoxcelreg --sku Basic

# 4. Build and push images
az acr build --registry imagetoxcelreg \
  --image image-to-excel-backend:latest ./backend

az acr build --registry imagetoxcelreg \
  --image image-to-excel-frontend:latest ./frontend

# 5. Deploy containers
az container create --resource-group image-to-excel-rg \
  --name image-to-excel \
  --image imagetoxcelreg.azurecr.io/image-to-excel-backend:latest \
  --registry-login-server imagetoxcelreg.azurecr.io \
  --ports 8000 5173 \
  --dns-name-label image-to-excel
```

## Option 5: Google Cloud Run

```bash
# 1. Authenticate
gcloud auth login

# 2. Build backend
gcloud builds submit --tag gcr.io/your-project/image-to-excel-backend ./backend

# 3. Deploy backend
gcloud run deploy image-to-excel-backend \
  --image gcr.io/your-project/image-to-excel-backend \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars ENVIRONMENT=production

# 4. Build frontend
gcloud builds submit --tag gcr.io/your-project/image-to-excel-frontend ./frontend

# 5. Deploy frontend
gcloud run deploy image-to-excel-frontend \
  --image gcr.io/your-project/image-to-excel-frontend \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated
```

## Option 6: Kubernetes (Large Scale)

### Helm Chart

```yaml
# helm-values.yaml
backend:
  replicas: 3
  image: your-registry/image-to-excel-backend:latest
  resources:
    limits:
      memory: "1Gi"
      cpu: "1000m"

frontend:
  replicas: 2
  image: your-registry/image-to-excel-frontend:latest

ingress:
  enabled: true
  host: yourdomain.com
  tls:
    enabled: true
    secretName: image-to-excel-tls
```

```bash
# Deploy with Helm
helm install image-to-excel ./chart -f helm-values.yaml
```

## Production Checklist

- [ ] Environment variables configured
- [ ] SSL/TLS certificate installed
- [ ] Database backups configured
- [ ] Log aggregation setup (ELK/Splunk)
- [ ] Monitoring and alerting configured
- [ ] Auto-scaling policies set
- [ ] Disaster recovery plan
- [ ] Security audit completed
- [ ] Performance testing done
- [ ] Load testing completed
- [ ] Documentation updated
- [ ] Team trained on operations
- [ ] Incident response plan ready
- [ ] Health checks configured
- [ ] Rate limiting at CDN level

## Monitoring

### Key Metrics

- API response time (target: < 3s)
- OCR processing time (target: < 10s)
- Error rate (target: < 0.1%)
- Uptime (target: 99.9%)
- CPU usage (target: < 80%)
- Memory usage (target: < 85%)

### Recommended Tools

- Prometheus + Grafana (metrics)
- ELK Stack (logging)
- Sentry (error tracking)
- New Relic or DataDog (APM)

### Health Checks

```bash
# Check backend health
curl https://yourdomain.com/api/health

# Check response time
curl -w "@curl-format.txt" https://yourdomain.com/api/health
```

## Scaling Strategies

### Horizontal Scaling
- Add more backend instances behind load balancer
- Use container orchestration (Kubernetes)
- Auto-scaling groups in cloud

### Vertical Scaling
- Increase machine resources (CPU, RAM)
- Use faster storage (SSD)
- Optimize database indexes

### Caching Layer
- Redis for API response caching
- CDN for static frontend assets
- Browser caching headers

## Disaster Recovery

### Backup Strategy
```bash
# Daily backups
0 2 * * * docker exec image-to-excel-backend \
  tar -czf /backups/backup-$(date +%Y%m%d).tar.gz /data
```

### Restore Procedure
```bash
# Restore from backup
tar -xzf backup-20240101.tar.gz -C /data
docker-compose restart
```

### Failover Setup
- Multi-region deployment
- Database replication
- DNS failover
- Load balancer health checks

## Cost Optimization

- Use spot instances for non-critical workloads
- Implement auto-scaling policies
- Cache expensive OCR operations
- Use CDN for static files
- Right-size container resources
- Use reserved instances for baseline load

---

**For questions or issues, refer to SECURITY.md and README.md**
