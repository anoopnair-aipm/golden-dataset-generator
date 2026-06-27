# Deployment Guide

Deploy your Golden Dataset Generator web application to production!

## Quick Start - Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Run the app
python app.py

# Open browser to http://localhost:5000
```

## Cloud Deployment Options

### 1. Heroku (Easiest - Free tier available)

#### Prerequisites
- Heroku account (free at heroku.com)
- Heroku CLI installed
- Git installed

#### Steps

**Step 1: Create Procfile**
```bash
echo "web: gunicorn app:app" > Procfile
```

**Step 2: Create runtime.txt** (specify Python version)
```bash
echo "python-3.11.0" > runtime.txt
```

**Step 3: Initialize Heroku**
```bash
heroku login
heroku create golden-dataset-generator
```

**Step 4: Deploy**
```bash
git add .
git commit -m "Deploy to Heroku"
git push heroku main
```

**Step 5: Open**
```bash
heroku open
```

Your app is now live at: `https://golden-dataset-generator.herokuapp.com`

#### Environment Variables (if needed)
```bash
heroku config:set DEBUG=False
heroku logs --tail  # View logs
```

### 2. PythonAnywhere (No credit card needed)

#### Steps

1. Go to www.pythonanywhere.com
2. Sign up (free account)
3. Go to "Web" tab
4. Add new web app
5. Choose Python 3.10
6. Configure source code (clone from GitHub)
7. Set up virtual environment:
   ```bash
   mkvirtualenv --python=/usr/bin/python3.10 mysite
   pip install -r requirements.txt
   ```
8. Update WSGI file to point to `app.py`
9. Reload web app
10. Visit your live URL!

### 3. Railway.app (Modern, straightforward)

#### Steps

1. Go to railway.app
2. Create account (free tier available)
3. Connect GitHub repository
4. Add new service
5. Select Python
6. Deploy automatically!

Your app gets a URL immediately.

### 4. AWS (Scalable - Small app qualifies for free tier)

#### Using Elastic Beanstalk

```bash
# Install EB CLI
pip install awsebcli

# Initialize
eb init -p python-3.10 golden-dataset

# Create environment
eb create golden-env

# Deploy
git push

# View
eb open
```

#### Using EC2

1. Launch Python instance
2. Install Python, pip, Git
3. Clone repository
4. Install dependencies
5. Run with Gunicorn:
   ```bash
   gunicorn --bind 0.0.0.0:5000 app:app
   ```
6. Set up Nginx as reverse proxy
7. Configure domain/SSL

### 5. Docker + Any Container Platform

#### Create Dockerfile

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy app
COPY . .

# Expose port
EXPOSE 5000

# Run with gunicorn
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "4", "app:app"]
```

#### Build and Run Locally
```bash
docker build -t golden-dataset .
docker run -p 5000:5000 golden-dataset
```

#### Deploy to Docker Hub
```bash
docker login
docker tag golden-dataset yourusername/golden-dataset
docker push yourusername/golden-dataset
```

#### Deploy to Kubernetes
```bash
kubectl run golden-dataset --image=yourusername/golden-dataset --port=5000
kubectl expose deployment golden-dataset --type=LoadBalancer
```

### 6. DigitalOcean (Affordable - $4/month)

#### Using App Platform

1. Connect GitHub repo
2. Create new app
3. Select `Dockerfile`
4. DigitalOcean detects and builds automatically
5. App deployed with public URL!

#### Using Droplet + Manual

1. Create Ubuntu 22.04 droplet
2. SSH in
3. Install Python, pip, Git
4. Clone repo
5. Create virtual environment
6. Install dependencies
7. Run with Gunicorn:
   ```bash
   gunicorn --bind 127.0.0.1:5000 app:app
   ```
8. Configure Nginx
9. Set up SSL with Let's Encrypt

### 7. Replit (Instant deployment)

1. Go to replit.com
2. Create new Repl
3. Select "Python Flask"
4. Copy code into `app.py`
5. Copy files into file structure
6. Click "Run"
7. Get public URL instantly!

### 8. Glitch (Community platform)

1. Go to glitch.com
2. Create new project
3. Import GitHub repo
4. Update `package.json` to use Python
5. Add `requirements.txt`
6. Glitch auto-deploys
7. Get public URL!

## Production Configuration

### Security (Important!)

**Update `app.py`**:
```python
app = Flask(__name__)

