# Quick Start Guide

## Prerequisites
- Docker Desktop installed and running
- OR Python 3.10+ and LibreOffice installed

## Quick Start with Docker Compose (Recommended)

1. **Start the application:**
   ```bash
   docker-compose up -d
   ```

2. **Access the application:**
   Open your browser: `http://localhost:5000`

3. **Stop the application:**
   ```bash
   docker-compose down
   ```

## Quick Start with Docker (Alternative)

1. **Build the image:**
   ```bash
   docker build -t powerpoint-to-pdf .
   ```

2. **Run the container:**
   ```bash
   docker run -d -p 5000:5000 --name ppt-converter powerpoint-to-pdf
   ```

3. **Access:** `http://localhost:5000`

4. **Stop:** 
   ```bash
   docker stop ppt-converter
   docker rm ppt-converter
   ```

## Quick Start (Local Development)

1. **Install LibreOffice:**
   - Ubuntu/Debian: `sudo apt-get install libreoffice`
   - Windows: Download from https://www.libreoffice.org/
   - macOS: `brew install --cask libreoffice`

2. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application:**
   ```bash
   python app.py
   ```

4. **Access:** `http://localhost:5000`

## Testing the Application

1. Open the application in your browser
2. Click "Select PowerPoint File" button
3. Choose a .ppt or .pptx file (max 50MB)
4. Click "Convert to PDF"
5. Wait for the progress bar to complete
6. Click "Download Result" to download the PDF

## Troubleshooting

### LibreOffice not found (Local development)
Make sure LibreOffice is installed and the `soffice` command is in your PATH.

### Docker build fails
Make sure Docker Desktop is running and you have sufficient disk space.

### Port 5000 already in use
Change the port in docker-compose.yml or use:
```bash
docker run -d -p 8080:5000 powerpoint-to-pdf
```
Then access at `http://localhost:8080`

