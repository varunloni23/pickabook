# 🎯 AWS Deployment - Complete Setup

## 📋 What You Have

I've created a complete AWS deployment setup for you with:

1. **AWS_DEPLOYMENT.md** - Full deployment guide (all options)
2. **QUICK_AWS_DEPLOY.md** - 5-minute quick start
3. **deploy-aws.sh** - Automated deployment script
4. **.github/workflows/deploy.yml** - Auto-deploy on git push

---

## 🚀 Choose Your Path

### Option 1: Automated (Recommended) ⚡

**Time**: 5 minutes  
**Cost**: ~$127/month  
**Difficulty**: Easy

#### Steps:

1. **Push to GitHub**
   ```bash
   cd /Users/varunloni/Desktop/Richa
   git init
   git add .
   git commit -m "Initial commit"
   gh repo create photo-personalization --public --source=. --remote=origin --push
   ```

2. **Launch EC2**
   - Go to [EC2 Console](https://console.aws.amazon.com/ec2)
   - Click "Launch Instance"
   - Select: Ubuntu 22.04, t3.xlarge, 50GB storage
   - Security: Allow ports 22, 80, 8000
   - Launch!

3. **Run Deploy Script**
   ```bash
   ssh -i your-key.pem ubuntu@YOUR_EC2_IP
   wget https://raw.githubusercontent.com/YOUR_USERNAME/photo-personalization/main/deploy-aws.sh
   chmod +x deploy-aws.sh
   ./deploy-aws.sh https://github.com/YOUR_USERNAME/photo-personalization.git
   ```

4. **Deploy Frontend**
   ```bash
   cd /Users/varunloni/Desktop/Richa
   vercel --prod
   ```
   - Add env: `NEXT_PUBLIC_API_URL=http://YOUR_EC2_IP`

**Done!** Your app is live! 🎉

---

### Option 2: Manual Setup 🛠️

**Time**: 15 minutes  
**Cost**: Same  
**Difficulty**: Medium

Follow **AWS_DEPLOYMENT.md** → "EC2 Setup (Step-by-Step)" section

---

### Option 3: Docker on AWS 🐳

**Time**: 10 minutes  
**Cost**: Similar  
**Difficulty**: Medium

1. Push image to ECR
2. Use AWS App Runner or ECS
3. See **AWS_DEPLOYMENT.md** → "Option 4: AWS App Runner"

---

## 💰 Cost Breakdown

### Recommended Setup (Option 1):

| Service | Type | Cost/Month |
|---------|------|------------|
| Frontend | Vercel Free | $0 |
| Backend | EC2 t3.xlarge | $122 |
| Storage | 50GB EBS | $5 |
| **Total** | | **$127** |

### With GPU (for faster processing):

| Service | Type | Cost/Month |
|---------|------|------------|
| Frontend | Vercel Free | $0 |
| Backend | EC2 g4dn.xlarge | $378 |
| Storage | 50GB EBS | $5 |
| **Total** | | **$383** |

**💡 Save 70%**: Use Spot Instances!

---

## 🎯 What Happens When You Deploy

### Backend (EC2):
1. ✅ Installs Python 3.11 and dependencies
2. ✅ Clones your repository
3. ✅ Creates virtual environment
4. ✅ Installs all Python packages (~5-10 min)
5. ✅ Sets up systemd service (runs on boot)
6. ✅ Configures NGINX reverse proxy
7. ✅ Starts API at http://YOUR_IP:8000

### Frontend (Vercel):
1. ✅ Builds Next.js app
2. ✅ Deploys to global CDN
3. ✅ Provides HTTPS domain
4. ✅ Auto-deploys on git push

---

## 📊 After Deployment

### Your URLs:
- **Frontend**: https://your-project.vercel.app
- **Backend**: http://YOUR_EC2_IP
- **API Docs**: http://YOUR_EC2_IP/docs (FastAPI auto-docs)
- **Health Check**: http://YOUR_EC2_IP/health

### Monitoring:
```bash
# SSH into EC2
ssh -i your-key.pem ubuntu@YOUR_EC2_IP

# Check service status
sudo systemctl status photo-personalization

# View live logs
sudo journalctl -u photo-personalization -f

# Check resource usage
htop
```

### Update Code:
```bash
# On EC2
cd /home/ubuntu/photo-personalization
git pull
sudo systemctl restart photo-personalization
```

Or set up auto-deploy with GitHub Actions (already created in `.github/workflows/deploy.yml`)

---

## 🔐 Security Setup (Important!)

### 1. Add GitHub Secrets (for auto-deploy)

Go to GitHub → Settings → Secrets → Add:
- `EC2_HOST`: Your EC2 public IP
- `EC2_SSH_KEY`: Your private key content

### 2. Restrict Security Group

Update EC2 Security Group:
- Port 22: Only your IP (not 0.0.0.0/0)
- Port 8000: Only if needed directly
- Port 80: 0.0.0.0/0 (through NGINX)

### 3. Setup SSL (Optional but Recommended)

```bash
# SSH into EC2
sudo certbot --nginx -d yourdomain.com
```

---

## 🎨 Customization Options

### Change Instance Type:
Edit EC2 instance type in AWS Console:
- t3.xlarge → More CPU
- g4dn.xlarge → Add GPU
- t3.medium → Save money (slower)

### Add Auto-Scaling:
See **AWS_DEPLOYMENT.md** → "Option 3: Auto-Scaling Setup"

### Use Load Balancer:
For multiple instances, add AWS ALB

### Add S3 Storage:
Store processed images in S3 instead of local disk

---

## 📚 Documentation Files

| File | Purpose |
|------|---------|
| **QUICK_AWS_DEPLOY.md** | 5-min quick start guide |
| **AWS_DEPLOYMENT.md** | Complete deployment guide (all options) |
| **deploy-aws.sh** | Automated setup script |
| **.github/workflows/deploy.yml** | CI/CD auto-deployment |

---

## 🐛 Common Issues & Fixes

### Issue: Can't SSH into EC2
```bash
# Fix permissions
chmod 400 your-key.pem

# Check security group allows your IP
```

### Issue: Backend won't start
```bash
# Check logs
sudo journalctl -u photo-personalization -n 100

# Check if port in use
sudo lsof -i :8000
```

### Issue: Out of disk space
```bash
# Check space
df -h

# Clean up
docker system prune -a  # If using Docker
pip cache purge
```

### Issue: Out of memory
```bash
# Add swap
sudo fallocate -l 8G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab
```

### Issue: Models downloading slowly
First run downloads ~10GB of AI models. This is normal and happens once.

---

## ✅ Pre-Flight Checklist

Before deploying, make sure:

- [ ] Code is pushed to GitHub
- [ ] AWS account is set up
- [ ] AWS CLI is configured (`aws configure`)
- [ ] EC2 key pair is created
- [ ] Security group allows ports 22, 80, 8000
- [ ] You have your EC2 public IP
- [ ] Vercel account is ready

---

## 🎯 Quick Commands Reference

```bash
# Check EC2 status
aws ec2 describe-instances --instance-ids i-xxxxx

# SSH into EC2
ssh -i key.pem ubuntu@YOUR_IP

# View logs
sudo journalctl -u photo-personalization -f

# Restart service
sudo systemctl restart photo-personalization

# Update code
cd /home/ubuntu/photo-personalization && git pull
sudo systemctl restart photo-personalization

# Check API
curl http://YOUR_IP/health

# Deploy frontend
vercel --prod
```

---

## 🎉 You're Ready!

Everything is set up and ready to deploy. Choose your path above and follow the steps.

**Questions?** Check:
1. **QUICK_AWS_DEPLOY.md** - Fast setup
2. **AWS_DEPLOYMENT.md** - Detailed guide
3. Run `./deploy-aws.sh` - Automated setup

Good luck! 🚀
