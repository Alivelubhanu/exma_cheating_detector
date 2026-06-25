from flask import Flask, render_template, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import nlp_engine
import os
import pytesseract
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///results.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'static/uploads'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

db = SQLAlchemy(app)

class AnalysisResult(db.Model):
    id              = db.Column(db.Integer, primary_key=True)
    student_name    = db.Column(db.String(100), default='Anonymous')
    subject         = db.Column(db.String(100), default='General')
    answer_text     = db.Column(db.Text, nullable=False)
    word_count      = db.Column(db.Integer)
    suspicion_score = db.Column(db.Integer)
    plagiarism_risk = db.Column(db.Integer)
    style_score     = db.Column(db.Integer)
    ai_score        = db.Column(db.Integer)
    verdict         = db.Column(db.String(30))
    signals         = db.Column(db.Text)
    report          = db.Column(db.Text)
    created_at      = db.Column(db.DateTime, default=datetime.utcnow)

with app.app_context():
    db.create_all()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/history')
def history():
    results = AnalysisResult.query.order_by(AnalysisResult.created_at.desc()).all()
    return render_template('history.html', results=results)

@app.route('/analyze', methods=['POST'])
def analyze():
    data         = request.get_json()
    text         = data.get('text', '').strip()
    student_name = data.get('student_name', 'Anonymous').strip() or 'Anonymous'
    subject      = data.get('subject', 'General').strip() or 'General'

    if len(text.split()) < 15:
        return jsonify({'error': 'Please provide at least 15 words.'}), 400

    result = nlp_engine.analyze(text)

    record = AnalysisResult(
        student_name    = student_name,
        subject         = subject,
        answer_text     = text,
        word_count      = result['word_count'],
        suspicion_score = result['suspicion_score'],
        plagiarism_risk = result['plagiarism_risk'],
        style_score     = result['style_score'],
        ai_score        = result['ai_score'],
        verdict         = result['verdict'],
        signals         = str(result['signals']),
        report          = result['report'],
    )
    db.session.add(record)
    db.session.commit()
    result['id'] = record.id
    return jsonify(result)

@app.route('/analyze-image', methods=['POST'])
def analyze_image():
    student_name = request.form.get('student_name', 'Anonymous')
    subject      = request.form.get('subject', 'General')

    if 'image' not in request.files:
        return jsonify({'error': 'No image uploaded.'}), 400

    file = request.files['image']
    if file.filename == '':
        return jsonify({'error': 'No file selected.'}), 400

    filename = 'upload_' + datetime.now().strftime('%Y%m%d_%H%M%S') + '_' + file.filename
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(filepath)

    try:
        import pytesseract
        from PIL import Image
        img  = Image.open(filepath)
        text = pytesseract.image_to_string(img).strip()
        if len(text.split()) < 10:
            return jsonify({'error': 'Could not extract enough text from the image. Please ensure the image contains clear readable text.'}), 400
    except ImportError:
        return jsonify({'error': 'OCR not installed. Run: pip install pytesseract pillow'}), 400

    result = nlp_engine.analyze(text)
    result['extracted_text'] = text

    record = AnalysisResult(
        student_name    = student_name,
        subject         = subject,
        answer_text     = text,
        word_count      = result['word_count'],
        suspicion_score = result['suspicion_score'],
        plagiarism_risk = result['plagiarism_risk'],
        style_score     = result['style_score'],
        ai_score        = result['ai_score'],
        verdict         = result['verdict'],
        signals         = str(result['signals']),
        report          = result['report'],
    )
    db.session.add(record)
    db.session.commit()
    result['id'] = record.id
    return jsonify(result)

@app.route('/result/<int:result_id>')
def result_detail(result_id):
    r = AnalysisResult.query.get_or_404(result_id)
    return render_template('result_detail.html', r=r)

@app.route('/delete/<int:result_id>', methods=['POST'])
def delete_result(result_id):
    r = AnalysisResult.query.get_or_404(result_id)
    db.session.delete(r)
    db.session.commit()
    return jsonify({'success': True})

if __name__ == '__main__':
    app.run(debug=True)