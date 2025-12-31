# 🚀 AWS Deployment Guide

Complete guide to deploy your Photo Personalization app on AWS.

---

## 📋 Architecture Overview

- **Frontend**: Vercel (free, easiest) or AWS Amplify
- **Backend**: AWS EC2 with GPU (for AI models) or AWS Lambda (CPU fallback mode)
- **Storage**: AWS S3 for images
- **Database**: Not needed for this prototype

---

## Option 1: Quick Deploy (Recommended)

### Frontend on Vercel + Backend on AWS EC2

**This is the easiest and most cost-effective approach.**

---

## 🎯 Step 1: Deploy Frontend to Vercel (5 minutes)

### Prerequisites
- GitHub account
- Vercel account (sign up at vercel.com)

### Steps

1. **Push code to GitHub**
   ```bash
   cd /Users/varunloni/Desktop/Richa
   git init
   git add .
   git commit -m "Initial commit"
   gh repo create photo-personalization --public --source=. --remote=origin --push
   ```

2. **Deploy to Vercel**
   - Go to [vercel.com](https://vercel.com)
   - Click "Import Project"
   - Select your GitHub repository
   - Configure:
     - Framework: Next.js
     - Root Directory: `./`
     - Build Command: `npm run build`
     - Environment Variable: `NEXT_PUBLIC_API_URL` = `http://your-ec2-ip:8000` (add later)
   - Click "Deploy"

3. **Update API URL after EC2 setup**
   - In Vercel dashboard → Settings → Environment Variables
   - Update `NEXT_PUBLIC_API_URL` to your EC2 public IP
   - Redeploy

---

## 🖥️ Step 2: Deploy Backend to AWS EC2

### Option A: CPU-Only Instance (Cheaper, Slower)

**Instance Type**: t3.xlarge (4 vCPU, 16GB RAM)
**Cost**: ~$0.17/hour = ~$122/month
**Processing**: 2-5 minutes per image

### Option B: GPU Instance (Faster, More Expensive)

**Instance Type**: g4dn.xlarge (4 vCPU, 16GB RAM, 1 GPU)
**Cost**: ~$0.526/hour = ~$378/month
**Processing**: 5-10 seconds per image

---

## 🚀 EC2 Setup (Step-by-Step)

### 1. Launch EC2 Instance

```bash
# Using AWS CLI (install first: brew install awscli)
aws configure  # Enter your AWS credentials

# Launch instance (CPU)
aws ec2 run-instances \
  --image-id ami-0c55b159cbfafe1f0 \
  --instance-type t3.xlarge \
  --key-name your-key-name \
  --security-group-ids sg-xxxxxxxxx \
  --subnet-id subnet-xxxxxxxxx \
  --block-device-mappings '[{"DeviceName":"/dev/sda1","Ebs":{"VolumeSize":50}}]' \
  --tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=PhotoPersonalization}]'
```

Or use **AWS Console**:
1. Go to EC2 Dashboard
2. Click "Launch Instance"
3. Select **Ubuntu Server 22.04 LTS**
4. Instance type: **t3.xlarge** (or g4dn.xlarge for GPU)
5. Storage: **50 GB**
6. Security Group: Allow ports **22** (SSH) and **8000** (API)
7. Create/select key pair
8. Launch!

### 2. Configure Security Group

```bash
# Allow SSH
aws ec2 authorize-security-group-ingress \
  --group-id sg-xxxxxxxxx \
  --protocol tcp --port 22 --cidr 0.0.0.0/0

# Allow API (port 8000)
aws ec2 authorize-security-group-ingress \
  --group-id sg-xxxxxxxxx \
  --protocol tcp --port 8000 --cidr 0.0.0.0/0

# Allow HTTPS (optional, for SSL)
aws ec2 authorize-security-group-ingress \
  --group-id sg-xxxxxxxxx \
  --protocol tcp --port 443 --cidr 0.0.0.0/0
```

### 3. Connect to Instance

```bash
# Get public IP
aws ec2 describe-instances --instance-ids i-xxxxxxxxx \
  --query 'Reservations[0].Instances[0].PublicIpAddress'

# SSH into instance
ssh -i your-key.pem ubuntu@YOUR_EC2_PUBLIC_IP
```

### 4. Install Dependencies on EC2

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python 3.11
sudo apt install -y python3.11 python3.11-venv python3-pip

# Install system dependencies for OpenCV
sudo apt install -y \
  libgl1 \
  libglib2.0-0 \
  libsm6 \
  libxext6 \
  libxrender-dev \
  libgomp1 \
  git

# For GPU instances only (if using g4dn.xlarge)
# sudo apt install -y nvidia-driver-525
# sudo reboot  # Reboot after NVIDIA driver install
```

### 5. Deploy Application

```bash
# Clone your repository
git clone https://github.com/YOUR_USERNAME/photo-personalization.git
cd photo-personalization/backend

# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate

# Install Python packages
pip install -r requirements.txt

# Create directories
mkdir -p uploads outputs models

# Create .env file
cat > .env << EOF
USE_GPU=False
MODEL_CACHE_DIR=./models
MAX_UPLOAD_SIZE=10485760
EOF

# Test the server
python3 main.py
```

### 6. Setup as System Service (Keep Running)

```bash
# Create systemd service
sudo tee /etc/systemd/system/photo-personalization.service > /dev/null << EOF
[Unit]
Description=Photo Personalization API
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/photo-personalization/backend
Environment="PATH=/home/ubuntu/photo-personalization/backend/venv/bin"
ExecStart=/home/ubuntu/photo-personalization/backend/venv/bin/python3 main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# Start service
sudo systemctl daemon-reload
sudo systemctl enable photo-personalization
sudo systemctl start photo-personalization

# Check status
sudo systemctl status photo-personalization

# View logs
sudo journalctl -u photo-personalization -f
```

### 7. Setup NGINX (Optional - for SSL/Domain)

```bash
# Install NGINX
sudo apt install -y nginx certbot python3-certbot-nginx

# Configure NGINX
sudo tee /etc/nginx/sites-available/photo-personalization > /dev/null << EOF
server {
    listen 80;
    server_name YOUR_DOMAIN.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade \$http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host \$host;
        proxy_cache_bypass \$http_upgrade;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        
        # Increase timeouts for AI processing
        proxy_connect_timeout 300s;
        proxy_send_timeout 300s;
        proxy_read_timeout 300s;
    }
}
EOF

