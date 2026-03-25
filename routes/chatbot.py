from flask import Blueprint, request, jsonify
from extensions import db
from models import ChatSession
from ml.predictor import predict_performance

chatbot_bp = Blueprint('chatbot', __name__)

INTENTS = {
    'predict':    ['predict', 'grade', 'result', 'performance', 'score', 'marks'],
    'tips':       ['tip', 'improve', 'advice', 'suggest', 'help', 'study'],
    'risk':       ['risk', 'danger', 'fail', 'failing', 'dropout', 'backlog'],
    'attendance': ['attendance', 'present', 'absent', 'bunk', 'classes'],
    'greeting':   ['hello', 'hi', 'hey', 'start', 'good morning'],
    'bye':        ['bye', 'goodbye', 'thanks', 'thank you'],
}


@chatbot_bp.route('/message', methods=['POST'])
def chat():
    data         = request.get_json()
    msg          = data.get('message', '').lower().strip()
    student_data = data.get('student_data', {})
    student_id   = data.get('student_id')

    intent = _detect_intent(msg)
    reply  = _generate_reply(intent, student_data)

    session = ChatSession(
        student_id=student_id,
        message=data.get('message'),
        response=reply,
        intent=intent
    )
    db.session.add(session)
    db.session.commit()

    return jsonify({'reply': reply, 'intent': intent})


def _detect_intent(msg):
    for intent, keywords in INTENTS.items():
        if any(kw in msg for kw in keywords):
            return intent
    return 'general'


def _generate_reply(intent, student_data):
    if intent == 'greeting':
        return (
            "👋 Hi! I'm EduBot, your AI Academic Advisor!\n\n"
            "I can help you with:\n"
            "🎯 Predict your final grade\n"
            "⚠️  Check your risk level\n"
            "💡 Personalised study tips\n"
            "📊 Attendance analysis\n\n"
            "Fill in your profile on the right and ask me anything!"
        )
    elif intent == 'predict':
        if student_data:
            r = predict_performance(student_data)
            icon = '🔴' if r['risk']=='High' else '🟡' if r['risk']=='Medium' else '🟢'
            return (
                f"🎯 Predicted Grade : {r['grade']}\n"
                f"{icon} Risk Level     : {r['risk']}\n"
                f"📊 Confidence      : {r['confidence']}%\n\n"
                f"💡 {r['suggestions']}"
            )
        return "Please fill in your academic profile on the right first, then ask me to predict!"
    elif intent == 'tips':
        att = float(student_data.get('attendance_pct', 75))
        return _tips(att)
    elif intent == 'risk':
        if student_data:
            r = predict_performance(student_data)
            icon = '🔴' if r['risk']=='High' else '🟡' if r['risk']=='Medium' else '🟢'
            return (
                f"{icon} Risk Level    : {r['risk']}\n"
                f"🎯 Predicted Grade : {r['grade']}\n"
                f"📊 Confidence      : {r['confidence']}%\n\n"
                f"{r['suggestions']}"
            )
        return (
            "Risk Levels Explained:\n"
            "🔴 High   → Attendance < 65% or backlogs > 2\n"
            "🟡 Medium → Attendance 65–75% or grade C\n"
            "🟢 Low    → Attendance > 75% and grade A or B\n\n"
            "Fill your profile on the right to check yours!"
        )
    elif intent == 'attendance':
        att = float(student_data.get('attendance_pct', 0))
        if att:
            status = ('Excellent ✅' if att >= 85 else
                      'Acceptable ⚠️' if att >= 75 else
                      'Critical 🔴 — below minimum!')
            return f"📊 Your Attendance : {att}%\nStatus : {status}\nMinimum required : 75%"
        return "Please enter your attendance % in the profile form on the right."
    elif intent == 'bye':
        return "Goodbye! 👋 All the best for your exams! 📚🌟"
    else:
        return (
            "I can help you with:\n"
            "• 'Predict my grade'\n"
            "• 'What is my risk level?'\n"
            "• 'Give me study tips'\n"
            "• 'Check my attendance'\n\n"
            "Fill your profile on the right for accurate results! 😊"
        )


def _tips(att=75):
    tips = []
    if att < 75:
        tips.append("🚨 URGENT: Attend ALL remaining classes — you are below 75%!")
    tips += [
        "📖 Study 2–3 hours daily using Pomodoro (25 min on, 5 min off).",
        "📝 Solve previous year papers — questions repeat every year!",
        "👥 Form a study group of 3–4 classmates.",
        "🗓️ Create a weekly timetable covering all subjects.",
        "💻 Use NPTEL, Khan Academy and YouTube for extra help.",
        "🧠 Revise within 24 hours — boosts retention by 80%.",
        "😴 Sleep 7–8 hours. Your brain stores knowledge during sleep!",
    ]
    return "📚 Study Tips:\n\n" + "\n".join(f"{i+1}. {t}" for i, t in enumerate(tips))
