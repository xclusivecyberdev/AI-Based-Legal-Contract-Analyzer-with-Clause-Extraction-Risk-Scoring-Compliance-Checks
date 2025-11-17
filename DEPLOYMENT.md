# Deployment Guide

## Prerequisites

- Docker and Docker Compose installed
- At least 4GB RAM available
- 10GB disk space

## Quick Start with Docker

1. Clone the repository:
```bash
git clone <repository-url>
cd AI-Based-Legal-Contract-Analyzer-with-Clause-Extraction-Risk-Scoring-Compliance-Checks
```

2. Create environment files:
```bash
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
```

3. Edit `backend/.env` with your configuration:
   - Set `SECRET_KEY` to a secure random string
   - Add `OPENAI_API_KEY` if you want AI recommendations
   - Configure database credentials if needed

4. Start all services:
```bash
docker-compose up -d
```

5. Wait for services to be healthy:
```bash
docker-compose ps
```

6. Access the application:
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

## Manual Deployment

### Backend

1. Install Python 3.9+
2. Install system dependencies:
```bash
sudo apt-get install tesseract-ocr tesseract-ocr-eng poppler-utils
```

3. Install Python packages:
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

4. Configure environment:
```bash
cp .env.example .env
# Edit .env with your settings
```

5. Run database migrations:
```bash
alembic upgrade head
```

6. Start the server:
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### Frontend

1. Install Node.js 16+
2. Install dependencies:
```bash
cd frontend
npm install
```

3. Configure environment:
```bash
cp .env.example .env
# Set REACT_APP_API_URL to your backend URL
```

4. Build and start:
```bash
# Development
npm start

# Production
npm run build
# Serve the build/ directory with a web server
```

## Production Deployment

### Using Docker Compose (Recommended)

1. Update `docker-compose.yml` for production:
   - Remove volume mounts for code
   - Set `DEBUG=False`
   - Use environment variables for secrets
   - Configure SSL/TLS

2. Use production Docker images:
```bash
docker-compose -f docker-compose.prod.yml up -d
```

### Using Kubernetes

See `k8s/` directory for Kubernetes manifests.

```bash
kubectl apply -f k8s/
```

### Environment Variables

#### Backend
- `DATABASE_URL`: PostgreSQL connection string
- `REDIS_URL`: Redis connection string
- `SECRET_KEY`: Application secret key
- `OPENAI_API_KEY`: OpenAI API key (optional)
- `ANTHROPIC_API_KEY`: Anthropic API key (optional)
- `DEBUG`: Set to `False` in production

#### Frontend
- `REACT_APP_API_URL`: Backend API URL

## Database Setup

### PostgreSQL

1. Create database:
```sql
CREATE DATABASE legal_analyzer;
CREATE USER legal_user WITH PASSWORD 'secure_password';
GRANT ALL PRIVILEGES ON DATABASE legal_analyzer TO legal_user;
```

2. Run migrations:
```bash
cd backend
alembic upgrade head
```

## Security Considerations

1. **Change default credentials** in production
2. **Use HTTPS** for all connections
3. **Set up firewall rules** to restrict access
4. **Enable authentication** for API endpoints
5. **Regularly update dependencies**
6. **Implement rate limiting**
7. **Set up monitoring and logging**
8. **Backup database regularly**

## Monitoring

### Health Checks

- Backend: `http://localhost:8000/health`
- Frontend: `http://localhost:3000`

### Logs

View logs for each service:
```bash
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f postgres
```

## Scaling

### Horizontal Scaling

1. Run multiple backend instances behind a load balancer
2. Use shared storage for uploads (S3, NFS)
3. Use external PostgreSQL and Redis services

### Vertical Scaling

Increase resources in `docker-compose.yml`:
```yaml
services:
  backend:
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 4G
```

## Troubleshooting

### Container won't start
```bash
docker-compose logs <service-name>
docker-compose ps
```

### Database connection errors
- Check DATABASE_URL is correct
- Ensure PostgreSQL is running and accessible
- Check network connectivity

### Memory issues
- Increase Docker memory limits
- Reduce number of concurrent requests
- Consider using lighter ML models

### PDF processing errors
- Ensure Tesseract is installed correctly
- Check file permissions for upload directory
- Verify PDF file is not corrupted

## Backup and Restore

### Backup Database
```bash
docker-compose exec postgres pg_dump -U postgres legal_analyzer > backup.sql
```

### Restore Database
```bash
docker-compose exec -T postgres psql -U postgres legal_analyzer < backup.sql
```

### Backup Uploads
```bash
docker-compose run --rm backend tar czf /tmp/uploads-backup.tar.gz /app/uploads
docker cp legal-analyzer-backend:/tmp/uploads-backup.tar.gz .
```

## Performance Optimization

1. **Enable caching**: Redis is configured by default
2. **Use CDN**: For frontend static assets
3. **Database indexing**: Ensure proper indexes on frequently queried columns
4. **Async processing**: Use Celery for long-running tasks
5. **Model optimization**: Consider smaller ML models or model quantization

## Support

For issues and questions:
- GitHub Issues: <repository-url>/issues
- Documentation: See README.md
