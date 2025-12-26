@echo off
REM AWS Deployment Script for MedMind AI - Hackathon Edition
REM Prerequisites: AWS CLI installed and configured

echo ========================================
echo MedMind AI - AWS Deployment Script
echo ========================================

REM Set your variables here
set AWS_REGION=us-east-1
set APP_NAME=medmind-api
set ECR_REPO=%APP_NAME%

REM Get AWS Account ID
for /f "tokens=*" %%i in ('aws sts get-caller-identity --query Account --output text') do set AWS_ACCOUNT_ID=%%i

echo.
echo AWS Account ID: %AWS_ACCOUNT_ID%
echo Region: %AWS_REGION%
echo.

REM Step 1: Create ECR Repository
echo [1/5] Creating ECR Repository...
aws ecr create-repository --repository-name %ECR_REPO% --region %AWS_REGION% 2>nul
if %errorlevel% neq 0 echo Repository might already exist, continuing...

REM Step 2: Login to ECR
echo [2/5] Logging into ECR...
aws ecr get-login-password --region %AWS_REGION% | docker login --username AWS --password-stdin %AWS_ACCOUNT_ID%.dkr.ecr.%AWS_REGION%.amazonaws.com

REM Step 3: Build Docker Image
echo [3/5] Building Docker Image...
docker build -t %APP_NAME% .

REM Step 4: Tag and Push Image
echo [4/5] Pushing Image to ECR...
docker tag %APP_NAME%:latest %AWS_ACCOUNT_ID%.dkr.ecr.%AWS_REGION%.amazonaws.com/%ECR_REPO%:latest
docker push %AWS_ACCOUNT_ID%.dkr.ecr.%AWS_REGION%.amazonaws.com/%ECR_REPO%:latest

echo.
echo ========================================
echo [5/5] Image pushed successfully!
echo ========================================
echo.
echo Next Steps:
echo 1. Go to AWS Console ^> App Runner
echo 2. Click "Create Service"
echo 3. Select "Container registry" ^> "Amazon ECR"
echo 4. Choose: %AWS_ACCOUNT_ID%.dkr.ecr.%AWS_REGION%.amazonaws.com/%ECR_REPO%:latest
echo 5. Add Environment Variable: GROQ_API_KEY = your_key
echo 6. Click "Create & Deploy"
echo.
echo Your API will be live in ~5 minutes!
echo ========================================

pause
