from flask import Flask, render_template, request, redirect, url_for, session, send_file, jsonify
from models import db, Grade, Topic, Subtopic, Task
from pdf_generator import generate_variant_pdf

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SECRET_KEY'] = 'your-secret-key'
db.init_app(app)


# ==================== ГЛАВНАЯ СТРАНИЦА ====================

@app.route('/')
def index():
    grades = Grade.query.order_by(Grade.number).all()
    return render_template('index.html', grades=grades)


# ==================== HTMX: ДИНАМИЧЕСКАЯ ПОДГРУЗКА ====================

@app.route('/topics/<int:grade_id>')
def get_topics(grade_id):
    """htmx подгружает темы при выборе класса."""
    topics = Topic.query.filter_by(grade_id=grade_id).all()
    return render_template('partials/topics.html', topics=topics)


@app.route('/subtopics/<int:topic_id>')
def get_subtopics(topic_id):
    """htmx подгружает подтемы при выборе темы."""
    subtopics = Subtopic.query.filter_by(topic_id=topic_id).all()
    return render_template('partials/subtopics.html', subtopics=subtopics)


@app.route('/tasks/list')
def get_tasks():
    """htmx подгружает задания."""
    subtopic_id = request.args.get('subtopic_id', type=int)
    topic_id = request.args.get('topic_id', type=int)
    
    if subtopic_id:
        tasks = Task.query.filter_by(subtopic_id=subtopic_id).all()
    elif topic_id:
        subtopic_ids = [s.id for s in Subtopic.query.filter_by(topic_id=topic_id).all()]
        tasks = Task.query.filter(Task.subtopic_id.in_(subtopic_ids)).all()
    else:
        tasks = []
    
    # Какие задания уже выбраны в вариант
    selected = session.get('selected_tasks', [])
    
    return render_template('partials/task_list.html', 
                          tasks=tasks, selected=selected)


# ==================== CRUD ЗАДАНИЙ ====================

@app.route('/task/add', methods=['GET', 'POST'])
def add_task():
    if request.method == 'POST':
        task = Task(
            task_text=request.form['task_text'],
            formula=request.form.get('formula', ''),
            answer_text=request.form.get('answer_text', ''),
            answer_formula=request.form.get('answer_formula', ''),
            difficulty=int(request.form.get('difficulty', 1)),
            subtopic_id=int(request.form['subtopic_id'])
        )
        db.session.add(task)
        db.session.commit()
        return redirect(url_for('index'))
    
    grades = Grade.query.order_by(Grade.number).all()
    return render_template('task_form.html', grades=grades, task=None)


@app.route('/task/edit/<int:task_id>', methods=['GET', 'POST'])
def edit_task(task_id):
    task = Task.query.get_or_404(task_id)
    
    if request.method == 'POST':
        task.task_text = request.form['task_text']
        task.formula = request.form.get('formula', '')
        task.answer_text = request.form.get('answer_text', '')
        task.answer_formula = request.form.get('answer_formula', '')
        task.difficulty = int(request.form.get('difficulty', 1))
        task.subtopic_id = int(request.form['subtopic_id'])
        db.session.commit()
        return redirect(url_for('index'))
    
    grades = Grade.query.order_by(Grade.number).all()
    return render_template('task_form.html', grades=grades, task=task)


@app.route('/task/delete/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    task = Task.query.get_or_404(task_id)
    db.session.delete(task)
    db.session.commit()
    return ''  # htmx удалит элемент из DOM


# ==================== СОСТАВЛЕНИЕ ВАРИАНТА ====================

@app.route('/variant/toggle', methods=['POST'])
def toggle_task_in_variant():
    """Добавить/убрать задание из варианта (через чекбокс)."""
    task_id = int(request.form['task_id'])
    selected = session.get('selected_tasks', [])
    
    if task_id in selected:
        selected.remove(task_id)
    else:
        selected.append(task_id)
    
    session['selected_tasks'] = selected
    # HTMX swaps this response into #variant-count, so plain text is sufficient.
    return str(len(selected))


@app.route('/variant')
def view_variant():
    """Просмотр составленного варианта."""
    selected = session.get('selected_tasks', [])
    tasks = Task.query.filter(Task.id.in_(selected)).all()
    return render_template('variant.html', tasks=tasks)


@app.route('/variant/export_pdf', methods=['POST'])
def export_pdf():
    """Генерация PDF."""
    selected = session.get('selected_tasks', [])
    tasks = Task.query.filter(Task.id.in_(selected)).all()
    
    student_name = request.form.get('student_name', '')
    variant_title = request.form.get('title', 'Контрольная работа')
    show_answers = 'show_answers' in request.form
    
    pdf_path = generate_variant_pdf(
        tasks=tasks,
        title=variant_title,
        student_name=student_name,
        show_answers=show_answers
    )
    
    return send_file(pdf_path, as_attachment=True, 
                     download_name='variant.pdf')


@app.route('/variant/clear')
def clear_variant():
    session['selected_tasks'] = []
    return redirect(url_for('index'))


# ==================== ИНИЦИАЛИЗАЦИЯ ====================

def init_db():
    with app.app_context():
        db.create_all()
        # Добавляем начальные данные если БД пуста
        if not Grade.query.first():
            seed_database()


def seed_database():
    """Заполняем тестовыми данными."""
    grades_data = {
        5: {"Натуральные числа": ["Сложение", "Вычитание", "Умножение"]},
        6: {"Дроби": ["Обыкновенные дроби", "Десятичные дроби"]},
        7: {"Алгебра": ["Линейные уравнения", "Системы уравнений"]},
        8: {"Квадратные уравнения": ["Дискриминант", "Теорема Виета"]},
        9: {"Функции": ["Квадратичная функция", "Графики"]},
        10: {"Тригонометрия": ["Основные формулы", "Уравнения"]},
        11: {"Производные": ["Правила дифференцирования", "Применение"]},
    }
    
    for grade_num, topics in grades_data.items():
        grade = Grade(number=grade_num, name=f"{grade_num} класс")
        db.session.add(grade)
        db.session.flush()
        
        for topic_name, subtopics in topics.items():
            topic = Topic(name=topic_name, grade_id=grade.id)
            db.session.add(topic)
            db.session.flush()
            
            for subtopic_name in subtopics:
                subtopic = Subtopic(name=subtopic_name, topic_id=topic.id)
                db.session.add(subtopic)
    
    db.session.commit()


if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5001)