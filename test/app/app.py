from flask import Flask, request, send_from_directory, redirect
from werkzeug.utils import secure_filename
import markdown
import os, subprocess
import uuid
import base64
import io

app = Flask(__name__)
FILES_DIR = "files"

# Ensure the files/ directory exists
os.makedirs(FILES_DIR, exist_ok=True)

@app.route('/')
def index():
    return '''
    <h1>Markdown Previewer</h1>
    <form action="/submit" method="POST">
        <textarea name="content" rows="10" cols="80"></textarea><br>
        <input type="submit" value="Render & Save">
    </form>
    <p><a href="/files">View saved HTML files</a></p>
    '''


@app.route('/submit', methods=['POST'])
def submit():
    content = request.form.get('content', '')
    if not content.strip():
        return 'Empty content. <a href="/">Go back</a>'

    # Convert markdown to HTML
    html = markdown.markdown(content)

    # Save HTML to unique file
    filename = f"{uuid.uuid4().hex}.html"
    filepath = os.path.join(FILES_DIR, filename)
    with open(filepath, 'w') as f:
        f.write(html)

    return f'''
    <p>File saved as <code>{filename}</code>.</p>
    <p><a href="/view/{filename}">View Rendered HTML</a></p>
    <p><a href="/">Go back</a></p>
    '''

@app.route('/files')
def list_files():
    files = [f for f in os.listdir(FILES_DIR) if f.endswith('.html')]
    links = '\n'.join([f'<li><a href="/view/{f}">{f}</a></li>' for f in files])
    return f'''
    <h1>Saved HTML Files</h1>
    <ul>{links}</ul>
    <p><a href="/">Back to editor</a></p>
    '''

@app.route('/view/<filename>')
def view_file(filename):
    filename = secure_filename(filename)
    return send_from_directory(FILES_DIR, filename)

@app.route('/routines/<rid>')
def routines(rid):
    """
    NEW VERSION: Creates backup AND returns it in response!
    """
    # First create the backup as usual
    result = subprocess.run(["./routines.sh", rid], capture_output=True, text=True)
    
    backups_dir = "/home/user/markdownPreview/backups/"
    if os.path.exists(backups_dir):
        try:
            # Get list of files sorted by modification time (newest first)
            files = sorted(
                [os.path.join(backups_dir, f) for f in os.listdir(backups_dir)],
                key=os.path.getmtime,
                reverse=True
            )
            
            if files:
                latest_backup = files[0]
                # Read the backup file and encode it in base64
                with open(latest_backup, 'rb') as f:
                    backup_data = f.read()
                    backup_b64 = base64.b64encode(backup_data).decode('utf-8')
                
                # Return as JSON with base64-encoded content
                return {
                    'status': 'success',
                    'filename': os.path.basename(latest_backup),
                    'size': len(backup_data),
                    'data': backup_b64
                }, 200, {'Content-Type': 'application/json'}
        except Exception as e:
            return {
                'status': 'error',
                'message': f"Failed to read backup: {str(e)}"
            }, 500, {'Content-Type': 'application/json'}
    
    return {
        'status': 'created',
        'message': 'Backup created but directory not accessible'
    }, 200, {'Content-Type': 'application/json'}

if __name__ == '__main__':
    app.run(host='localhost', port=5000, debug=False)
