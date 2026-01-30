# AWS Deployment Script for Animal Disease Detection System
# This script automates the deployment to AWS ECR and ECS

param(
    [Parameter(Mandatory=$true)]
    [string]$AWSAccountId,
    
    [Parameter(Mandatory=$false)]
    [string]$Region = "us-east-1",
    
    [Parameter(Mandatory=$false)]
    [string]$RepositoryName = "animal-disease-detector"
)

Write-Host "🚀 AWS Deployment Script" -ForegroundColor Cyan
Write-Host "=========================" -ForegroundColor Cyan
Write-Host ""

# Validate AWS CLI is installed
Write-Host "🔍 Checking AWS CLI installation..." -ForegroundColor Yellow
try {
    $awsVersion = aws --version
    Write-Host "✅ AWS CLI found: $awsVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ AWS CLI not found! Please install AWS CLI first." -ForegroundColor Red
    Write-Host "Download from: https://aws.amazon.com/cli/" -ForegroundColor Yellow
    exit 1
}

# Validate Docker is running
Write-Host "🔍 Checking Docker..." -ForegroundColor Yellow
$dockerRunning = docker info 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Docker is not running! Please start Docker Desktop." -ForegroundColor Red
    exit 1
}
Write-Host "✅ Docker is running" -ForegroundColor Green
Write-Host ""

# Step 1: Create ECR Repository
Write-Host "📦 Step 1: Creating ECR Repository..." -ForegroundColor Cyan
$ecrUri = "$AWSAccountId.dkr.ecr.$Region.amazonaws.com/$RepositoryName"

aws ecr describe-repositories --repository-names $RepositoryName --region $Region 2>&1 | Out-Null
if ($LASTEXITCODE -ne 0) {
    Write-Host "Creating new repository: $RepositoryName" -ForegroundColor Yellow
    aws ecr create-repository --repository-name $RepositoryName --region $Region
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✅ Repository created successfully" -ForegroundColor Green
    } else {
        Write-Host "❌ Failed to create repository" -ForegroundColor Red
        exit 1
    }
} else {
    Write-Host "✅ Repository already exists" -ForegroundColor Green
}
Write-Host ""

# Step 2: Login to ECR
Write-Host "🔐 Step 2: Logging into ECR..." -ForegroundColor Cyan
aws ecr get-login-password --region $Region | docker login --username AWS --password-stdin $ecrUri
if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Successfully logged into ECR" -ForegroundColor Green
} else {
    Write-Host "❌ Failed to login to ECR" -ForegroundColor Red
    exit 1
}
Write-Host ""

# Step 3: Build Docker Image
Write-Host "🏗️  Step 3: Building Docker image..." -ForegroundColor Cyan
docker build -t $RepositoryName:latest .
if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Docker image built successfully" -ForegroundColor Green
} else {
    Write-Host "❌ Failed to build Docker image" -ForegroundColor Red
    exit 1
}
Write-Host ""

# Step 4: Tag Image
Write-Host "🏷️  Step 4: Tagging image..." -ForegroundColor Cyan
docker tag "${RepositoryName}:latest" "${ecrUri}:latest"
if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Image tagged successfully" -ForegroundColor Green
} else {
    Write-Host "❌ Failed to tag image" -ForegroundColor Red
    exit 1
}
Write-Host ""

# Step 5: Push to ECR
Write-Host "☁️  Step 5: Pushing image to ECR..." -ForegroundColor Cyan
Write-Host "This may take several minutes..." -ForegroundColor Yellow
docker push "${ecrUri}:latest"
if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Image pushed successfully to ECR" -ForegroundColor Green
} else {
    Write-Host "❌ Failed to push image" -ForegroundColor Red
    exit 1
}
Write-Host ""

# Summary
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "✅ DEPLOYMENT SUCCESSFUL!" -ForegroundColor Green
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "📝 Next Steps:" -ForegroundColor Yellow
Write-Host "1. Go to AWS ECS Console: https://console.aws.amazon.com/ecs/" -ForegroundColor White
Write-Host "2. Create a new cluster (Fargate)" -ForegroundColor White
Write-Host "3. Create a task definition using this image:" -ForegroundColor White
Write-Host "   $ecrUri:latest" -ForegroundColor Cyan
Write-Host "4. Create a service to run your task" -ForegroundColor White
Write-Host ""
Write-Host "📚 For detailed instructions, see DEPLOYMENT_GUIDE.md" -ForegroundColor Yellow
Write-Host ""
Write-Host "💰 Estimated monthly cost: ~$35-40 (1 task, 1vCPU, 2GB)" -ForegroundColor Yellow
