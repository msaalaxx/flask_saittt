from flask import Blueprint, render_template, request, redirect, url_for, flash
from database.engine import db
from database.models import Task
from datetime import datetime  # Добавить импорт

tasks_bp = Blueprint('tasks', __name__)


@tasks_bp.route('/')
def get_all_tasks():
    filter_status = request.args.get('filter')
    sort = request.args.get('sort', 'desc')  # asc или desc

    query = Task.query

    if filter_status == 'pending':
        query = query.filter_by(status='в процессе')

    if sort == 'asc':
        tasks = query.order_by(Task.created_at.asc()).all()
    else:
        tasks = query.order_by(Task.created_at.desc()).all()

    return render_template('indextasks.html', tasks=tasks, sort=sort)


@tasks_bp.route('/add', methods=['GET', 'POST'])
def add_task():
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        status = request.form.get('status', 'в процессе')
        task = Task(title=title, description=description, status=status)
        db.session.add(task)
        db.session.commit()
        flash('Task added!')
        return redirect(url_for('tasks.get_all_tasks'))

    return render_template('add_task.html')


@tasks_bp.route('/<int:task_id>')
def get_task(task_id):
    task = Task.query.get_or_404(task_id)
    return render_template('task_detail.html', task=task)


@tasks_bp.route('/edit/<int:task_id>', methods=['GET', 'POST'])  # НОВЫЙ МАРШРУТ
def edit_task(task_id):
    task = Task.query.get_or_404(task_id)

    if request.method == 'POST':
        task.title = request.form.get('title')
        task.description = request.form.get('description')
        task.status = request.form.get('status')
        db.session.commit()
        flash('Task updated!')
        return redirect(url_for('tasks.get_task', task_id=task.id))

    return render_template('edit_task.html', task=task)


@tasks_bp.route('/delete/<int:task_id>', methods=['POST'])
def delete_task(task_id):
    task = Task.query.get_or_404(task_id)
    db.session.delete(task)
    db.session.commit()
    flash('Task deleted!')
    return redirect(url_for('tasks.get_all_tasks'))


@tasks_bp.route('/toggle/<int:task_id>', methods=['POST'])
def toggle_task(task_id):
    task = Task.query.get_or_404(task_id)
    task.status = 'выполнено' if task.status == 'в процессе' else 'в процессе'
    db.session.commit()
    flash(f'Task marked as {task.status}!')
    return redirect(url_for('tasks.get_all_tasks'))

