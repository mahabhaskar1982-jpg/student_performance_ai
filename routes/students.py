from flask import Blueprint, request, jsonify
from extensions import db
from models import Student, AcademicRecord, Attendance

students_bp = Blueprint('students', __name__)


@students_bp.route('/', methods=['GET'])
def get_all_students():
    students = Student.query.order_by(Student.created_at.desc()).all()
    return jsonify([s.to_dict() for s in students])


@students_bp.route('/<int:student_id>', methods=['GET'])
def get_student(student_id):
    s = Student.query.get_or_404(student_id)
    data             = s.to_dict()
    data['records']  = [r.to_dict() for r in s.records]
    data['attendance'] = [a.to_dict() for a in s.attendance]
    return jsonify(data)


@students_bp.route('/', methods=['POST'])
def add_student():
    d = request.get_json()
    if not d:
        return jsonify({'error': 'No data provided'}), 400
    if not d.get('roll_no') or not d.get('full_name'):
        return jsonify({'error': 'roll_no and full_name are required'}), 400

    if Student.query.filter_by(roll_no=d['roll_no']).first():
        return jsonify({'error': 'Roll number already exists'}), 409

    s = Student(
        roll_no    = d['roll_no'],
        full_name  = d['full_name'],
        email      = d.get('email', ''),
        gender     = d.get('gender', ''),
        department = d.get('department', 'BCA'),
        semester   = int(d.get('semester', 1))
    )
    db.session.add(s)
    db.session.commit()
    return jsonify(s.to_dict()), 201


@students_bp.route('/<int:student_id>/records', methods=['POST'])
def add_record(student_id):
    d        = request.get_json()
    internal = float(d.get('internal_marks', 0))
    external = float(d.get('external_marks', 0))
    total    = internal + external
    r = AcademicRecord(
        student_id=student_id,
        semester=int(d.get('semester', 1)),
        subject=d.get('subject', ''),
        internal_marks=internal, external_marks=external,
        total=total, grade=_grade(total)
    )
    db.session.add(r)
    db.session.commit()
    return jsonify(r.to_dict()), 201


@students_bp.route('/<int:student_id>/attendance', methods=['POST'])
def add_attendance(student_id):
    d        = request.get_json()
    total    = int(d.get('total_classes', 1))
    attended = int(d.get('attended', 0))
    pct      = round((attended / total) * 100, 2) if total > 0 else 0
    a = Attendance(
        student_id=student_id, subject=d.get('subject', ''),
        total_classes=total, attended=attended, percentage=pct
    )
    db.session.add(a)
    db.session.commit()
    return jsonify(a.to_dict()), 201


@students_bp.route('/<int:student_id>', methods=['DELETE'])
def delete_student(student_id):
    s = Student.query.get_or_404(student_id)
    db.session.delete(s)
    db.session.commit()
    return jsonify({'message': 'Student deleted'}), 200


def _grade(total):
    if total >= 90: return 'A+'
    if total >= 80: return 'A'
    if total >= 70: return 'B'
    if total >= 60: return 'C'
    if total >= 50: return 'D'
    return 'F'
