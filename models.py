from datetime import datetime, timezone
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Bug(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    status = db.Column(db.String(20), nullable=False, default="To Do")
    report_date = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    completion_date = db.Column(db.DateTime, nullable=True)

    def __repr__(self):
        return f'<Bug {self.title}>'
