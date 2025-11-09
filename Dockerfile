# Use Python 3.10 base image (non-slim for better package compatibility on Render.com)
FROM python:3.10

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV DEBIAN_FRONTEND=noninteractive
ENV LIBREOFFICE_USER_PROFILE=/tmp/lo_profile
ENV SAL_USE_VCLPLUGIN=gen
ENV SAL_DISABLE_OPENCL=1
ENV USE_XVFB=auto

# Update package lists and install basic utilities
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    ca-certificates \
    gnupg \
    wget \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install Java runtime (required for LibreOffice)
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    default-jre-headless \
    && rm -rf /var/lib/apt/lists/*

# Install LibreOffice - this will automatically pull in most dependencies
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    libreoffice \
    libreoffice-writer \
    libreoffice-calc \
    libreoffice-impress \
    libreoffice-java-common \
    && rm -rf /var/lib/apt/lists/*

# Install essential fonts
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    fontconfig \
    fonts-liberation \
    fonts-dejavu-core \
    fonts-dejavu \
    fonts-opensymbol \
    && rm -rf /var/lib/apt/lists/*

# Install Xvfb and xauth for virtual display (optional but recommended for headless LibreOffice)
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    xvfb \
    xauth \
    && rm -rf /var/lib/apt/lists/*

# Install additional graphics libraries for better compatibility
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    libcairo2 \
    libgdk-pixbuf2.0-0 \
    libgl1-mesa-glx \
    libglib2.0-0 \
    libxrender1 \
    libxext6 \
    libx11-6 \
    && rm -rf /var/lib/apt/lists/*

# Create LibreOffice user profile directory with proper permissions
RUN mkdir -p /tmp/lo_profile && \
    chmod -R 777 /tmp/lo_profile

# Refresh font cache
RUN fc-cache -f -v || true

# Verify LibreOffice installation and check path
RUN soffice --version || (echo "ERROR: LibreOffice not installed correctly" && exit 1) && \
    which soffice && \
    echo "LibreOffice found at: $(which soffice)"

# Set working directory
WORKDIR /app

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY . .

# Create necessary directories
RUN mkdir -p uploads outputs

# Expose port
EXPOSE 5000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:5000').read()" || exit 1

# Run the application
CMD ["python", "app.py"]