# Only for development!
if __name__ == '__main__':
    app.run(debug=False)  # Set to False in production
```

**Environment Variables**:
```bash
# Create .env file
DEBUG=False
FLASK_ENV=production
SECRET_KEY=your-secret-key-here
```

### Performance

**Use Gunicorn with multiple workers**:
```bash
gunicorn --workers 4 --bind 0.0.0.0:5000 app:app
```

**Add Caching**:
```python
from flask_caching import Cache

cache = Cache(app, config={'CACHE_TYPE': 'simple'})

@app.route('/api/schemas')
@cache.cached(timeout=3600)
def get_schemas():
    # ...
```

**Enable Compression**:
```bash
pip install flask-compress
```

```python
from flask_compress import Compress
Compress(app)
```

### Monitoring

**Heroku**: Built-in logs
```bash
heroku logs --tail
```

**AWS CloudWatch**: Monitor metrics
**DigitalOcean**: Built-in monitoring dashboard
**New Relic**: Performance monitoring
```bash
pip install newrelic
newrelic-admin run-program gunicorn app:app
```

## Domain & SSL

### Point Domain to Heroku
1. Go to app settings
2. Add domain
3. Update DNS records to Heroku values
4. SSL automatic!

### Point Domain to Other Platforms
1. Update DNS `A` record
2. Get IP from platform
3. Wait for propagation (5 minutes - 48 hours)
4. Set up SSL:
   - Let's Encrypt (free)
   - AWS Certificate Manager (free)
   - Cloudflare (free)

## Comparison Table

| Platform | Cost | Setup Time | Ease | Scalability | SSL |
|----------|------|-----------|------|-------------|-----|
| Heroku | Free - $7/mo | 5 min | ⭐⭐⭐⭐⭐ | Good | ✓ |
| PythonAnywhere | Free - $5/mo | 5 min | ⭐⭐⭐⭐ | Moderate | ✓ |
| Railway | Free - Pay as you go | 3 min | ⭐⭐⭐⭐⭐ | Excellent | ✓ |
| DigitalOcean | $4/mo | 10 min | ⭐⭐⭐ | Excellent | ✓ |
| AWS | Free tier - $20+ | 20 min | ⭐⭐ | Excellent | ✓ |
| Replit | Free | 2 min | ⭐⭐⭐⭐⭐ | Limited | ✓ |
| Docker | Varies | 15 min | ⭐⭐⭐ | Excellent | ✓ |

## Troubleshooting Deployment

### App crashes after deployment

**Check logs**:
```bash
heroku logs --tail
# or
docker logs container-id
```

**Common issues**:
- Missing dependencies: Check `requirements.txt`
- Port binding: Ensure `0.0.0.0:5000`
- Template not found: Check `templates/` folder exists

### Dependencies not installing

Update `requirements.txt`:
```bash
pip freeze > requirements.txt
```

Ensure you're in virtual environment:
```bash
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows
```

### Timeout errors on large datasets

**For Heroku**: Increase dyno size
```bash
heroku dyos:type premium
```

**For any platform**:
1. Implement background tasks (Celery)
2. Use async generation
3. Return early and generate in background

Example with Celery:
```python
from celery import Celery

celery = Celery(app.name)
celery.conf.update(app.config)

@celery.task
def generate_dataset_async(schema_id, size):
    # ... generate ...
    return dataset_id
```

## Monitoring & Maintenance

### Regular Tasks
- Update Python version
- Update dependencies: `pip list --outdated`
- Monitor disk usage
- Check error logs daily
- Test generation monthly

### Performance Optimization
- Cache schema definitions
- Implement request rate limiting
- Use CDN for static files
- Monitor response times

### Backup Strategy
- If storing datasets: regular backups
- Keep `requirements.txt` up to date
- Document any custom changes
- Version your configuration

## Recommended Setup for Production

**Best all-around option: Railway.app**

1. Simple setup
2. Automatic deployments from GitHub
3. Free tier generous
4. Good performance
5. Built-in monitoring
6. Custom domain support
7. Auto SSL

**Commands**:
```bash
# Just push to GitHub, Railway handles it!
git push origin main
```

**Alternative: DigitalOcean App Platform**
- Similar to Railway
- Slightly cheaper at scale
- More control options
- Good for teams

---

**Choose your platform, deploy, and share!** 🚀

For questions, check your platform's documentation or update this guide with your learnings.
