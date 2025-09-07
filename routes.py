import json
import pandas as pd
from flask import render_template, request, redirect, url_for, flash, jsonify
from werkzeug.utils import secure_filename
from app import app, db
from models import Matrix
from utils import validate_csv_matrix, calculate_frequency_analysis
import logging


@app.route('/')
def index():
    """Dashboard showing recent matrices and statistics"""
    recent_matrices = Matrix.query.filter(
        Matrix.is_deleted.is_(False)
    ).order_by(Matrix.update_date.desc()).limit(5).all()
    
    total_matrices = Matrix.query.filter(Matrix.is_deleted.is_(False)).count()
    trash_count = Matrix.query.filter(Matrix.is_deleted.is_(True)).count()
    
    return render_template('index.html', 
                         recent_matrices=recent_matrices,
                         total_matrices=total_matrices,
                         trash_count=trash_count)


@app.route('/upload', methods=['GET', 'POST'])
def upload_matrix():
    """Upload and validate CSV matrix"""
    if request.method == 'POST':
        if 'file' not in request.files:
            flash('No se seleccionó archivo', 'error')
            return redirect(request.url)
        
        file = request.files['file']
        matrix_name = request.form.get('matrix_name', '').strip()
        
        if file.filename == '':
            flash('No se seleccionó archivo', 'error')
            return redirect(request.url)
        
        if not matrix_name:
            flash('El nombre de la matriz es obligatorio', 'error')
            return redirect(request.url)
        
        if file and file.filename and file.filename.lower().endswith('.csv'):
            try:
                # Read and validate CSV
                df = pd.read_csv(file, header=None)
                validation_result = validate_csv_matrix(df)
                
                if not validation_result['valid']:
                    flash(f'Formato CSV inválido: {validation_result["error"]}', 'error')
                    return redirect(request.url)
                
                # Save matrix to database
                matrix_data = df.values.tolist()
                matrix = Matrix(
                    name=matrix_name,
                    data=json.dumps(matrix_data)
                )
                
                db.session.add(matrix)
                db.session.commit()
                
                flash(f'Matriz "{matrix_name}" subida exitosamente!', 'success')
                return redirect(url_for('matrix_detail', matrix_id=matrix.id))
                
            except Exception as e:
                logging.error(f"Error processing CSV: {str(e)}")
                flash(f'Error procesando archivo: {str(e)}', 'error')
                return redirect(request.url)
    
    return render_template('upload.html')


@app.route('/matrices')
def matrix_list():
    """List all active matrices"""
    sort_by = request.args.get('sort', 'update_date')
    order = request.args.get('order', 'desc')
    
    query = Matrix.query.filter(Matrix.is_deleted.is_(False))
    
    if sort_by == 'name':
        if order == 'asc':
            query = query.order_by(Matrix.name.asc())
        else:
            query = query.order_by(Matrix.name.desc())
    elif sort_by == 'upload_date':
        if order == 'asc':
            query = query.order_by(Matrix.upload_date.asc())
        else:
            query = query.order_by(Matrix.upload_date.desc())
    else:  # update_date
        if order == 'asc':
            query = query.order_by(Matrix.update_date.asc())
        else:
            query = query.order_by(Matrix.update_date.desc())
    
    matrices = query.all()
    
    return render_template('matrix_list.html', 
                         matrices=matrices,
                         current_sort=sort_by,
                         current_order=order)


@app.route('/matrix/<int:matrix_id>')
def matrix_detail(matrix_id):
    """View matrix details and frequency analysis"""
    matrix = Matrix.query.get_or_404(matrix_id)
    
    if matrix.is_deleted:
        flash('Matriz no encontrada o ha sido eliminada', 'error')
        return redirect(url_for('index'))
    
    # Parse matrix data
    matrix_data = json.loads(matrix.data)
    df = pd.DataFrame(matrix_data)
    
    # Calculate frequency analysis
    frequency_analysis = calculate_frequency_analysis(df)
    
    return render_template('matrix_detail.html',
                         matrix=matrix,
                         matrix_data=matrix_data,
                         frequency_analysis=frequency_analysis)


@app.route('/matrix/<int:matrix_id>/edit', methods=['GET', 'POST'])
def edit_matrix(matrix_id):
    """Edit matrix name and data"""
    matrix = Matrix.query.get_or_404(matrix_id)
    
    if matrix.is_deleted:
        flash('Matriz no encontrada o ha sido eliminada', 'error')
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        new_name = request.form.get('matrix_name', '').strip()
        
        if not new_name:
            flash('El nombre de la matriz es obligatorio', 'error')
            return redirect(request.url)
        
        matrix.name = new_name
        db.session.commit()
        
        flash(f'Matriz "{new_name}" actualizada exitosamente!', 'success')
        return redirect(url_for('matrix_detail', matrix_id=matrix.id))
    
    return render_template('upload.html', matrix=matrix, edit_mode=True)


@app.route('/matrix/<int:matrix_id>/delete', methods=['POST'])
def delete_matrix(matrix_id):
    """Soft delete matrix (move to trash)"""
    matrix = Matrix.query.get_or_404(matrix_id)
    
    if matrix.is_deleted:
        flash('Matriz no encontrada o ha sido eliminada', 'error')
        return redirect(url_for('index'))
    
    matrix.soft_delete()
    flash(f'Matriz "{matrix.name}" movida a la papelera', 'success')
    
    return redirect(url_for('matrix_list'))


@app.route('/trash')
def trash():
    """View deleted matrices (trash bin)"""
    from datetime import datetime
    
    # Clean up old matrices first
    cleaned_count = Matrix.cleanup_trash()
    if cleaned_count > 0:
        flash(f'Se eliminaron automáticamente {cleaned_count} matrices de más de 30 días', 'info')
    
    trash_matrices = Matrix.get_trash_matrices()
    
    # Calculate days for each matrix
    now = datetime.utcnow()
    matrices_with_days = []
    for matrix in trash_matrices:
        if matrix.deleted_date:
            days_in_trash = (now - matrix.deleted_date).days
            days_remaining = 30 - days_in_trash
        else:
            days_in_trash = 0
            days_remaining = 30
        
        matrices_with_days.append({
            'matrix': matrix,
            'days_in_trash': days_in_trash,
            'days_remaining': max(0, days_remaining)
        })
    
    return render_template('trash.html', matrices_with_days=matrices_with_days)


@app.route('/matrix/<int:matrix_id>/restore', methods=['POST'])
def restore_matrix(matrix_id):
    """Restore matrix from trash"""
    matrix = Matrix.query.get_or_404(matrix_id)
    
    if not matrix.is_deleted:
        flash('La matriz no está en la papelera', 'error')
        return redirect(url_for('matrix_list'))
    
    matrix.restore()
    flash(f'Matriz "{matrix.name}" restaurada exitosamente!', 'success')
    
    return redirect(url_for('matrix_detail', matrix_id=matrix.id))


@app.route('/matrix/<int:matrix_id>/permanent-delete', methods=['POST'])
def permanent_delete_matrix(matrix_id):
    """Permanently delete matrix"""
    matrix = Matrix.query.get_or_404(matrix_id)
    
    matrix_name = matrix.name
    matrix.hard_delete()
    
    flash(f'Matriz "{matrix_name}" eliminada permanentemente', 'success')
    return redirect(url_for('trash'))


@app.errorhandler(404)
def not_found_error(error):
    return render_template('base.html'), 404


@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return render_template('base.html'), 500
