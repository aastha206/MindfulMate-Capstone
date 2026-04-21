from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, date
import random

app = Flask(__name__)
app.config['SECRET_KEY'] = 'mindfulmate-2024'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///mindful.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Models
class MoodEntry(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    mood = db.Column(db.String(20))  # happy, sad, anxious, calm
    journal = db.Column(db.Text)
    date = db.Column(db.Date, default=date.today)
    user_id = db.Column(db.Integer, default=1)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), default='You')

@app.route('/')
def dashboard():
    entries = MoodEntry.query.order_by(MoodEntry.date.desc()).limit(7).all()
    mood_stats = {
        'happy': MoodEntry.query.filter_by(mood='happy').count(),
        'sad': MoodEntry.query.filter_by(mood='sad').count(),
        'anxious': MoodEntry.query.filter_by(mood='anxious').count(),
        'calm': MoodEntry.query.filter_by(mood='calm').count(),
        'total': MoodEntry.query.count()
    }
    return render_template('dashboard.html', stats=mood_stats, entries=entries)

@app.route('/log_mood', methods=['GET', 'POST'])
def log_mood():
    if request.method == 'POST':
        entry = MoodEntry(
            mood=request.form['mood'],
            journal=request.form['journal']
        )
        db.session.add(entry)
        db.session.commit()
        flash('Mood logged! 🧠')
        return redirect(url_for('dashboard'))
    return render_template('log_mood.html')

@app.route('/breathe')
def breathe():
    return render_template('breathe.html')

@app.route('/ai_insights')
def ai_insights():
    entries = MoodEntry.query.all()
    insight = get_ai_insight(entries)
    return render_template('insights.html', insight=insight, entries=entries)

def get_ai_insight(entries):
    if not entries:
        return "Start logging moods to get AI insights! ✨"
    
    moods = [e.mood for e in entries[-7:]]
    happy_count = moods.count('happy')
    
    if happy_count >= 5:
        return "🌟 Excellent! You're thriving this week!"
    elif happy_count >= 3:
        return "😊 Good progress! Keep up the positive habits."
    else:
        return "💙 Let's try breathing exercises and journaling more."

@app.route('/resources')
def resources():
    return render_template('resources.html')

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        if User.query.count() == 0:
            user = User(name='Your Name')
            db.session.add(user)
            db.session.commit()
    app.run(debug=True, port=5000)