# Streamlit Cloud Deployment Guide

## 🚀 Quick Deployment to Streamlit Cloud (Free)

### Prerequisites
- GitHub account
- Project code pushed to GitHub repository
- Streamlit Cloud account (free at [share.streamlit.io](https://share.streamlit.io))

### Step 1: Prepare Your Repository

1. **Ensure all files are committed to GitHub:**
   ```bash
   git add .
   git commit -m "Ready for deployment"
   git push origin main
   ```

2. **Verify your repository structure:**
   ```
   your-repo/
   ├── dashboard/
   │   └── roi_dashboard.py          # Main Streamlit app
   ├── src/
   │   ├── roi_calculator.py         # ROI calculations
   │   ├── detection.py              # Detection logic
   │   └── utils.py                  # Utilities
   ├── deployment/
   │   ├── requirements.txt          # Dependencies
   │   └── .streamlit/
   │       └── config.toml          # Streamlit config
   └── README.md
   ```

### Step 2: Deploy on Streamlit Cloud

1. **Visit Streamlit Cloud:**
   - Go to [share.streamlit.io](https://share.streamlit.io)
   - Sign in with your GitHub account

2. **Create New App:**
   - Click "New app"
   - Select your repository
   - Choose branch (usually `main`)
   - Set main file path: `dashboard/roi_dashboard.py`
   - Click "Deploy!"

3. **Configure Advanced Settings (Optional):**
   - Python version: 3.9+ recommended
   - Secrets: Add any API keys if needed

### Step 3: Post-Deployment Configuration

#### Environment Variables/Secrets (if needed)
If your app uses API keys or sensitive data:

1. Go to your app settings in Streamlit Cloud
2. Navigate to "Secrets"
3. Add your secrets in TOML format:
   ```toml
   # Example secrets
   [general]
   api_key = "your-api-key-here"
   
   [database]
   connection_string = "your-db-connection"
   ```

#### Custom Domain (Optional)
- Streamlit provides a free subdomain: `your-app-name.streamlit.app`
- For custom domains, upgrade to Streamlit Cloud for Teams

---

## 🏠 Local Development Setup

### Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/your-username/logistics-optimization.git
   cd logistics-optimization
   ```

2. **Create virtual environment:**
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r deployment/requirements.txt
   ```

4. **Run locally:**
   ```bash
   streamlit run dashboard/roi_dashboard.py
   ```

### Local Configuration

1. **Copy Streamlit config:**
   ```bash
   mkdir -p .streamlit
   cp deployment/.streamlit/config.toml .streamlit/
   ```

2. **Set up environment variables (if needed):**
   ```bash
   # Create .env file
   echo "API_KEY=your-key-here" > .env
   ```

---

## 🐳 Docker Deployment (Alternative)

### Dockerfile
Create a `Dockerfile` in the project root:

```dockerfile
FROM python:3.9-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    software-properties-common \
    git \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY deployment/requirements.txt .
RUN pip3 install -r requirements.txt

# Copy application code
COPY . .

EXPOSE 8501

HEALTHCHECK CMD curl --fail http://localhost:8501/_stcore/health

ENTRYPOINT ["streamlit", "run", "dashboard/roi_dashboard.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

### Docker Compose (Optional)
Create `docker-compose.yml`:

```yaml
version: '3.8'

services:
  streamlit-app:
    build: .
    ports:
      - "8501:8501"
    volumes:
      - ./data:/app/data
      - ./models:/app/models
    environment:
      - STREAMLIT_SERVER_HEADLESS=true
      - STREAMLIT_SERVER_ENABLE_CORS=false
    restart: unless-stopped
```

### Build and Run
```bash
# Build Docker image
docker build -t logistics-roi-dashboard .

# Run container
docker run -p 8501:8501 logistics-roi-dashboard

# Or use docker-compose
docker-compose up -d
```

---

## ☁️ Alternative Cloud Deployments

### 1. Heroku Deployment

**Files needed:**
- `Procfile`: `web: streamlit run dashboard/roi_dashboard.py --server.port=$PORT --server.address=0.0.0.0`
- `runtime.txt`: `python-3.9.18`
- Update `requirements.txt` with Heroku-compatible versions

**Deploy:**
```bash
heroku create your-app-name
git push heroku main
```

### 2. AWS EC2 Deployment

1. **Launch EC2 instance** (t2.micro for free tier)
2. **Install dependencies:**
   ```bash
   sudo apt update
   sudo apt install python3-pip
   pip3 install -r deployment/requirements.txt
   ```
3. **Run with screen/tmux:**
   ```bash
   screen -S streamlit
   streamlit run dashboard/roi_dashboard.py --server.port=8501 --server.address=0.0.0.0
   ```
4. **Configure security group** to allow port 8501

### 3. Google Cloud Run

**Create `cloudbuild.yaml`:**
```yaml
steps:
- name: 'gcr.io/cloud-builders/docker'
  args: ['build', '-t', 'gcr.io/$PROJECT_ID/logistics-dashboard', '.']
- name: 'gcr.io/cloud-builders/docker'
  args: ['push', 'gcr.io/$PROJECT_ID/logistics-dashboard']
- name: 'gcr.io/cloud-builders/gcloud'
  args: ['run', 'deploy', 'logistics-dashboard', '--image', 'gcr.io/$PROJECT_ID/logistics-dashboard', '--region', 'us-central1', '--allow-unauthenticated']
```

**Deploy:**
```bash
gcloud builds submit --config cloudbuild.yaml
```

---

## 🔧 Troubleshooting

### Common Issues

1. **Import Errors:**
   ```
   ModuleNotFoundError: No module named 'src'
   ```
   **Solution:** Ensure `src/` directory is in the same repository and check import paths.

2. **Memory Issues:**
   ```
   Your app has gone over the resource limits
   ```
   **Solution:** Optimize model loading, use smaller models, or upgrade to paid plan.

3. **File Upload Issues:**
   ```
   File upload failed
   ```
   **Solution:** Check `maxUploadSize` in config.toml, default is 200MB.

### Performance Optimization

1. **Enable Caching:**
   ```python
   @st.cache_data
   def load_model():
       return YOLO('model.pt')
   ```

2. **Optimize Images:**
   - Use compressed images
   - Implement lazy loading
   - Cache processed images

3. **Database Optimization:**
   - Use connection pooling
   - Implement proper indexing
   - Cache query results

### Monitoring & Maintenance

1. **Check App Health:**
   - Monitor via Streamlit Cloud dashboard
   - Set up uptime monitoring (e.g., UptimeRobot)

2. **Update Dependencies:**
   ```bash
   pip install --upgrade -r deployment/requirements.txt
   pip freeze > deployment/requirements.txt
   ```

3. **Log Analysis:**
   - Check Streamlit Cloud logs
   - Implement custom logging for debugging

---

## 📊 Production Considerations

### Security
- Never commit API keys or secrets
- Use Streamlit's secrets management
- Implement rate limiting for API calls
- Validate all user inputs

### Scalability
- Consider database for large datasets
- Implement caching strategies
- Use CDN for static assets
- Monitor resource usage

### Backup & Recovery
- Regular model backups
- Database backups (if applicable)
- Configuration backups
- Document recovery procedures

---

## 🆘 Support & Resources

### Official Documentation
- [Streamlit Documentation](https://docs.streamlit.io/)
- [Streamlit Cloud Documentation](https://docs.streamlit.io/streamlit-cloud)
- [Deployment Best Practices](https://docs.streamlit.io/knowledge-base/deploy)

### Community Support
- [Streamlit Community Forum](https://discuss.streamlit.io/)
- [GitHub Issues](https://github.com/streamlit/streamlit/issues)
- [Stack Overflow](https://stackoverflow.com/questions/tagged/streamlit)

### Project-Specific Support
- Check project README.md
- Review example configurations
- Test locally before deploying

---

**🎉 Your Logistics ROI Dashboard should now be live and accessible to users worldwide!**

Access your deployed app at: `https://your-app-name.streamlit.app`
