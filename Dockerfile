# Use Python 3.10 base image (non-slim for better package compatibility on Render.com)
FROM python:3.10

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV DEBIAN_FRONTEND=noninteractive
ENV LIBREOFFICE_USER_PROFILE=/tmp/lo_profile

# Update package lists
RUN apt-get update

# Install all system dependencies in a single layer
# This approach works better on cloud platforms like Render.com
RUN apt-get install -y --no-install-recommends \
    libreoffice \
    libreoffice-writer \
    libreoffice-calc \
    libreoffice-impress \
    libreoffice-java-common \
    default-jre-headless \
    fontconfig \
    fonts-liberation \
    fonts-dejavu \
    fonts-dejavu-core \
    fonts-opensymbol \
    fonts-urw-base35 \
    libcairo2 \
    libgdk-pixbuf2.0-0 \
    libgl1-mesa-glx \
    libglib2.0-0 \
    libgtk-3-0 \
    libxrender1 \
    libxext6 \
    libx11-6 \
    libxt6 \
    libxinerama1 \
    libxrandr2 \
    libasound2 \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Create LibreOffice user profile directory and refresh font cache
RUN mkdir -p /tmp/lo_profile && \
    chmod -R 777 /tmp/lo_profile && \
    fc-cache -f -v || true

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

# Health check (Render.com handles its own health checks, this is optional)
# Using port 5000 as default since healthcheck runs before PORT env var is available
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:5000').read()" || exit 1

# Run the application
CMD ["python", "app.py"]