# Enable site
sudo ln -s /etc/nginx/sites-available/photo-personalization /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx

# Get SSL certificate (if you have a domain)
sudo certbot --nginx -d YOUR_DOMAIN.com
```

---

## 🔧 Update Frontend to Use EC2 Backend

### In Vercel Dashboard:

1. Go to your project → Settings → Environment Variables
2. Update `NEXT_PUBLIC_API_URL`:
   - Without domain: `http://YOUR_EC2_PUBLIC_IP:8000`
   - With domain: `https://YOUR_DOMAIN.com`
3. Redeploy from Deployments tab

---

## 💰 Cost Estimation

### Monthly Costs:

| Service | Instance | Cost |
|---------|----------|------|
| **Frontend** | Vercel Free | $0 |
| **Backend (CPU)** | t3.xlarge | ~$122/month |
| **Backend (GPU)** | g4dn.xlarge | ~$378/month |
| **Storage** | 50GB EBS | ~$5/month |
| **Data Transfer** | First 1TB | Free |
| **Total (CPU)** | | **~$127/month** |
| **Total (GPU)** | | **~$383/month** |

**Pro Tip**: Use **Spot Instances** to save 70%+ on EC2 costs!

---

## Option 2: Serverless Deploy (AWS Lambda + API Gateway)

**Best for**: Low traffic, cost optimization
**Not recommended**: Lambda has 15-minute timeout, may not work with large models

### Quick Setup

```bash
# Install Serverless Framework
npm install -g serverless

# Create serverless.yml in backend folder
cd backend
cat > serverless.yml << EOF
service: photo-personalization

provider:
  name: aws
  runtime: python3.11
  region: us-east-1
  timeout: 900  # 15 minutes max
  memorySize: 3008  # Max memory
  environment:
    USE_GPU: false

functions:
  personalize:
    handler: lambda_handler.handler
    events:
      - http:
          path: api/personalize
          method: post
          cors: true

plugins:
  - serverless-python-requirements

custom:
  pythonRequirements:
    dockerizePip: true
EOF

# Deploy
serverless deploy
```

**Note**: This may not work well due to model size (~10GB) and processing time.

---

## Option 3: AWS Elastic Beanstalk (Easiest AWS Option)

### Steps:

1. **Install EB CLI**
   ```bash
   pip install awsebcli
   ```

2. **Initialize**
   ```bash
   cd /Users/varunloni/Desktop/Richa/backend
   eb init -p python-3.11 photo-personalization-backend
   ```

3. **Create Environment**
   ```bash
   eb create production-env --instance-type t3.xlarge
   ```

4. **Deploy**
   ```bash
   eb deploy
   ```

5. **Get URL**
   ```bash
   eb status
   ```

---

## Option 4: AWS App Runner (Container-Based)

### Prerequisites
- Docker installed
- AWS CLI configured

### Steps:

