# 🔬 Animal Disease Detection System - Deployment Files

This repository contains all the necessary files to dockerize and deploy your Animal Disease Detection Streamlit application.

## 📁 Files Overview

| File | Purpose |
|------|---------|
| `app.py` | Main Streamlit application (your existing file) |
| `best.h5` | Trained model weights (your existing file) |
| `requirements.txt` | Python dependencies |
| `Dockerfile` | Docker image configuration |
| `.dockerignore` | Files to exclude from Docker build |
| `docker-compose.yml` | Docker Compose configuration for easy local testing |
| `docker-helper.ps1` | PowerShell script for Windows users |
| `docker-helper.sh` | Bash script for Linux/Mac users |
| `DEPLOYMENT_GUIDE.md` | Complete step-by-step deployment guide |

## 🚀 Quick Start

### Option 1: Manual Docker Commands

```powershell
# Build the image
docker build -t animal-disease-detector .

# Run the container
docker run -p 8501:8501 animal-disease-detector
```

### Option 2: Using Helper Script (Windows)

```powershell
.\docker-helper.ps1
```

### Option 3: Using Docker Compose

```powershell
docker-compose up -d
```

## 🌐 Access Your Application

Once running, open your browser and go to:
```
http://localhost:8501
```

## 📖 Full Deployment Guide

For complete AWS deployment instructions, see [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md)

### AWS Deployment Options:
1. **ECS with Fargate** (Recommended for production)
2. **EC2 with Docker** (Simple and direct)
3. **App Runner** (Easiest, fully managed)

## 💡 Next Steps

1. ✅ Test locally with Docker
2. ✅ Choose AWS deployment method
3. ✅ Follow deployment guide
4. ✅ Configure security and monitoring

## 🆘 Need Help?

Refer to the troubleshooting section in `DEPLOYMENT_GUIDE.md`

## 📊 Estimated Costs

- **ECS Fargate**: ~$35-40/month
- **EC2 t3.medium**: ~$38-43/month  
- **App Runner**: ~$51-60/month

## 🔒 Security Notes

- Always use HTTPS in production
- Restrict security group access
- Use AWS Secrets Manager for sensitive data
- Enable CloudWatch logging

---

**Created for your Animal Disease Detection ML Project** 🐾
