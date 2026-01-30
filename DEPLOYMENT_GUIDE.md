# Animal Disease Detection System - Docker & AWS Deployment Guide

## 📋 Table of Contents
1. [Prerequisites](#prerequisites)
2. [Local Docker Setup](#local-docker-setup)
3. [AWS Deployment Options](#aws-deployment-options)
4. [Detailed Deployment Steps](#detailed-deployment-steps)
5. [Troubleshooting](#troubleshooting)

---

## Prerequisites

### Required Software
- Docker Desktop (Windows/Mac) or Docker Engine (Linux)
- AWS Account
- AWS CLI installed and configured
- Git (optional but recommended)

### Required Files in Your Directory
```
C:\Users\naman\OneDrive\Pictures\ドキュメント\AnimalDisease\Animal_Disease_Results\Models\
├── app.py
├── best.h5
├── requirements.txt
├── Dockerfile
├── .dockerignore
└── docker-compose.yml
```

---

## Local Docker Setup

### Step 1: Navigate to Your Project Directory
```powershell
cd "C:\Users\naman\OneDrive\Pictures\ドキュメント\AnimalDisease\Animal_Disease_Results\Models"
```

### Step 2: Build Docker Image
```powershell
docker build -t animal-disease-detector:latest .
```

**Expected output:**
```
[+] Building 150.2s (12/12) FINISHED
Successfully built abc123def456
Successfully tagged animal-disease-detector:latest
```

### Step 3: Run Container Locally
```powershell
docker run -p 8501:8501 animal-disease-detector:latest
```

### Step 4: Test Your Application
Open browser and navigate to: `http://localhost:8501`

### Alternative: Using Docker Compose
```powershell
docker-compose up -d
```

To stop:
```powershell
docker-compose down
```

---

## AWS Deployment Options

### Option 1: AWS Elastic Container Service (ECS) with Fargate ⭐ RECOMMENDED
**Pros:**
- Serverless (no EC2 management)
- Auto-scaling
- Cost-effective for variable traffic
- Easy to manage

**Cons:**
- Slightly more complex initial setup
- May have cold start delays

### Option 2: AWS EC2 with Docker
**Pros:**
- Simple and direct
- Full control over instance
- Good for consistent traffic

**Cons:**
- Must manage EC2 instance
- Pay for instance even when idle

### Option 3: AWS App Runner
**Pros:**
- Easiest deployment
- Automatic HTTPS
- Built-in load balancing

**Cons:**
- Less customization
- Potentially higher cost

---

## Detailed Deployment Steps

## 🚀 Option 1: AWS ECS with Fargate (RECOMMENDED)

### Step 1: Install AWS CLI
Download from: https://aws.amazon.com/cli/

Configure AWS CLI:
```powershell
aws configure
```
Enter your:
- AWS Access Key ID
- AWS Secret Access Key
- Default region (e.g., us-east-1)
- Default output format (json)

### Step 2: Create ECR Repository
```powershell
# Create repository
aws ecr create-repository --repository-name animal-disease-detector --region us-east-1

# Get login command
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <YOUR_AWS_ACCOUNT_ID>.dkr.ecr.us-east-1.amazonaws.com
```

**Replace `<YOUR_AWS_ACCOUNT_ID>` with your actual AWS account ID (12-digit number)**

### Step 3: Tag and Push Docker Image
```powershell
# Tag image
docker tag animal-disease-detector:latest <YOUR_AWS_ACCOUNT_ID>.dkr.ecr.us-east-1.amazonaws.com/animal-disease-detector:latest

# Push to ECR
docker push <YOUR_AWS_ACCOUNT_ID>.dkr.ecr.us-east-1.amazonaws.com/animal-disease-detector:latest
```

### Step 4: Create ECS Cluster (via AWS Console)

1. Go to AWS ECS Console: https://console.aws.amazon.com/ecs/
2. Click "Create Cluster"
3. Choose "Networking only" (Fargate)
4. Cluster name: `animal-disease-cluster`
5. Click "Create"

### Step 5: Create Task Definition

1. In ECS Console, go to "Task Definitions"
2. Click "Create new Task Definition"
3. Choose "Fargate"
4. Configuration:
   - Task Definition Name: `animal-disease-task`
   - Task Role: None (or create one if needed)
   - Task execution role: ecsTaskExecutionRole
   - Task memory: 2GB
   - Task CPU: 1 vCPU

5. Add Container:
   - Container name: `animal-disease-container`
   - Image: `<YOUR_AWS_ACCOUNT_ID>.dkr.ecr.us-east-1.amazonaws.com/animal-disease-detector:latest`
   - Memory Limits: Soft limit 2048
   - Port mappings: 8501 tcp
   
6. Click "Create"

### Step 6: Create Service

1. In your cluster, click "Create" under Services
2. Configuration:
   - Launch type: Fargate
   - Task Definition: `animal-disease-task`
   - Service name: `animal-disease-service`
   - Number of tasks: 1
   
3. Configure network:
   - VPC: Default VPC
   - Subnets: Select all available
   - Security group: Create new
     - Allow inbound: TCP port 8501 from anywhere (0.0.0.0/0)
   - Auto-assign public IP: ENABLED

4. Load balancer: None (for now)
5. Click "Create Service"

### Step 7: Access Your Application

1. Go to "Tasks" tab in your service
2. Click on the running task
3. Find the "Public IP" address
4. Open browser: `http://<PUBLIC_IP>:8501`

---

## 🖥️ Option 2: AWS EC2 Deployment

### Step 1: Launch EC2 Instance

1. Go to EC2 Console: https://console.aws.amazon.com/ec2/
2. Click "Launch Instance"
3. Configuration:
   - Name: `animal-disease-server`
   - AMI: Ubuntu Server 22.04 LTS
   - Instance type: t3.medium (or t3.large for better performance)
   - Key pair: Create new or use existing
   - Security group:
     - SSH (22) from your IP
     - Custom TCP (8501) from anywhere

4. Storage: 30 GB GP3
5. Click "Launch Instance"

### Step 2: Connect to EC2

```powershell
# Download your .pem key file
# Set permissions (in PowerShell as admin)
icacls "path\to\key.pem" /inheritance:r
icacls "path\to\key.pem" /grant:r "%username%:R"

# Connect via SSH
ssh -i "path\to\key.pem" ubuntu@<EC2_PUBLIC_IP>
```

### Step 3: Install Docker on EC2

```bash
# Update system
sudo apt-get update

# Install Docker
sudo apt-get install -y docker.io docker-compose

# Start Docker
sudo systemctl start docker
sudo systemctl enable docker

# Add user to docker group
sudo usermod -aG docker ubuntu

# Log out and back in
exit
```

### Step 4: Transfer Files to EC2

From your local machine:
```powershell
# Using SCP
scp -i "path\to\key.pem" app.py ubuntu@<EC2_PUBLIC_IP>:~/
scp -i "path\to\key.pem" best.h5 ubuntu@<EC2_PUBLIC_IP>:~/
scp -i "path\to\key.pem" Dockerfile ubuntu@<EC2_PUBLIC_IP>:~/
scp -i "path\to\key.pem" requirements.txt ubuntu@<EC2_PUBLIC_IP>:~/
```

### Step 5: Build and Run on EC2

SSH back into EC2:
```bash
# Build image
docker build -t animal-disease-detector .

# Run container
docker run -d -p 8501:8501 --name animal-disease-app animal-disease-detector

# Check if running
docker ps
```

### Step 6: Access Application

Open browser: `http://<EC2_PUBLIC_IP>:8501`

### Step 7: Setup Auto-restart

```bash
# Create systemd service
sudo nano /etc/systemd/system/animal-disease.service
```

Add this content:
```ini
[Unit]
Description=Animal Disease Detection App
Requires=docker.service
After=docker.service

[Service]
Restart=always
ExecStart=/usr/bin/docker start -a animal-disease-app
ExecStop=/usr/bin/docker stop -t 2 animal-disease-app

[Install]
WantedBy=default.target
```

Enable service:
```bash
sudo systemctl enable animal-disease.service
sudo systemctl start animal-disease.service
```

---

## 🌐 Option 3: AWS App Runner (Easiest)

### Step 1: Push to ECR (same as ECS steps 1-3)

### Step 2: Create App Runner Service

1. Go to App Runner Console: https://console.aws.amazon.com/apprunner/
2. Click "Create service"
3. Source: Container registry → Amazon ECR
4. Select your image
5. Service settings:
   - Service name: `animal-disease-app`
   - Port: 8501
   - CPU: 1 vCPU
   - Memory: 2 GB

6. Click "Create & Deploy"

### Step 3: Access Application

Once deployed, App Runner provides a URL:
`https://xxxxx.us-east-1.awsapprunner.com`

---

## 💰 Cost Estimates (Monthly - US East)

### ECS Fargate (1 task, 24/7)
- 1 vCPU, 2GB RAM: ~$30/month
- Data transfer: ~$5-10/month
- **Total: ~$35-40/month**

### EC2 (t3.medium, 24/7)
- Instance: ~$30/month
- Storage (30GB): ~$3/month
- Data transfer: ~$5-10/month
- **Total: ~$38-43/month**

### App Runner (1 instance)
- Provisioned: ~$51/month
- Request-based pricing on top
- **Total: ~$51-60/month**

---

## 🔒 Security Best Practices

### 1. Enable HTTPS

For production, use AWS Certificate Manager + Application Load Balancer:

```bash
# Create ALB in front of ECS/EC2
# Request SSL certificate from ACM
# Configure ALB to use HTTPS (443) → HTTP (8501)
```

### 2. Restrict Access

Update security group to limit IP ranges:
```bash
# Instead of 0.0.0.0/0, use specific IP ranges
# Example: Only from your organization
```

### 3. Use Environment Variables

Store sensitive data in AWS Secrets Manager:
```python
# In app.py, retrieve secrets instead of hardcoding
import boto3
```

### 4. Enable CloudWatch Logs

Monitor application logs in CloudWatch for debugging.

---

## 🐛 Troubleshooting

### Issue: Docker build fails
**Solution:**
```powershell
# Clear Docker cache
docker system prune -a

# Rebuild
docker build --no-cache -t animal-disease-detector .
```

### Issue: Container runs but app not accessible
**Solution:**
```bash
# Check container logs
docker logs <container_id>

# Check if port is exposed
docker ps
```

### Issue: Out of memory on EC2
**Solution:**
- Upgrade to t3.large (2 vCPU, 8GB RAM)
- Or use ECS Fargate with 4GB RAM task

### Issue: Slow model loading
**Solution:**
- Use Amazon EFS to store model
- Or bake model into Docker image (current approach)

### Issue: AWS CLI authentication fails
**Solution:**
```powershell
# Reconfigure AWS CLI
aws configure

# Or use temporary credentials
aws sts get-session-token
```

---

## 📊 Monitoring & Maintenance

### View Logs (ECS)
```bash
# Via AWS Console: CloudWatch → Log Groups → /ecs/animal-disease-task
```

### View Logs (EC2)
```bash
# SSH into EC2
docker logs animal-disease-app

# Follow logs in real-time
docker logs -f animal-disease-app
```

### Update Application
```bash
# Build new image
docker build -t animal-disease-detector:v2 .

# Push to ECR
docker tag animal-disease-detector:v2 <ECR_URI>:v2
docker push <ECR_URI>:v2

# Update ECS task definition with new image
# Deploy new revision
```

---

## 🎯 Recommended Approach for You

Based on your use case, I recommend:

### For Development/Testing:
**EC2 (Option 2)** - Simple, direct, easy to debug

### For Production:
**ECS Fargate (Option 1)** - Scalable, managed, cost-effective

### For Quick Demo:
**App Runner (Option 3)** - Fastest deployment, automatic HTTPS

---

## 📞 Support Resources

- AWS Documentation: https://docs.aws.amazon.com/
- Docker Documentation: https://docs.docker.com/
- Streamlit Documentation: https://docs.streamlit.io/

---

## 🚀 Quick Start Command Summary

```powershell
# Local Testing
docker build -t animal-disease-detector .
docker run -p 8501:8501 animal-disease-detector

# AWS ECR Push
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <ACCOUNT_ID>.dkr.ecr.us-east-1.amazonaws.com
docker tag animal-disease-detector:latest <ACCOUNT_ID>.dkr.ecr.us-east-1.amazonaws.com/animal-disease-detector:latest
docker push <ACCOUNT_ID>.dkr.ecr.us-east-1.amazonaws.com/animal-disease-detector:latest
```

---

**Good luck with your deployment! 🎉**
