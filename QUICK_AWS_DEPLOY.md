# 🚀 Quick AWS Deploy - 5 Minute Guide

**Fastest way to get your app running on AWS**

---

## Prerequisites ✅

- [ ] AWS Account
- [ ] AWS CLI installed (`brew install awscli`)
- [ ] GitHub repository with your code
- [ ] SSH key pair for EC2

---

## Step 1: Launch EC2 Instance (2 min)

### Via AWS Console:
1. Go to [EC2 Console](https://console.aws.amazon.com/ec2)
2. Click **"Launch Instance"**
3. Configure:
   - **Name**: PhotoPersonalization
   - **AMI**: Ubuntu Server 22.04 LTS
   - **Instance Type**: **t3.xlarge** (4 vCPU, 16GB RAM)
   - **Key pair**: Create new or select existing
   - **Storage**: **50 GB** gp3
   - **Security Group**: 
     - Port 22 (SSH) - Your IP
     - Port 80 (HTTP) - 0.0.0.0/0
     - Port 8000 (API) - 0.0.0.0/0
4. **Launch!**

---

## Step 2: Setup Application (3 min)

### SSH into your instance:
```bash
ssh -i your-key.pem ubuntu@YOUR_EC2_PUBLIC_IP
```

### Run deployment script:
```bash
# Download and run
wget https://raw.githubusercontent.com/YOUR_USERNAME/photo-personalization/main/deploy-aws.sh
chmod +x deploy-aws.sh
./deploy-aws.sh https://github.com/YOUR_USERNAME/photo-personalization.git
```

**That's it!** The script will:
- Install Python 3.11 and dependencies
- Clone your repository
- Setup virtual environment
- Install packages
- Create systemd service
- Configure NGINX
- Start the application

---

## Step 3: Deploy Frontend to Vercel (1 min)

```bash
# On your local machine
cd /Users/varunloni/Desktop/Richa
npm install -g vercel
vercel login
vercel --prod
```

### Add Environment Variable in Vercel:
- Variable: `NEXT_PUBLIC_API_URL`
- Value: `http://YOUR_EC2_PUBLIC_IP`

---

## ✅ You're Live!

- **Frontend**: https://your-project.vercel.app
- **Backend**: http://YOUR_EC2_PUBLIC_IP
- **Health Check**: http://YOUR_EC2_PUBLIC_IP/health

---

## 💰 Costs

| Item | Cost/Month |
|------|------------|
| Frontend (Vercel) | **$0** |
| EC2 t3.xlarge | **~$122** |
| Storage 50GB | **~$5** |
| **Total** | **~$127/month** |

**Save 70%**: Use Spot Instances instead of On-Demand!

---

## 🔧 Useful Commands

```bash
# Check status
sudo systemctl status photo-personalization

# View logs
sudo journalctl -u photo-personalization -f

# Restart
sudo systemctl restart photo-personalization

# Update code
cd /home/ubuntu/photo-personalization
git pull
sudo systemctl restart photo-personalization

# Check NGINX
sudo systemctl status nginx
sudo nginx -t
```

---

## 🔒 Optional: Add SSL (with domain)

```bash
# On EC2
sudo certbot --nginx -d yourdomain.com
```

Then update Vercel env to `https://yourdomain.com`

---

## 🎯 Manual Deploy (Without Script)

If you prefer manual setup:

```bash
# 1. Update system
sudo apt update && sudo apt upgrade -y

# 2. Install dependencies
sudo apt install -y python3.11 python3.11-venv python3-pip git \
  libgl1 libglib2.0-0 libsm6 libxext6 libxrender-dev libgomp1

# 3. Clone repo
git clone YOUR_REPO_URL
cd photo-personalization/backend

# 4. Setup Python
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 5. Create directories
mkdir -p uploads outputs models

# 6. Run
python3 main.py
```

---

## 🐛 Troubleshooting

### Can't connect to EC2?
- Check Security Group allows port 22 from your IP
- Verify key pair permissions: `chmod 400 your-key.pem`

### Backend won't start?
```bash
sudo journalctl -u photo-personalization -n 50
```

### Out of memory?
```bash
# Add swap
sudo fallocate -l 8G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
```

---

## 📚 Full Documentation

See **AWS_DEPLOYMENT.md** for complete guide with:
- GPU instances setup
- Auto-scaling configuration
- S3 integration
- CloudWatch monitoring
- Load balancer setup
- And more!

---

## 🎉 That's It!

Your app is now running on AWS! 🚀

**Questions?** Check AWS_DEPLOYMENT.md for detailed instructions.
