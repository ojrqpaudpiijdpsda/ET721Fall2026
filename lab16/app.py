import os
from flask import Flask, render_template, request, jsonify
import mysql.connector
from werkzeug.utils import secure_filename
app = Flask(__name__)
app.config['upload_folder'] = 'static/uploads'
app.config['max_content_length'] = 16 * 1024 * 1024
allowed_extensions = {'png','jpg','jpeg','gif'}
db_config = {
    'host':'localhost',
    'user':'flaskuser',
    'password':'password123',
    'database':'image_app'
}
def get_db_connection():
    return mysql.connector.connect(**db_config)
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.',1)[1].lower() in allowed_extensions
@app.route('/')
def index():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('select * from images order by uploaded_at desc')
    images = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('index.html', images = images)
    #conn = get_db_connection()
    #cursor = conn.cursor(dictionary=True)
    #cursor.execute("select * from images order by uploaded_at desc")

@app.route('/upload', methods=['POST'])
def upload_image():
    if 'image' not in request.files:
        return jsonify({'error': 'No file found'}), 400
    file = request.files['image']

    if file.filename == "":
        return jsonify({'error': 'No selected file'}), 400

    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('INSERT INTO images(filename) values(%s)', (filename,))
        conn.commit()
        cursor.close()
        conn.close()

        return jsonify({'message' : 'Image uploaded successfully'})

    return jsonify({'error' : 'Invalid file type!'}), 400

@app.route('/delete/<intLid>', methods=['DELETE'])
def delete_image(id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT filename FROM images WHERE id = %s', (id,))
    image = cursor.fetchone()

    filepath = os.path.join(app.config['UPLOAD_FOLDER'], image['filename'])
    if os.path.exists(filepath):
        os.remove(filepath)

    return jsonify({'message': 'Image deleted successfully'})
if __name__ =='__main__':
    app.run(debug=True)