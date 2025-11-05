import os
import subprocess
import shutil
import time
import uuid
import logging
import platform
from flask import Flask, render_template, request, send_file, jsonify, send_from_directory
from werkzeug.utils import secure_filename

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max file size
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['OUTPUT_FOLDER'] = 'outputs'

# Ensure directories exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['OUTPUT_FOLDER'], exist_ok=True)

# Check if LibreOffice is available
def check_libreoffice():
    """Check if LibreOffice is installed and accessible"""
    try:
        # Try to find soffice in common locations
        possible_paths = [
            '/usr/bin/soffice',
            '/usr/local/bin/soffice',
            'soffice'  # In PATH
        ]
        
        for path in possible_paths:
            try:
                result = subprocess.run(
                    [path, '--version'],
                    capture_output=True,
                    text=True,
                    timeout=5
                )
                if result.returncode == 0:
                    logger.info(f"LibreOffice found at: {path}")
                    logger.info(f"LibreOffice version: {result.stdout.strip()}")
                    return path
            except (subprocess.TimeoutExpired, FileNotFoundError, Exception) as e:
                continue
        
        logger.error("LibreOffice (soffice) not found in any expected location")
        return None
    except Exception as e:
        logger.error(f"Error checking LibreOffice: {str(e)}")
        return None

# Find LibreOffice path at startup
LIBREOFFICE_PATH = check_libreoffice()
# Determine if xvfb-run should be used (on Linux, if available or explicitly enabled)
USE_XVFB = os.environ.get('USE_XVFB', 'auto')  # 'auto' | '1' | '0'
if USE_XVFB == 'auto':
    is_linux = platform.system() == 'Linux'
    xvfb_available = shutil.which('xvfb-run') is not None
    USE_XVFB = is_linux and xvfb_available
    logger.info(f"Auto-detecting xvfb usage: platform={platform.system()}, xvfb-run available={xvfb_available}, will use xvfb={USE_XVFB}")
else:
    USE_XVFB = USE_XVFB == '1'
    logger.info(f"xvfb usage explicitly set to: {USE_XVFB}")

if not LIBREOFFICE_PATH:
    logger.warning("LibreOffice not found! Conversion will fail.")
else:
    logger.info(f"LibreOffice ready. xvfb-run will be used: {USE_XVFB}")

