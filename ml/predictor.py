import os
import joblib

MODEL_PATH = os.path.join(os.path.dirname(__file__), 'student_model.pkl')

SUGGESTIONS = {
    'A+': "🌟 Outstanding! Top performer. Keep this momentum and help your peers!",
    'A':  "🌟 Excellent! On track for distinction. Maintain your study schedule.",
    'B':  "👍 Good performance! Work on weak subjects to reach grade A.",
    'C':  "📈 Average. Increase daily study hours and attend extra coaching.",
    'D':  "⚠️  At Risk! Attend all classes, clear backlogs and seek teacher help.",
    'F':  "🚨 Critical! Talk to your HOD immediately and join remedial classes.",
}


def predict_performance(features: dict) -> dict:
    att   = float(features.get('attendance_pct',   75))
    intl  = float(features.get('internal_avg',     30))
    gpa   = float(features.get('prev_gpa',          6.5))
    asgn  = float(features.get('assignments_done', 80))
    study = float(features.get('study_hours_day',   3))
    back  = float(features.get('backlogs',          0))

    if os.path.exists(MODEL_PATH):
        try:
            model      = joblib.load(MODEL_PATH)
            X          = [[att, intl, gpa, asgn, study, back]]
            grade      = model.predict(X)[0]
            confidence = round(float(model.predict_proba(X)[0].max()) * 100, 2)
        except Exception:
            grade, confidence = _rule_based(att, intl, gpa, back)
    else:
        grade, confidence = _rule_based(att, intl, gpa, back)

    risk = ('High'   if grade in ('D', 'F') else
            'Medium' if grade == 'C'         else 'Low')

    return {
        'grade':       grade,
        'risk':        risk,
        'confidence':  confidence,
        'suggestions': SUGGESTIONS.get(grade, SUGGESTIONS['C']),
        'features_used': {
            'attendance':   att,
            'internal_avg': intl,
            'gpa':          gpa,
            'study_hours':  study,
            'backlogs':     back,
        }
    }


def _rule_based(att, intl, gpa, back):
    score  = (att  / 100) * 30
    score += (intl /  50) * 30
    score += (gpa  /  10) * 25
    score -= back * 5
    score  = max(0.0, min(100.0, score))

    if   score >= 90: return 'A+', 94.0
    elif score >= 80: return 'A',  88.0
    elif score >= 65: return 'B',  82.0
    elif score >= 50: return 'C',  75.0
    elif score >= 35: return 'D',  70.0
    else:             return 'F',  80.0
