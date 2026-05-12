import os
from flask import Flask, request, render_template, redirect, send_from_directory
from werkzeug.utils import secure_filename
from PIL import Image
from collections import Counter


app = Flask(__name__)

# Konfiguration
app.config['UPLOAD_FOLDER'] = 'uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}

# sicherstellen, dass Upload-Ordner existiert
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

#-------COLOR----------
def get_top_colors(filename):
    img = Image.open(filename).convert("RGB")

    pixels = list(img.getdata())

    color_counts = Counter(pixels)

    return color_counts.most_common(10)

def rgb2hex(r, g, b):
    return "#{:02x}{:02x}{:02x}".format(r, g, b)

#------FILE AND UPLOAD--------

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/', methods=['GET', 'POST'])
def upload_file():

    if request.method == 'POST':

        if 'file' not in request.files:
            return "No file part", 400

        file = request.files['file']

        if file.filename == '':
            return "No selected file", 400

        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)

            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(file_path)
            colors = get_top_colors(file_path)

            #hex_colors
            hex_colors = []

            for color, count in colors:
                hex_color = rgb2hex(*color)
                hex_colors.append(hex_color)

            return render_template("index.html", filename=filename, colors=hex_colors)

        return "Invalid file type", 400

    return render_template("index.html")

def load_img(filename):
    img = Image.open(os.path.join(app.config['UPLOAD_FOLDER'], filename))
    return img


@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)



if __name__ == '__main__':
    app.run(debug=True)