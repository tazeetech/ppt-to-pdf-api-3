# PowerPoint to PDF Converter

A fully functional web-based PowerPoint to PDF converter tool built with Flask, LibreOffice, and Docker.

## Features

- Convert PowerPoint presentations (.ppt, .pptx) to PDF format
- Preserves slide layout and design
- Secure file processing with automatic cleanup
- Modern Bootstrap 5 UI with responsive design
- File size validation (max 50MB)
- Progress indication during conversion
- Docker containerization for easy deployment

## Requirements

- Docker and Docker Compose (for containerized deployment)
- OR Python 3.10+ and LibreOffice (for local development)

## Installation & Usage

### Using Docker (Recommended)

#### Option 1: Docker Compose (Easiest)

1. Run with docker-compose:
```bash
docker-compose up -d
```

2. Access the application:
Open your browser and navigate to `http://localhost:5000`

3. Stop the container:
```bash
docker-compose down
```

#### Option 2: Docker Build & Run

1. Build the Docker image:
```bash
docker build -t powerpoint-to-pdf .
```

2. Run the container:
```bash
docker run -d -p 5000:5000 --name ppt-converter powerpoint-to-pdf
```

3. Access the application:
Open your browser and navigate to `http://localhost:5000`

4. Stop the container:
```bash
docker stop ppt-converter
docker rm ppt-converter
```

### Local Development

1. Install LibreOffice on your system:
   - **Ubuntu/Debian**: `sudo apt-get install libreoffice`
   - **Windows**: Download from https://www.libreoffice.org/
   - **macOS**: `brew install --cask libreoffice`

2. Install Python dependencies:
```bash
pip install -r requirements.txt
```

3. Run the application:
```bash
python app.py
```

4. Access the application:
Open your browser and navigate to `http://localhost:5000`

## Project Structure

```
powerpoint-to-pdf/
├── app.py                 # Flask application with conversion logic
├── templates/
│   └── index.html         # Frontend UI template
├── static/
│   └── assets/
│       └── css/
│           └── style.css  # Custom styles
├── uploads/               # Temporary upload directory
├── outputs/               # Temporary output directory
├── requirements.txt       # Python dependencies
├── Dockerfile            # Docker configuration
├── docker-compose.yml     # Docker Compose configuration
├── .dockerignore         # Docker ignore file
├── .gitignore            # Git ignore file
└── README.md             # Documentation
```

## API Endpoints

- `GET /` - Serves the main HTML UI
- `POST /convert` - Accepts PowerPoint file and returns JSON with download URL
- `GET /download/<unique_id>` - Downloads the converted PDF file

## Error Handling

The application handles various error scenarios:
- Invalid file type (.ppt/.pptx only)
- File size exceeding 50MB limit
- Conversion failures
- Network errors

## Security Features

- File type validation
- Secure filename handling
- Automatic cleanup of temporary files
- Unique file naming to prevent conflicts
- File size restrictions

## Technologies Used

- **Backend**: Flask (Python)
- **File Conversion**: LibreOffice (headless mode)
- **Frontend**: Bootstrap 5, Font Awesome
- **Containerization**: Docker
- **Language**: Python 3.10

## Deployment on Render.com

This application can be deployed on Render.com. See [RENDER_DEPLOYMENT.md](RENDER_DEPLOYMENT.md) for detailed deployment instructions.

### Quick Render Deployment

1. **Using Docker (Recommended):**
   - Connect your Git repository to Render
   - Render will automatically detect the Dockerfile
   - Set environment variables as described in `RENDER_DEPLOYMENT.md`
   - Deploy!

2. **Using Buildpacks:**
   - Connect your Git repository to Render
   - Set build command: `chmod +x build.sh && ./build.sh && pip install -r requirements.txt`
   - Set start command: `python app.py`
   - Set environment variables and deploy

### Health Check

The application includes a health check endpoint at `/health` that reports:
- Service status
- LibreOffice availability
- Platform information
- xvfb availability

Visit `https://your-app.onrender.com/health` to check the service status.

## License

MIT License

## Support

For issues or questions, please contact the development team.

For Render deployment issues, see [RENDER_DEPLOYMENT.md](RENDER_DEPLOYMENT.md).

