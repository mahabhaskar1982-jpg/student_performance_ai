from flask import Blueprint, request, jsonify
from extensions import db
from models import Prediction
from ml.predictor import predict_performance

predictions_bp = Blueprint('predictions', __name__)


@predictions_bp.route('/predict', methods=['POST'])
def predict():
    d = request.get_json()
    if not d:
        return jsonify({'error': 'No data provided'}), 400

    features = {
        'attendance_pct':   float(d.get('attendance_pct',   75)),
        'internal_avg':     float(d.get('internal_avg',     30)),
        'prev_gpa':         float(d.get('prev_gpa',          6.5)),
        'assignments_done': float(d.get('assignments_done', 80)),
        'study_hours_day':  float(d.get('study_hours_day',   3)),
        'backlogs':         float(d.get('backlogs',          0)),
    }

    result = predict_performance(features)

    student_id = d.get('student_id')
    if student_id:
        pred = Prediction(
            student_id=student_id,
            predicted_grade=result['grade'],
            risk_level=result['risk'],
            confidence=result['confidence'],
            suggestions=result['suggestions']
        )
        db.session.add(pred)
        db.session.commit()
        result['prediction_id'] = pred.id

    return jsonify(result)


@predictions_bp.route('/history/<int:student_id>', methods=['GET'])
def history(student_id):
    preds = Prediction.query\
        .filter_by(student_id=student_id)\
        .order_by(Prediction.predicted_at.desc()).all()
    return jsonify([p.to_dict() for p in preds])
