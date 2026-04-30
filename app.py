from flask import Flask, render_template, request, redirect, url_for
from models import db, Bug
from datetime import datetime, timezone

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///bug_tracker.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

with app.app_context():
    db.create_all()

@app.route('/')
def index():
    bugs = Bug.query.all()
    return render_template('index.html', bugs=bugs)

@app.route('/create', methods=['GET', 'POST'])
def create_bug():
    if request.method == 'POST':
        title = request.form['title']
        new_bug = Bug(title=title)
        db.session.add(new_bug)
        db.session.commit()
        return redirect(url_for('index'))
    return render_template('create.html')

@app.route('/delete/<int:id>', methods=['POST'])
def delete_bug(id):
    bug = Bug.query.get_or_404(id)
    db.session.delete(bug)
    db.session.commit()
    return redirect(url_for('index'))

@app.route('/update/<int:id>', methods=['GET', 'POST'])
def update_bug(id):
    bug = Bug.query.get_or_404(id)
    if request.method == 'POST':
        bug.title = request.form['title']
        db.session.commit()
        return redirect(url_for('index'))
    return render_template('update.html', bug=bug)

@app.route('/update_status/<int:id>', methods=['POST'])
def update_status(id):
    bug = Bug.query.get_or_404(id)
    new_status = request.form['status']
    
    if new_status == "Done" and bug.status != "Done":
        bug.completion_date = datetime.now(timezone.utc)
    elif new_status != "Done":
        bug.completion_date = None
        
    bug.status = new_status
    db.session.commit()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)
