#!/bin/bash

# AWS EC2 Deployment Script for Photo Personalization App
# Run this script AFTER SSH'ing into your EC2 instance

set -e  # Exit on error

echo "🚀 Starting Photo Personalization Deployment..."
echo ""

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Function to print colored output
print_info() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

# Check if running on Ubuntu
if [ ! -f /etc/lsb-release ]; then
    print_error "This script is designed for Ubuntu. Exiting."
    exit 1
fi

print_info "Updating system packages..."
sudo apt update && sudo apt upgrade -y
print_success "System updated"

print_info "Installing Python 3.11 and dependencies..."
sudo apt install -y \
    python3.11 \
    python3.11-venv \
    python3-pip \
    git \
    libgl1 \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    nginx \
    certbot \
    python3-certbot-nginx
print_success "Python and dependencies installed"

# Check if repo URL is provided
if [ -z "$1" ]; then
    print_error "Please provide your GitHub repository URL"
    echo "Usage: ./deploy-aws.sh https://github.com/username/repo.git"
    exit 1
fi

REPO_URL=$1
APP_DIR="/home/ubuntu/photo-personalization"

print_info "Cloning repository from $REPO_URL..."
if [ -d "$APP_DIR" ]; then
    print_info "Directory exists, pulling latest changes..."
    cd "$APP_DIR"
    git pull
else
    git clone "$REPO_URL" "$APP_DIR"
fi
print_success "Repository cloned"

print_info "Setting up Python virtual environment..."
cd "$APP_DIR/backend"
python3.11 -m venv venv
source venv/bin/activate
print_success "Virtual environment created"

print_info "Installing Python packages (this may take 5-10 minutes)..."
pip install --upgrade pip
pip install -r requirements.txt
print_success "Python packages installed"

print_info "Creating necessary directories..."
mkdir -p uploads outputs models
print_success "Directories created"

print_info "Creating .env file..."
cat > .env << EOF
USE_GPU=False
MODEL_CACHE_DIR=./models
MAX_UPLOAD_SIZE=10485760
PORT=8000
HOST=0.0.0.0
EOF
print_success ".env file created"

print_info "Setting up systemd service..."
sudo tee /etc/systemd/system/photo-personalization.service > /dev/null << EOF
[Unit]
Description=Photo Personalization API
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=$APP_DIR/backend
Environment="PATH=$APP_DIR/backend/venv/bin"
ExecStart=$APP_DIR/backend/venv/bin/python3 main.py
Restart=always
RestartSec=10
StandardOutput=append:/var/log/photo-personalization.log
StandardError=append:/var/log/photo-personalization-error.log

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable photo-personalization
print_success "Systemd service configured"

print_info "Starting application..."
sudo systemctl start photo-personalization
sleep 5

# Check if service is running
if sudo systemctl is-active --quiet photo-personalization; then
    print_success "Application is running!"
else
    print_error "Application failed to start. Check logs with: sudo journalctl -u photo-personalization -n 50"
    exit 1
fi

print_info "Configuring NGINX reverse proxy..."
sudo tee /etc/nginx/sites-available/photo-personalization > /dev/null << 'EOF'
server {
    listen 80;
    server_name _;

    client_max_body_size 20M;

    location / {
        proxy_pass http://localhost:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # Increase timeouts for AI processing
        proxy_connect_timeout 300s;
        proxy_send_timeout 300s;
        proxy_read_timeout 300s;
    }

    location /health {
        proxy_pass http://localhost:8000/health;
        access_log off;
    }
}
EOF

sudo ln -sf /etc/nginx/sites-available/photo-personalization /etc/nginx/sites-enabled/
sudo rm -f /etc/nginx/sites-enabled/default
sudo nginx -t
sudo systemctl restart nginx
print_success "NGINX configured and running"

# Get public IP
PUBLIC_IP=$(curl -s http://169.254.169.254/latest/meta-data/public-ipv4)

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
print_success "🎉 Deployment Complete!"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "📍 Your API is running at:"
echo "   http://$PUBLIC_IP"
echo "   http://$PUBLIC_IP/health (health check)"
echo ""
echo "📊 Useful commands:"
echo "   View logs:      sudo journalctl -u photo-personalization -f"
echo "   Check status:   sudo systemctl status photo-personalization"
echo "   Restart:        sudo systemctl restart photo-personalization"
echo "   Stop:           sudo systemctl stop photo-personalization"
echo ""
echo "🔧 Next steps:"
echo "   1. Update your Vercel frontend with this API URL:"
echo "      NEXT_PUBLIC_API_URL=http://$PUBLIC_IP"
echo ""
echo "   2. (Optional) Setup SSL with your domain:"
echo "      sudo certbot --nginx -d yourdomain.com"
echo ""
echo "   3. Test the API:"
echo "      curl http://$PUBLIC_IP/health"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
