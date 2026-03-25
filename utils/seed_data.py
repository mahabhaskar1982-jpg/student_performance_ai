import random
from models import Student, AcademicRecord, Attendance, Prediction

SUBJECTS = [
    'Python Programming', 'DBMS', 'Computer Networks',
    'Operating Systems', 'Software Engineering', 'Web Technologies'
]

STUDENTS = [
    ('Aarav Sharma',   'M'), ('Priya Patel',    'F'),
    ('Rahul Verma',    'M'), ('Ananya Singh',   'F'),
    ('Rohit Kumar',    'M'), ('Sneha Gupta',    'F'),
    ('Arjun Mehta',    'M'), ('Pooja Joshi',    'F'),
    ('Vikram Reddy',   'M'), ('Kavya Nair',     'F'),
    ('Amit Shah',      'M'), ('Deepa Iyer',     'F'),
    ('Suresh Rao',     'M'), ('Meera Pillai',   'F'),
    ('Kiran Bhat',     'M'), ('Riya Desai',     'F'),
    ('Nikhil Jain',    'M'), ('Tanvi Kulkarni', 'F'),
    ('Aditya Mishra',  'M'), ('Shruti Tiwari',  'F'),
]


def seed_if_empty(db):
    try:
        count = Student.query.count()
    except Exception:
        count = 0

    if count > 0:
        print(f"ℹ️  Database already has {count} students. Skipping seed.")
        return

    print("🌱 Seeding 20 demo students into AWS RDS PostgreSQL...")
    random.seed(42)

    for i, (name, gender) in enumerate(STUDENTS):
        try:
            roll  = f"BCA2024{str(i+1).zfill(3)}"
            first = name.split()[0].lower()

            # ── Add student ──────────────────────────────────────────────
            student = Student(
                roll_no    = roll,
                full_name  = name,
                email      = f"{first}{i+1}@college.edu",
                gender     = gender,
                department = 'BCA',
                semester   = random.randint(1, 6)
            )
            db.session.add(student)
            db.session.commit()          # commit student first to get ID

            # ── Academic records ─────────────────────────────────────────
            for sem in range(1, student.semester + 1):
                for subj in random.sample(SUBJECTS, 4):
                    intl  = round(random.uniform(15, 48), 1)
                    extl  = round(random.uniform(25, 70), 1)
                    total = intl + extl
                    db.session.add(AcademicRecord(
                        student_id     = student.id,
                        semester       = sem,
                        subject        = subj,
                        internal_marks = intl,
                        external_marks = extl,
                        total          = total,
                        grade          = _grade(total)
                    ))
            db.session.commit()          # commit all records for this student

            # ── Attendance ───────────────────────────────────────────────
            for subj in SUBJECTS:
                total_cls = random.randint(60, 90)
                attended  = random.randint(int(total_cls * 0.6), total_cls)
                db.session.add(Attendance(
                    student_id    = student.id,
                    subject       = subj,
                    total_classes = total_cls,
                    attended      = attended,
                    percentage    = round(attended / total_cls * 100, 2)
                ))
            db.session.commit()          # commit attendance

            # ── Prediction ───────────────────────────────────────────────
            att   = round(random.uniform(55, 95), 1)
            intl  = round(random.uniform(18, 46), 1)
            gpa   = round(random.uniform(5.0, 9.5), 2)
            back  = random.randint(0, 3)
            score = (att/100)*30 + (intl/50)*30 + (gpa/10)*25 - back*5
            grade = _grade_score(score)
            risk  = 'High' if grade in ('D','F') else 'Medium' if grade=='C' else 'Low'

            db.session.add(Prediction(
                student_id      = student.id,
                predicted_grade = grade,
                risk_level      = risk,
                confidence      = round(random.uniform(72, 94), 2),
                suggestions     = (
                    'Focus on attendance and clear all backlogs urgently.'
                    if risk == 'High' else
                    'Maintain consistent study habits and improve weak subjects.'
                    if risk == 'Medium' else
                    'Excellent performance! Keep up the great work.'
                )
            ))
            db.session.commit()          # commit prediction

            print(f"   ✅ {i+1}/20 — {name} added.")

        except Exception as e:
            db.session.rollback()        # rollback only this student on error
            print(f"   ⚠️  Skipped {name}: {e}")
            continue

    print("✅ Seeding complete!")


def _grade(total):
    if total >= 90: return 'A+'
    if total >= 80: return 'A'
    if total >= 70: return 'B'
    if total >= 60: return 'C'
    if total >= 50: return 'D'
    return 'F'


def _grade_score(s):
    if s >= 85: return 'A'
    if s >= 70: return 'B'
    if s >= 55: return 'C'
    if s >= 40: return 'D'
    return 'F'