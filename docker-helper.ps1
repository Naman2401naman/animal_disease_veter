# Animal Disease Detection - Docker Helper Script (PowerShell)
# Run this script to build and test your Docker container locally

Write-Host "🔬 Animal Disease Detection - Docker Helper" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

# Check if Docker is running
$dockerRunning = docker info 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Docker is not running! Please start Docker Desktop and try again." -ForegroundColor Red
    exit 1
}

# Build Docker image
Write-Host "📦 Building Docker image..." -ForegroundColor Yellow
docker build -t animal-disease-detector:latest .

if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Build successful!" -ForegroundColor Green
    Write-Host ""
    
    # Ask user if they want to run the container
    $runChoice = Read-Host "🚀 Do you want to run the container now? (y/n)"
    
    if ($runChoice -eq "y" -or $runChoice -eq "Y") {
        Write-Host "🏃 Starting container..." -ForegroundColor Yellow
        Write-Host "📱 Your app will be available at: http://localhost:8501" -ForegroundColor Cyan
        Write-Host "Press Ctrl+C to stop the container" -ForegroundColor Gray
        Write-Host ""
        docker run -p 8501:8501 animal-disease-detector:latest
    }
    else {
        Write-Host ""
        Write-Host "ℹ️  To run manually later, use:" -ForegroundColor Cyan
        Write-Host "   docker run -p 8501:8501 animal-disease-detector:latest" -ForegroundColor White
        Write-Host ""
        Write-Host "📚 Other useful commands:" -ForegroundColor Cyan
        Write-Host "   View running containers: docker ps" -ForegroundColor White
        Write-Host "   Stop container: docker stop <container_id>" -ForegroundColor White
        Write-Host "   View logs: docker logs <container_id>" -ForegroundColor White
    }
}
else {
    Write-Host "❌ Build failed! Please check the error messages above." -ForegroundColor Red
    exit 1
}
