from datetime import datetime, timedelta
from app import db


class Matrix(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    data = db.Column(db.Text, nullable=False)  # JSON string of the matrix data
    upload_date = db.Column(db.DateTime, default=datetime.utcnow)
    update_date = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_deleted = db.Column(db.Boolean, default=False)
    deleted_date = db.Column(db.DateTime, nullable=True)
    
    def __repr__(self):
        return f'<Matrix {self.name}>'
    
    def soft_delete(self):
        """Move matrix to trash (soft delete)"""
        self.is_deleted = True
        self.deleted_date = datetime.utcnow()
        db.session.commit()
    
    def restore(self):
        """Restore matrix from trash"""
        self.is_deleted = False
        self.deleted_date = None
        db.session.commit()
    
    def hard_delete(self):
        """Permanently delete matrix"""
        db.session.delete(self)
        db.session.commit()
    
    @classmethod
    def cleanup_trash(cls):
        """Delete matrices that have been in trash for more than 30 days"""
        cutoff_date = datetime.utcnow() - timedelta(days=30)
        old_matrices = cls.query.filter(
            cls.is_deleted.is_(True),
            cls.deleted_date <= cutoff_date
        ).all()
        
        for matrix in old_matrices:
            matrix.hard_delete()
        
        return len(old_matrices)
    
    @classmethod
    def get_active_matrices(cls):
        """Get all non-deleted matrices"""
        return cls.query.filter(cls.is_deleted.is_(False)).all()
    
    @classmethod
    def get_trash_matrices(cls):
        """Get all deleted matrices"""
        return cls.query.filter(cls.is_deleted.is_(True)).all()
