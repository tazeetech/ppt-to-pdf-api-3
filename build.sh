#!/bin/bash
# Build script for Render.com deployment
# This script installs LibreOffice and all necessary dependencies

set -e  # Exit on any error

echo "Starting build process for PPT to PDF converter..."

# Update package lists
echo "Updating package lists..."
apt-get update -qq

# Install system dependencies required for LibreOffice
echo "Installing system dependencies..."
apt-get install -y --no-install-recommends \
    ca-certificates \
    gnupg \
    wget \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install Java runtime (required for LibreOffice)
echo "Installing Java runtime..."
apt-get update -qq && \
apt-get install -y --no-install-recommends \
    default-jre-headless \
    && rm -rf /var/lib/apt/lists/*

# Install LibreOffice and components
echo "Installing LibreOffice..."
apt-get update -qq && \
apt-get install -y --no-install-recommends \
    libreoffice \
    libreoffice-writer \
    libreoffice-calc \
    libreoffice-impress \
    libreoffice-java-common \
    && rm -rf /var/lib/apt/lists/*

# Install essential fonts
echo "Installing fonts..."
apt-get update -qq && \
apt-get install -y --no-install-recommends \
    fontconfig \
    fonts-liberation \
    fonts-dejavu-core \
    fonts-dejavu \
    fonts-opensymbol \
    && rm -rf /var/lib/apt/lists/*

# Install Xvfb and xauth for virtual display (optional but recommended)
echo "Installing Xvfb (virtual display)..."
apt-get update -qq && \
apt-get install -y --no-install-recommends \
    xvfb \
    xauth \
    || echo "Warning: Could not install xvfb (may not be available on this system)"

# Install additional graphics libraries for better compatibility
echo "Installing graphics libraries..."
apt-get update -qq && \
apt-get install -y --no-install-recommends \
    libcairo2 \
    libgdk-pixbuf2.0-0 \
    libgl1-mesa-glx \
    libglib2.0-0 \
    libxrender1 \
    libxext6 \
    libx11-6 \
    || echo "Warning: Some graphics libraries could not be installed"

# Create LibreOffice user profile directory with proper permissions
echo "Creating LibreOffice profile directory..."
mkdir -p /tmp/lo_profile
chmod -R 777 /tmp/lo_profile || true

# Refresh font cache
echo "Refreshing font cache..."
fc-cache -f -v || echo "Warning: Font cache refresh failed"

# Verify LibreOffice installation
echo "Verifying LibreOffice installation..."
if command -v soffice &> /dev/null; then
    SOFFICE_PATH=$(which soffice)
    echo "✓ LibreOffice found at: $SOFFICE_PATH"
    soffice --version || echo "Warning: Could not get LibreOffice version"
else
    echo "ERROR: LibreOffice (soffice) not found in PATH"
    echo "Checking common locations..."
    if [ -f "/usr/bin/soffice" ]; then
        echo "Found at /usr/bin/soffice"
    elif [ -f "/usr/local/bin/soffice" ]; then
        echo "Found at /usr/local/bin/soffice"
    else
        echo "ERROR: LibreOffice not found. Build may fail."
        exit 1
    fi
fi

# Check for xvfb-run
if command -v xvfb-run &> /dev/null; then
    echo "✓ xvfb-run is available"
else
    echo "⚠ xvfb-run not available (LibreOffice may still work in headless mode)"
fi

echo "Build process completed successfully!"

