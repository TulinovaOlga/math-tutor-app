from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Grade(db.Model):
    """Класс (5-11)"""
    id = db.Column(db.Integer, primary_key=True)
    number = db.Column(db.Integer, nullable=False)  # 5, 6, 7...
    name = db.Column(db.String(50))  # "5 класс"
    topics = db.relationship('Topic', backref='grade', lazy=True)


class Topic(db.Model):
    """Тема"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    grade_id = db.Column(db.Integer, db.ForeignKey('grade.id'), nullable=False)
    subtopics = db.relationship('Subtopic', backref='topic', lazy=True)


class Subtopic(db.Model):
    """Подтема"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    topic_id = db.Column(db.Integer, db.ForeignKey('topic.id'), nullable=False)
    tasks = db.relationship('Task', backref='subtopic', lazy=True)


class Task(db.Model):
    """Задание"""
    id = db.Column(db.Integer, primary_key=True)
    task_text = db.Column(db.Text, nullable=False)       # Текст задания (может содержать LaTeX)
    formula = db.Column(db.Text)                          # Основная формула (LaTeX)
    answer_text = db.Column(db.Text)                      # Текст ответа
    answer_formula = db.Column(db.Text)                   # Формула ответа (LaTeX)
    difficulty = db.Column(db.Integer, default=1)         # Сложность 1-5
    subtopic_id = db.Column(db.Integer, db.ForeignKey('subtopic.id'), nullable=False)
    created_at = db.Column(db.DateTime, server_default=db.func.now())
    
    # Для удобства — доступ к теме и классу
    @property
    def topic(self):
        return self.subtopic.topic
    
    @property
    def grade(self):
        return self.subtopic.topic.grade