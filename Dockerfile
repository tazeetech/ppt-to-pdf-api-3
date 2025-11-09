# Use Python 3.10 base image (Debian-based)
FROM python:3.10

# Set environment variables for headless operation
ENV PYTHONUNBUFFERED=1
ENV DEBIAN_FRONTEND=noninteractive
ENV LIBREOFFICE_USER_PROFILE=/tmp/lo_profile
ENV SAL_USE_VCLPLUGIN=gen
ENV SAL_DISABLE_OPENCL=1
ENV USE_XVFB=auto

# Install system dependencies
# Strategy: Install essential packages first, then LibreOffice (which pulls in most dependencies)
RUN echo "=== Installing system dependencies ===" && \
    # Update package lists with retry logic
    for i in 1 2 3; do \
        echo "Updating package lists (attempt $i)..." && \
        apt-get update && break || sleep 10; \
    done && \
    # Install essential packages first (required for apt to work properly)
    echo "Installing essential packages..." && \
    apt-get install -y --no-install-recommends \
        apt-transport-https \
        ca-certificates \
        gnupg \
        wget \
        curl \
    && \
    # Install LibreOffice and its core components
    # LibreOffice will automatically install most required dependencies
    echo "Installing LibreOffice..." && \
    apt-get install -y --no-install-recommends \
        libreoffice \
        libreoffice-writer \
        libreoffice-calc \
        libreoffice-impress \
        libreoffice-java-common \
        default-jre-headless \
    && \
    # Install virtual display server for headless operation
    echo "Installing Xvfb..." && \
    apt-get install -y --no-install-recommends \
        xvfb \
        xauth \
    && \
    # Install fonts
    echo "Installing fonts..." && \
    apt-get install -y --no-install-recommends \
        fontconfig \
        fonts-liberation \
        fonts-dejavu-core \
        fonts-opensymbol \
    && \
    # Clean up
    echo "Cleaning up..." && \
    rm -rf /var/lib/apt/lists/* && \
    apt-get clean && \
    echo "=== Package installation completed ==="

# Create LibreOffice user profile directory
RUN mkdir -p /tmp/lo_profile && \
    chmod -R 777 /tmp/lo_profile

# Refresh font cache
RUN fc-cache -f -v || echo "Font cache refresh had warnings (continuing anyway)"

# Verify LibreOffice installation
RUN echo "=== Verifying LibreOffice installation ===" && \
    if command -v soffice > /dev/null 2>&1; then \
        echo "✓ LibreOffice found at: $(which soffice)" && \
        soffice --version || echo "WARNING: Could not get version, but soffice exists"; \
    else \
        echo "ERROR: LibreOffice (soffice) not found!" && \
        echo "Searching for soffice in common locations..." && \
        find /usr -name soffice 2>/dev/null || echo "soffice not found in /usr" && \
        exit 1; \
    fi

# Set working directory
WORKDIR /app

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY . .

# Create necessary directories
RUN mkdir -p uploads outputs && \
    chmod -R 755 uploads outputs

# Expose port
EXPOSE 5000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:5000/health').read()" || exit 1

# Run the application
CMD ["python", "app.py"]
