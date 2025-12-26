# AWS Deployment Guide for MedMind AI (Hackathon)

## 🚀 Quick Deploy (5-10 minutes)

### Prerequisites
1. AWS Account (free tier works!)
2. AWS CLI installed: `winget install Amazon.AWSCLI`
3. Docker Desktop installed
4. Configure AWS CLI: `aws configure`

---

## Method 1: AWS App Runner (Recommended for Hackathon)

### Step 1: Push to ECR
```powershell
# Run the deployment script
.\deploy_aws.bat
```

### Step 2: Create App Runner Service (AWS Console)
1. Go to [AWS App Runner Console](https://console.aws.amazon.com/apprunner)
2. Click **"Create service"**
3. Source: **Container registry** → **Amazon ECR**
4. Browse and select your image
5. Configure:
   - **Service name**: `medmind-api`
   - **CPU**: 1 vCPU
   - **Memory**: 2 GB
   - **Port**: 8000
6. Add Environment Variable:
   - **GROQ_API_KEY**: `your_groq_api_key_here`
7. Click **"Create & deploy"**

Your API will be live at: `https://xxxxx.us-east-1.awsapprunner.com`

---

## Method 2: AWS Lightsail (Even Simpler)

### One-Click Container Deploy
1. Go to [AWS Lightsail](https://lightsail.aws.amazon.com)
2. Click **"Create instance"** → **"Containers"**
3. Upload your Docker image or connect GitHub
4. Set environment variables
5. Deploy!

**Cost**: ~$7/month (first 3 months free!)

---

## Frontend Deployment (S3 + CloudFront)

### Quick Commands:
```powershell
# Build frontend
cd frontend
npm run build

# Create S3 bucket
aws s3 mb s3://medmind-frontend-hackathon

# Enable static hosting
aws s3 website s3://medmind-frontend-hackathon --index-document index.html

# Upload files
aws s3 sync dist/ s3://medmind-frontend-hackathon --acl public-read

# Your frontend URL:
# http://medmind-frontend-hackathon.s3-website-us-east-1.amazonaws.com
```

---

## 🔧 Update Frontend API URL

Before building frontend, create `.env.production`:
```
VITE_API_URL=https://your-app-runner-url.awsapprunner.com
```

Then rebuild and redeploy:
```powershell
cd frontend
npm run build
aws s3 sync dist/ s3://medmind-frontend-hackathon --acl public-read
```

---

## ⚡ Super Quick Alternative: AWS Cloud9

If you want to demo from AWS directly:
1. Open AWS Cloud9 (cloud IDE)
2. Clone your repo
3. Run `pip install -r requirements.txt`
4. Run `uvicorn api:app --host 0.0.0.0 --port 8080`
5. Cloud9 gives you a preview URL automatically!

---

## 💰 Cost for Hackathon

| Service | Cost |
|---------|------|
| App Runner | Free tier: 1M requests/month |
| S3 | Free tier: 5GB storage |
| ECR | Free tier: 500MB storage |
| **Total** | **$0** (within free tier) |

---

## 🆘 Troubleshooting

### Docker build fails?
```powershell
docker build --no-cache -t medmind-api .
```

### AWS CLI not configured?
```powershell
aws configure
# Enter: Access Key, Secret Key, Region (us-east-1), Output (json)
```

### CORS errors?
Make sure your backend allows your frontend domain in `api.py`

---

## 📱 Demo URLs (After Deployment)

- **Backend API**: `https://xxxxx.us-east-1.awsapprunner.com`
- **Frontend**: `http://medmind-frontend-hackathon.s3-website-us-east-1.amazonaws.com`
- **API Docs**: `https://xxxxx.us-east-1.awsapprunner.com/docs`
