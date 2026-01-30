# 🔧 Quick Troubleshooting Guide

## Common Issues and Solutions

### 🐳 Docker Issues

#### Issue: "docker: command not found"
**Solution:**
- Install Docker Desktop: https://www.docker.com/products/docker-desktop/
- Restart your terminal/PowerShell after installation

#### Issue: "Cannot connect to the Docker daemon"
**Solution:**
```powershell
# Make sure Docker Desktop is running
# Check system tray for Docker icon
# Restart Docker Desktop if needed
```

#### Issue: Build fails with "ERROR [internal] load metadata"
**Solution:**
```powershell
# Clear Docker cache
docker system prune -a

# Rebuild without cache
docker build --no-cache -t animal-disease-detector .
```

#### Issue: "Port 8501 is already in use"
**Solution:**
```powershell
# Find what's using the port
netstat -ano | findstr :8501

# Kill the process or use a different port
docker run -p 8502:8501 animal-disease-detector
```

---

### ☁️ AWS Issues

#### Issue: "Unable to locate credentials"
**Solution:**
```powershell
# Configure AWS CLI
aws configure

# Enter:
# - AWS Access Key ID
# - AWS Secret Access Key
# - Default region (e.g., us-east-1)
# - Default output format (json)
```

#### Issue: "Repository does not exist"
**Solution:**
```powershell
# Create the repository first
aws ecr create-repository --repository-name animal-disease-detector --region us-east-1
```

#### Issue: "Error response from daemon: Get https://xxx.dkr.ecr.xxx.amazonaws.com"
**Solution:**
```powershell
# Re-authenticate to ECR
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <ACCOUNT_ID>.dkr.ecr.us-east-1.amazonaws.com
```

#### Issue: ECS task keeps stopping
**Solution:**
1. Check CloudWatch Logs for errors
2. Ensure task has enough memory (2GB minimum)
3. Verify security group allows port 8501
4. Check that auto-assign public IP is enabled

---

### 📱 Application Issues

#### Issue: App loads but no model predictions
**Solution:**
```powershell
# Verify best.h5 file is in the same directory
# Check file size (should be > 90 MB)
ls -lh best.h5  # Linux/Mac
dir best.h5     # Windows

# Rebuild Docker image
docker build -t animal-disease-detector .
```

#### Issue: "Model file not found" error
**Solution:**
Make sure `best.h5` is in the same directory as Dockerfile:
```
├── app.py
├── best.h5          ← Must be here
├── Dockerfile
└── requirements.txt
```

#### Issue: Out of memory errors
**Solution:**
```powershell
# Increase Docker memory limit (Docker Desktop Settings)
# Or increase ECS task memory to 4GB
```

---

### 🌐 Network Issues

#### Issue: Can't access app on EC2
**Solution:**
1. Check security group allows inbound traffic on port 8501
2. Verify instance has public IP
3. Ensure Docker container is running: `docker ps`
4. Check logs: `docker logs <container_id>`

#### Issue: HTTPS not working
**Solution:**
- Streamlit runs on HTTP by default
- For HTTPS, use AWS Application Load Balancer with ACM certificate
- Or use AWS App Runner (includes HTTPS automatically)

---

### 💸 Cost Issues

#### Issue: Unexpected AWS charges
**Solution:**
```powershell
# Stop ECS service when not in use
aws ecs update-service --cluster <cluster-name> --service <service-name> --desired-count 0

# Stop EC2 instance
aws ec2 stop-instances --instance-ids <instance-id>

# Delete unused ECR images
aws ecr batch-delete-image --repository-name animal-disease-detector --image-ids imageTag=old-tag
```

---

### 🔍 Debugging Commands

#### Check Docker container logs
```powershell
# List running containers
docker ps

# View logs
docker logs <container_id>

# Follow logs in real-time
docker logs -f <container_id>
```

#### Test Docker image locally
```powershell
# Run interactively
docker run -it -p 8501:8501 animal-disease-detector /bin/bash

# Then inside container:
ls -la          # Check files
python app.py   # Test manually
```

#### Check AWS ECS task status
```powershell
# Get task details
aws ecs describe-tasks --cluster <cluster-name> --tasks <task-id>

# View service events
aws ecs describe-services --cluster <cluster-name> --services <service-name>
```

---

### 📊 Performance Issues

#### Issue: Slow model loading
**Possible solutions:**
1. Use larger EC2 instance (t3.large or t3.xlarge)
2. Increase ECS task CPU/memory
3. Use Streamlit caching (already implemented in code)

#### Issue: High memory usage
**Solution:**
```python
# In app.py, already using @st.cache_resource
# Make sure it's working:
# - Model should only load once
# - Check logs for "Loading model..." message
```

---

### 🆘 Getting More Help

#### Check logs
```powershell
# Docker logs
docker logs <container_id>

# AWS CloudWatch
# Go to: CloudWatch → Log Groups → /ecs/animal-disease-task
```

#### Validate files
```powershell
# Check all required files exist
ls app.py best.h5 Dockerfile requirements.txt

# Verify file sizes
du -h best.h5  # Should be ~90-100 MB
```

#### Test components individually
```powershell
# Test Streamlit locally (without Docker)
pip install -r requirements.txt
streamlit run app.py

# Test Docker build
docker build -t test-build .

# Test model loading
python -c "import tensorflow as tf; model = tf.keras.models.load_model('best.h5'); print('Model loaded OK')"
```

---

## 📞 Need More Help?

1. Check `DEPLOYMENT_GUIDE.md` for detailed instructions
2. AWS Documentation: https://docs.aws.amazon.com/
3. Docker Documentation: https://docs.docker.com/
4. Streamlit Forum: https://discuss.streamlit.io/

---

## ✅ Pre-deployment Checklist

Before deploying, ensure:
- [ ] Docker Desktop is installed and running
- [ ] AWS CLI is installed and configured
- [ ] All files are in the correct directory
- [ ] `best.h5` file is present and correct size
- [ ] You have AWS credentials with appropriate permissions
- [ ] You've tested locally with Docker first
- [ ] Security groups are configured correctly
- [ ] You understand the monthly costs

---

**Good luck! 🚀**