ALLOWED_EXTENSIONS = {'ppt', 'pptx'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    # Log LibreOffice status
    if LIBREOFFICE_PATH:
        logger.info("LibreOffice is available and ready")
    else:
        logger.warning("LibreOffice is not available - conversions will fail")
    return render_template('index.html')

# Serve assets through /assets to match template paths if needed
@app.route('/assets/<path:filename>')
def assets(filename: str):
    return send_from_directory(os.path.join('static', 'assets'), filename)

@app.route('/health')
def health():
    """Health check endpoint"""
    status = {
        'status': 'healthy',
        'libreoffice_available': LIBREOFFICE_PATH is not None,
        'libreoffice_path': LIBREOFFICE_PATH,
        'platform': platform.system(),
        'xvfb_available': shutil.which('xvfb-run') is not None,
        'use_xvfb': USE_XVFB
    }
    return jsonify(status)

@app.route('/convert', methods=['POST'])
def convert():
    try:
        # Check if file is in request
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        
        # Check if file is selected
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Validate file type
        if not allowed_file(file.filename):
            return jsonify({'error': 'Please upload a valid PowerPoint file (.ppt or .pptx).'}), 400
        
        # Generate unique IDs for this conversion
        unique_id = str(uuid.uuid4())
        original_filename = secure_filename(file.filename)
        input_path = os.path.join(app.config['UPLOAD_FOLDER'], f"{unique_id}_{original_filename}")
        output_path = os.path.join(app.config['OUTPUT_FOLDER'], f"{unique_id}.pdf")
        
        # Save uploaded file
        file.save(input_path)
        
        try:
            # Check if LibreOffice is available
            if not LIBREOFFICE_PATH:
                raise Exception("LibreOffice is not installed or not accessible")
            
            # Set environment variables for LibreOffice
            env = os.environ.copy()
            env['HOME'] = '/tmp'
            env['LIBREOFFICE_USER_PROFILE'] = '/tmp/lo_profile'
            env['SAL_USE_VCLPLUGIN'] = 'gen'
            env['SAL_DISABLE_OPENCL'] = '1'  # Disable OpenCL for headless
            
            # Ensure profile directory exists and has correct permissions
            profile_dir = '/tmp/lo_profile'
            os.makedirs(profile_dir, exist_ok=True)
            os.chmod(profile_dir, 0o777)
            
            logger.info(f"Converting file: {input_path}")
            logger.info(f"Output directory: {app.config['OUTPUT_FOLDER']}")
            
            # Build command: prefer xvfb-run on Linux; otherwise run soffice directly
            base_cmd = [
                LIBREOFFICE_PATH,
                '--headless',
                '--invisible',
                '--nodefault',
                '--nolockcheck',
                '--nologo',
                '--norestore',
                '--nofirststartwizard',
                '--convert-to', 'pdf',
                '--outdir', app.config['OUTPUT_FOLDER'],
                input_path
            ]

            if USE_XVFB:
                cmd = [
                    'xvfb-run',
                    '-a',  # Auto-servernum
                    '--server-args=-screen 0 1024x768x24'  # Screen configuration
                ] + base_cmd
                logger.info("Using xvfb-run for virtual display (required for headless LibreOffice on Linux)")
            else:
                cmd = base_cmd
                logger.info("Running LibreOffice directly (no virtual display)")
            
            logger.info(f"Running command: {' '.join(cmd)}")
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=120,
                env=env,
                cwd='/tmp'
            )
            
            logger.info(f"LibreOffice return code: {result.returncode}")
            if result.stdout:
                logger.info(f"LibreOffice stdout: {result.stdout}")
            if result.stderr:
                logger.warning(f"LibreOffice stderr: {result.stderr}")
            
            if result.returncode != 0:
                error_msg = f"LibreOffice conversion failed (exit code {result.returncode})"
                if result.stderr:
                    error_msg += f": {result.stderr}"
                if result.stdout:
                    error_msg += f" Output: {result.stdout}"
                logger.error(error_msg)
                raise Exception(error_msg)
            
            # Wait a moment for LibreOffice to finish writing the file
            time.sleep(1)
            
            # List all files in output directory for debugging
            all_files = os.listdir(app.config['OUTPUT_FOLDER'])
            logger.info(f"Files in output directory: {all_files}")
            
            # Find the generated PDF (LibreOffice creates a file with the same base name but .pdf extension)
            ppt_filename_base = os.path.splitext(original_filename)[0]
            # Try multiple possible names
            possible_names = [
                f"{ppt_filename_base}.pdf",
                f"{unique_id}_{ppt_filename_base}.pdf",
                f"{original_filename}.pdf",
                f"{os.path.basename(input_path)}.pdf"
            ]
            
            generated_pdf = None
            for name in possible_names:
                candidate = os.path.join(app.config['OUTPUT_FOLDER'], name)
                if os.path.exists(candidate):
                    generated_pdf = candidate
                    logger.info(f"Found PDF at: {candidate}")
                    break
            
            # If not found by name, try to find any PDF file that might have been created
            if not generated_pdf:
                pdf_files = [f for f in os.listdir(app.config['OUTPUT_FOLDER']) 
                           if f.endswith('.pdf') and os.path.isfile(os.path.join(app.config['OUTPUT_FOLDER'], f))]
                if pdf_files:
                    logger.info(f"Found PDF files: {pdf_files}")
                    # Get the most recently created PDF
                    newest_pdf = max(pdf_files, 
                                  key=lambda f: os.path.getctime(os.path.join(app.config['OUTPUT_FOLDER'], f)))
                    generated_pdf = os.path.join(app.config['OUTPUT_FOLDER'], newest_pdf)
                    logger.info(f"Using most recent PDF: {newest_pdf}")
                else:
                    raise Exception("PDF file was not generated. LibreOffice may have failed silently.")
            
            # Move/rename the generated PDF to our unique ID
            if generated_pdf and generated_pdf != output_path:
                logger.info(f"Moving PDF from {generated_pdf} to {output_path}")
                shutil.move(generated_pdf, output_path)
            
            if not os.path.exists(output_path):
                raise Exception(f"PDF file was not created at expected path: {output_path}")
            
            logger.info(f"Conversion successful! PDF created at: {output_path}")
            
            # Return success response with download URL
            return jsonify({
                'success': True,
                'download_url': f'/download/{unique_id}',
                'filename': os.path.splitext(original_filename)[0] + '.pdf'
            })
            
        finally:
            # Clean up uploaded file
            if os.path.exists(input_path):
                os.remove(input_path)
    
    except subprocess.TimeoutExpired:
        logger.error("Conversion timeout")
        if 'input_path' in locals() and os.path.exists(input_path):
            os.remove(input_path)
        return jsonify({'error': 'Conversion timeout. The file may be too large or complex.'}), 500
    except Exception as e:
        # Clean up on error
        if 'input_path' in locals() and os.path.exists(input_path):
            try:
                os.remove(input_path)
            except:
                pass
        if 'output_path' in locals() and os.path.exists(output_path):
            try:
                os.remove(output_path)
            except:
                pass
        
        error_message = str(e)
        logger.error(f"Conversion error: {error_message}")
        logger.exception("Full error traceback:")
        
        # Return a more helpful error message
        return jsonify({
            'error': 'Conversion failed. Please try again.',
            'details': error_message if app.debug else None
        }), 500

@app.route('/download/<unique_id>')
def download(unique_id):
    try:
        pdf_path = os.path.join(app.config['OUTPUT_FOLDER'], f"{unique_id}.pdf")
        
        if not os.path.exists(pdf_path):
            return jsonify({'error': 'File not found'}), 404
        
        return send_file(pdf_path, as_attachment=True, download_name='converted.pdf')
    
    except Exception as e:
        print(f"Download error: {str(e)}")
        return jsonify({'error': 'Download failed'}), 500

# Cleanup function to remove old files periodically
def cleanup_old_files():
    import time
    current_time = time.time()
    max_age = 3600  # 1 hour
    
    for folder in [app.config['UPLOAD_FOLDER'], app.config['OUTPUT_FOLDER']]:
        for filename in os.listdir(folder):
            file_path = os.path.join(folder, filename)
            try:
                if os.path.isfile(file_path):
                    file_age = current_time - os.path.getctime(file_path)
                    if file_age > max_age:
                        os.remove(file_path)
            except Exception as e:
                print(f"Error cleaning up {file_path}: {e}")

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)


