from flask import Blueprint, jsonify
from extensions import db
from models import Student, AcademicRecord, Attendance, Prediction
from sqlalchemy import func

analytics_bp = Blueprint('analytics', __name__)


@analytics_bp.route('/summary', methods=['GET'])
def summary():
    total_students    = Student.query.count()
    total_predictions = Prediction.query.count()
    avg_att = db.session.query(func.avg(Attendance.percentage)).scalar() or 0

    grade_rows = db.session.query(
        Prediction.predicted_grade, func.count(Prediction.id)
    ).group_by(Prediction.predicted_grade).all()

    risk_rows = db.session.query(
        Prediction.risk_level, func.count(Prediction.id)
    ).group_by(Prediction.risk_level).all()

    sem_rows = db.session.query(
        AcademicRecord.semester,
        func.avg(AcademicRecord.total)
    ).group_by(AcademicRecord.semester)\
     .order_by(AcademicRecord.semester).all()

    return jsonify({
        'total_students':     total_students,
        'total_predictions':  total_predictions,
        'avg_attendance':     round(float(avg_att), 2),
        'grade_distribution': {g: c for g, c in grade_rows},
        'risk_distribution':  {r: c for r, c in risk_rows},
        'semester_avg': [
            {'semester': s, 'avg': round(float(a), 2)} for s, a in sem_rows
        ]
    })


@analytics_bp.route('/top-performers', methods=['GET'])
def top_performers():
    rows = db.session.query(
        Student.full_name, Student.roll_no, Student.semester,
        func.avg(AcademicRecord.total).label('avg_marks')
    ).join(AcademicRecord, AcademicRecord.student_id == Student.id)\
     .group_by(Student.id)\
     .order_by(func.avg(AcademicRecord.total).desc())\
     .limit(10).all()

    return jsonify([{
        'name': r.full_name, 'roll_no': r.roll_no,
        'semester': r.semester, 'avg_marks': round(float(r.avg_marks), 2)
    } for r in rows])


@analytics_bp.route('/at-risk', methods=['GET'])
def at_risk():
    rows = db.session.query(Student, Prediction)\
        .join(Prediction, Prediction.student_id == Student.id)\
        .filter(Prediction.risk_level.in_(['High', 'Medium']))\
        .order_by(Prediction.predicted_at.desc())\
        .limit(20).all()

    return jsonify([{
        'name': s.full_name, 'roll_no': s.roll_no,
        'semester': s.semester, 'grade': p.predicted_grade,
        'risk': p.risk_level, 'confidence': p.confidence
    } for s, p in rows])
