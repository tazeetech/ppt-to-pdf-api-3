# Render.com Deployment Guide

This guide explains how to deploy the PPT to PDF converter on Render.com.

## Prerequisites

- A Render.com account
- Your code pushed to a Git repository (GitHub, GitLab, or Bitbucket)

## Deployment Options

### Option 1: Using Docker (Recommended)

Render supports Docker deployments. If you use Docker, Render will automatically use your `Dockerfile`.

1. **Connect your repository to Render:**
   - Go to your Render dashboard
   - Click "New +" → "Web Service"
   - Connect your Git repository
   - Render will detect the Dockerfile automatically

2. **Configure the service:**
   - **Name**: ppt-to-pdf-converter (or your preferred name)
   - **Environment**: Docker
   - **Region**: Choose your preferred region
   - **Branch**: main (or your deployment branch)
   - **Root Directory**: (leave empty if root)
   - **Dockerfile Path**: Dockerfile (or leave empty if in root)

3. **Environment Variables:**
   Add these environment variables in Render's dashboard:
   - `PYTHONUNBUFFERED=1`
   - `PORT=5000` (Render will set this automatically, but you can set it explicitly)
   - `LIBREOFFICE_USER_PROFILE=/tmp/lo_profile`
   - `SAL_USE_VCLPLUGIN=gen`
   - `SAL_DISABLE_OPENCL=1`
   - `USE_XVFB=auto` (or `1` to force xvfb, `0` to disable)

4. **Deploy:**
   - Click "Create Web Service"
   - Render will build and deploy your application
   - Monitor the build logs to ensure LibreOffice installs correctly

### Option 2: Using Buildpacks (Without Docker)

If you're not using Docker, Render will use buildpacks. The `build.sh` script will automatically install LibreOffice.

1. **Connect your repository to Render:**
   - Go to your Render dashboard
   - Click "New +" → "Web Service"
   - Connect your Git repository

2. **Configure the service:**
   - **Name**: ppt-to-pdf-converter
   - **Environment**: Python 3
   - **Build Command**: `chmod +x build.sh && ./build.sh && pip install -r requirements.txt`
   - **Start Command**: `python app.py`
   - **Region**: Choose your preferred region

3. **Environment Variables:**
   Add the same environment variables as in Option 1.

4. **Health Check:**
   - Set the health check path to: `/health`

5. **Deploy:**
   - Click "Create Web Service"
   - Monitor the build logs

### Option 3: Using render.yaml (Infrastructure as Code)

If you have a `render.yaml` file in your repository, Render can use it for configuration.

1. **Push your code with render.yaml:**
   - The `render.yaml` file is already in the repository
   - Push your code to your Git repository

2. **Create a Blueprint:**
   - Go to Render dashboard
   - Click "New +" → "Blueprint"
   - Connect your repository
   - Render will detect and use the `render.yaml` file

3. **Review and Deploy:**
   - Review the service configuration
   - Click "Apply" to create the service

## Troubleshooting

### LibreOffice Not Found

If you see errors about LibreOffice not being found:

1. **Check build logs:**
   - Look for LibreOffice installation messages
   - Verify that `build.sh` ran successfully (if using buildpacks)
   - Verify that Dockerfile installed LibreOffice correctly (if using Docker)

2. **Verify LibreOffice installation:**
   - Check the `/health` endpoint: `https://your-app.onrender.com/health`
   - It should show `libreoffice_available: true`

3. **Check environment variables:**
   - Ensure all environment variables are set correctly
   - Pay special attention to `LIBREOFFICE_USER_PROFILE`

### Conversion Fails

If conversions are failing:

1. **Check application logs:**
   - Go to your service logs in Render dashboard
   - Look for error messages from LibreOffice

2. **Test with xvfb:**
   - Set `USE_XVFB=1` in environment variables
   - This forces the use of a virtual display

3. **Check file permissions:**
   - Ensure `/tmp/lo_profile` directory has write permissions
   - The application creates this automatically, but check logs if issues persist

4. **Check disk space:**
   - Render free tier has limited disk space
   - Ensure you have enough space for temporary files

### Build Timeout

If the build times out:

1. **Optimize Dockerfile:**
   - The Dockerfile is already optimized
   - Consider using a smaller base image if needed

2. **Use Docker caching:**
   - Render caches Docker layers
   - Subsequent builds should be faster

3. **Check build logs:**
   - LibreOffice installation can take several minutes
   - Be patient during the first build

### Health Check Fails

If the health check fails:

1. **Check the /health endpoint:**
   - Visit `https://your-app.onrender.com/health`
   - It should return JSON with service status

2. **Verify the application starts:**
   - Check the service logs
   - Look for startup errors

3. **Check port configuration:**
   - Render automatically sets the PORT environment variable
   - Ensure your application uses `os.environ.get('PORT', 5000)`

## Environment Variables Reference

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `PYTHONUNBUFFERED` | Disable Python output buffering | `1` | Recommended |
| `PORT` | Port to run the application | `5000` | Auto-set by Render |
| `LIBREOFFICE_USER_PROFILE` | LibreOffice user profile directory | `/tmp/lo_profile` | Recommended |
| `SAL_USE_VCLPLUGIN` | LibreOffice VCL plugin | `gen` | Recommended |
| `SAL_DISABLE_OPENCL` | Disable OpenCL | `1` | Recommended |
| `USE_XVFB` | Use xvfb for virtual display | `auto` | Optional |

## Monitoring

1. **Health Check Endpoint:**
   - Visit `/health` to check service status
   - Returns JSON with LibreOffice availability and system info

2. **Application Logs:**
   - Monitor logs in Render dashboard
   - Look for conversion errors and LibreOffice messages

3. **Metrics:**
   - Render provides basic metrics
   - Monitor CPU and memory usage

## Support

If you encounter issues:

1. Check the application logs in Render dashboard
2. Check the `/health` endpoint for system status
3. Review the build logs for installation issues
4. Ensure all environment variables are set correctly

## Notes

- Render free tier may have resource limits
- First build may take 10-15 minutes due to LibreOffice installation
- Subsequent builds are faster due to Docker layer caching
- The application automatically cleans up temporary files
- PDF files are stored temporarily and should be downloaded promptly