1. **Build and Push Docker Image to ECR**
   ```bash
   # Create ECR repository
   aws ecr create-repository --repository-name photo-personalization-backend

   # Login to ECR
   aws ecr get-login-password --region us-east-1 | \
     docker login --username AWS --password-stdin \
     YOUR_ACCOUNT_ID.dkr.ecr.us-east-1.amazonaws.com

   # Build image
   cd /Users/varunloni/Desktop/Richa
   docker build -t photo-personalization-backend -f backend/Dockerfile backend/

   # Tag and push
   docker tag photo-personalization-backend:latest \
     YOUR_ACCOUNT_ID.dkr.ecr.us-east-1.amazonaws.com/photo-personalization-backend:latest
   
   docker push YOUR_ACCOUNT_ID.dkr.ecr.us-east-1.amazonaws.com/photo-personalization-backend:latest
   ```

2. **Create App Runner Service**
   - Go to AWS App Runner Console
   - Click "Create service"
   - Source: Container registry → ECR
   - Select your image
   - Configure:
     - Port: 8000
     - Memory: 4 GB
     - vCPU: 2
     - Environment variables: `USE_GPU=False`
   - Create & Deploy!

---

## 🔐 Security Best Practices

1. **Use Environment Variables**
   ```bash
   # On EC2, add to .env
   SECRET_KEY=your-secret-key
   AWS_ACCESS_KEY_ID=xxx
   AWS_SECRET_ACCESS_KEY=xxx
   ```

2. **Setup CloudWatch Monitoring**
   ```bash
   # Install CloudWatch agent
   wget https://s3.amazonaws.com/amazoncloudwatch-agent/ubuntu/amd64/latest/amazon-cloudwatch-agent.deb
   sudo dpkg -i amazon-cloudwatch-agent.deb
   ```

3. **Enable HTTPS**
   - Use AWS Certificate Manager (ACM) for free SSL
   - Configure NGINX with SSL
   - Use AWS Load Balancer with HTTPS

4. **Restrict Security Group**
   - Only allow port 8000 from your frontend's IP
   - Use VPC for private networking

---

## 🎯 Recommended Setup for Production

### Best Balance (Cost vs Performance):

1. **Frontend**: Vercel (Free)
2. **Backend**: EC2 t3.xlarge with auto-scaling
3. **Load Balancer**: AWS ALB for multiple instances
4. **Storage**: S3 for processed images
5. **CDN**: CloudFront for faster delivery
6. **Monitoring**: CloudWatch + AWS X-Ray

**Monthly Cost**: ~$150-200

---

## 🚀 Quick Start Commands

```bash
# 1. Deploy Frontend to Vercel
cd /Users/varunloni/Desktop/Richa
vercel --prod

# 2. Deploy Backend to EC2 (after SSH)
git clone YOUR_REPO_URL
cd photo-personalization/backend
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 main.py

# 3. Setup systemd service (see above)

# 4. Test
curl http://YOUR_EC2_IP:8000/health
```

---

## 📊 Monitoring & Logs

```bash
# View application logs
sudo journalctl -u photo-personalization -f

# Monitor CPU/Memory
htop

# Check disk space
df -h

# View NGINX logs
sudo tail -f /var/log/nginx/access.log
sudo tail -f /var/log/nginx/error.log
```

---

## 🔄 Updates & Maintenance

```bash
# Pull latest code
cd /home/ubuntu/photo-personalization
git pull

# Restart service
sudo systemctl restart photo-personalization

# Check status
sudo systemctl status photo-personalization
```

---

## ❓ Troubleshooting

### Backend won't start
```bash
# Check logs
sudo journalctl -u photo-personalization -n 50

# Check if port is in use
sudo netstat -tulpn | grep 8000

# Check Python packages
source venv/bin/activate
pip list
```

### Out of memory
```bash
# Add swap space
sudo fallocate -l 8G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab
```

### Models not downloading
```bash
# Check disk space
df -h

# Manual download
cd models
huggingface-cli download stabilityai/stable-diffusion-xl-base-1.0
```

---

## 🎉 You're Done!

Your app should now be live at:
- **Frontend**: https://your-project.vercel.app
- **Backend**: http://YOUR_EC2_IP:8000

Test it out and enjoy! 🚀

---

## 📚 Additional Resources

- [AWS EC2 Documentation](https://docs.aws.amazon.com/ec2/)
- [Vercel Deployment Guide](https://vercel.com/docs)
- [NGINX Configuration](https://nginx.org/en/docs/)
- [AWS Cost Calculator](https://calculator.aws/)

---

## 💡 Pro Tips

1. **Use Spot Instances** for 70% savings on EC2
2. **Enable auto-scaling** for traffic spikes
3. **Use S3** for storing processed images
4. **Setup CloudWatch alarms** for monitoring
5. **Use Elastic IP** to keep same IP after restarts
6. **Backup regularly** using AMI snapshots
