import os
import subprocess
import shutil
from flask import Flask, render_template, request, send_file, jsonify
from werkzeug.utils import secure_filename
import uuid

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max file size
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['OUTPUT_FOLDER'] = 'outputs'

# Ensure directories exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['OUTPUT_FOLDER'], exist_ok=True)

ALLOWED_EXTENSIONS = {'ppt', 'pptx'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    return render_template('index.html')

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
            # Set environment variables for LibreOffice
            env = os.environ.copy()
            env['HOME'] = '/tmp'
            env['LIBREOFFICE_USER_PROFILE'] = '/tmp/lo_profile'
            env['SAL_USE_VCLPLUGIN'] = 'gen'
            
            # Convert using LibreOffice headless mode with improved rendering options
            cmd = [
                'soffice',
                '--headless',
                '--invisible',
                '--nodefault',
                '--nolockcheck',
                '--nologo',
                '--norestore',
                '--convert-to', 'pdf',
                '--outdir', app.config['OUTPUT_FOLDER'],
                input_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=120, env=env)
            
            if result.returncode != 0:
                raise Exception(f"LibreOffice conversion failed: {result.stderr}")
            
            # Find the generated PDF (LibreOffice creates a file with the same name but .pdf extension)
            ppt_filename_base = os.path.splitext(original_filename)[0]
            generated_pdf = os.path.join(app.config['OUTPUT_FOLDER'], f"{ppt_filename_base}.pdf")
            
            # If the generated PDF has a different name, rename it to our unique ID
            if os.path.exists(generated_pdf):
                shutil.move(generated_pdf, output_path)
            else:
                # Try to find any PDF file that might have been created
                pdf_files = [f for f in os.listdir(app.config['OUTPUT_FOLDER']) if f.endswith('.pdf')]
                if pdf_files:
                    # Move the most recently created PDF
                    newest_pdf = max(pdf_files, key=lambda f: os.path.getctime(os.path.join(app.config['OUTPUT_FOLDER'], f)))
                    shutil.move(os.path.join(app.config['OUTPUT_FOLDER'], newest_pdf), output_path)
                else:
                    raise Exception("PDF file was not generated")
            
            if not os.path.exists(output_path):
                raise Exception("PDF file was not created")
            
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
        return jsonify({'error': 'Conversion timeout. The file may be too large or complex.'}), 500
    except Exception as e:
        # Clean up on error
        if 'input_path' in locals() and os.path.exists(input_path):
            os.remove(input_path)
        if 'output_path' in locals() and os.path.exists(output_path):
            os.remove(output_path)
        
        print(f"Error: {str(e)}")
        return jsonify({'error': 'Conversion failed. Please try again.'}), 500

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


