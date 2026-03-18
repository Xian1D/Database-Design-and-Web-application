from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timedelta
from flask_bcrypt import Bcrypt
import os

app = Flask(__name__)

app.config['SECRET_KEY'] = '992885fd8f9aedbb18a511ed05eef0793bce067f444de4ac6163d3b95b55473b'
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{os.path.join(os.path.abspath(os.path.dirname(__file__)), 'assignment3.db')}"
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(minutes=10)
db = SQLAlchemy(app)
bcrypt = Bcrypt(app)


class Person(db.Model):
    __tablename__ = 'Person'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(20), unique=True, nullable=False)
    email = db.Column(db.String(30), unique=True, nullable=False)
    password = db.Column(db.String(130), nullable=False)
    name = db.Column(db.String(50), nullable=False)
    user_type = db.Column(db.String(20), nullable=False)
    mark = db.relationship('Mark', backref='student', lazy=True)
    feedbacks = db.relationship('Feedback', backref='instructor', lazy=True)
    remark_requests = db.relationship('RemarkRequest', backref='student', lazy=True)

    def __repr__(self):
        return f"Person('{self.name}', '{self.username}', '{self.email}', '{self.user_type}')"


class Mark(db.Model):
    __tablename__ = 'Mark'
    id = db.Column(db.Integer, primary_key=True)
    type = db.Column(db.String(20), nullable=False)
    title = db.Column(db.String(120), nullable=False)
    date_posted = db.Column(db.DateTime, nullable=False, default=datetime.now)
    mark = db.Column(db.Float, nullable=False)
    person_id = db.Column(db.Integer, db.ForeignKey('Person.id'), nullable=False)
    remark_requests = db.relationship('RemarkRequest', backref='mark', lazy=True, uselist=False)

    def __repr__(self):
        return f"Mark('{self.title}', {self.type}, '{self.date_posted}', {self.mark})"


class RemarkRequest(db.Model):
    __tablename__ = 'RemarkRequest'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('Person.id'), nullable=False)
    mark_id = db.Column(db.Integer, db.ForeignKey('Mark.id'), nullable=True)
    assignment_name = db.Column(db.String(120), nullable=False)
    reason = db.Column(db.String(240), nullable=False)
    status = db.Column(db.String(20), nullable=False)
    date_posted = db.Column(db.DateTime, nullable=False, default=datetime.now)

    def __repr__(self):
        return f"RemarkRequest('{self.student_id}', '{self.assignment_name}', '{self.reason}', '{self.status}', '{self.date_posted}')"


class Feedback(db.Model):
    __tablename__ = 'Feedback'
    id = db.Column(db.Integer, primary_key=True)
    status = db.Column(db.String(20), nullable=False)
    like_teach = db.Column(db.String(240), nullable=False)
    improve_teach = db.Column(db.String(240), nullable=False)
    like_lab = db.Column(db.String(240), nullable=False)
    improve_lab = db.Column(db.String(240), nullable=False)
    date_posted = db.Column(db.DateTime, nullable=False, default=datetime.now)
    instructor_id = db.Column(db.Integer, db.ForeignKey('Person.id'), nullable=False)

    def __repr__(self):
        return f"Feedback('{self.instructor_id}', '{self.status}', '{self.date_posted}', '{self.like_teach}', '{self.improve_teach}', '{self.like_lab}', '{self.improve_lab}', '{self.date_posted}')"


def is_login():
    if 'username' not in session:
        flash("You need to login to view this page.", "error")
        return False
    return True


def add_users(reg_details):
    user = Person(name=reg_details[0], username=reg_details[1], email=reg_details[2],
                  password=reg_details[3], user_type=reg_details[4])
    db.session.add(user)
    db.session.commit()


def add_remarks(reg_details):
    remark_request = RemarkRequest(student_id=reg_details[0], mark_id=reg_details[1],
                                assignment_name=reg_details[2],
                                reason=reg_details[3], status=reg_details[4])
    db.session.add(remark_request)
    db.session.commit()


def add_feedbacks(reg_details):
    feedback = Feedback(status=reg_details[0], like_teach=reg_details[1],
                        improve_teach=reg_details[2], like_lab=reg_details[3],
                        improve_lab=reg_details[4], instructor_id=reg_details[5])
    db.session.add(feedback)
    db.session.commit()


@app.route("/")
@app.route("/index")
def index():
    if not is_login():
        return redirect(url_for("login"))
    return render_template('index.html')


@app.route("/assignments")
def assignments():
    if not is_login():
        return redirect(url_for("login"))
    return render_template('assignments.html')


@app.route("/labs")
def labs():
    if not is_login():
        return redirect(url_for("login"))
    return render_template("labs.html")


@app.route("/lec")
def lec():
    if not is_login():
        return redirect(url_for("login"))
    return render_template("lec.html")


@app.route("/CT_R")
def course_team_resources():
    if not is_login():
        return redirect(url_for("login"))
    return render_template("CT_R.html")


@app.route("/anon_fb")
def anon_fb():
    if not is_login():
        return redirect(url_for("login"))
    return render_template("anon_fb.html")


@app.route("/register", methods=['GET', 'POST'])
def register():
    if request.method == 'GET':
        return render_template('register.html')
    else:
        name = request.form['fullname']
        user_name = request.form['username']
        email = request.form['email']
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        user_type = request.form['user_type']
        if password != confirm_password:
            flash("Two passwords are not consistant.", "error")
            return render_template("register.html")
        if Person.query.filter((Person.username == user_name) | (Person.email == email)).first():
            flash("You have already registered.", "error")
            return redirect(url_for("login"))
        hashed_password = bcrypt.generate_password_hash(password).decode("utf-8")
        reg_details = (
            name,
            user_name,
            email,
            hashed_password,
            user_type
        )
        add_users(reg_details)
        flash("You have successfully registered.")
        return redirect(url_for('login'))


@app.route("/login", methods=['GET', 'POST'])
def login():
    if request.method == 'GET':
        if 'username' in session:
            flash('You have already logged in.')
            return redirect(url_for('index'))
        else:
            return render_template('login.html')
    else:
        username = request.form['username']
        password = request.form['password']
        print(username)
        person = Person.query.filter_by(username=username).first()
        print(person)
        if not person or not bcrypt.check_password_hash(person.password, password):
            flash('Please check your login details and try again', 'error')
            return render_template('login.html')
        else:
            session['username'] = username
            session['user_type'] = person.user_type
            session.permanent = True
            if person.user_type == "student":
                return redirect(url_for("student_dashboard"))
            else:
                return redirect(url_for("instructor_dashboard"))


@app.route("/logout")
def logout():
    session.pop('username', default=None)
    session.pop('user_type', default=None)
    flash("You have already been logged out.")
    return redirect(url_for('index'))


@app.route("/student/dashboard")
def student_dashboard():
    if not is_login() or session.get("user_type") != "student":
        flash("Please log in as a student.", "error")
        return redirect(url_for("login"))
    return render_template("student_dashboard.html", username=session["username"])


@app.route("/student/marks/<category>")
def view_grades(category):
    if not is_login() or session.get("user_type") != "student":
        flash("Please log in as a student.", "error")
        return redirect(url_for("login"))
    user = Person.query.filter_by(username=session["username"]).first()
    grades = Mark.query.filter_by(person_id=user.id, type=category).all()
    # check
    return render_template("student_mark.html", grades=grades, username=user.name, category=category)


@app.route("/student/remark", methods=["GET", "POST"])
def student_mark():
    if not is_login() or session.get("user_type") != "student":
        flash("Please log in as a student.", "error")
        return redirect(url_for("login"))
    if request.method == "GET":
        return render_template("student_mark.html")
    else:
        mark_id = request.form.get("mark_id")
        assignment_name = request.form["assignment_name"]
        reason = request.form["reason"]
        people = Person.query.filter_by(username=session["username"]).first()
        reg_details = (
            people.id,
            mark_id,
            assignment_name,
            reason,
            "Pending"
        )
        add_remarks(reg_details)
        flash("You have successfully submitted a new remark request.")
        return redirect(url_for("student_dashboard"))


@app.route("/student/feedback", methods=["GET", "POST"])
def student_feedback():
    if not is_login() or session.get("user_type") != "student":
        flash("Please log in as a student.", "error")
        return redirect(url_for("login"))
    if request.method == "GET":
        instructors = Person.query.filter_by(user_type="instructor").all()
        return render_template("student_feedback.html", instructors=instructors)
    else:
        instructor_id = request.form["instructor"]
        like_teach = request.form["like_teaching"]
        improve_teach = request.form["improve_teaching"]
        like_lab = request.form["like_labs"]
        improve_lab = request.form["improve_labs"]
        reg_details = (
            "Pending",
            like_teach,
            improve_teach,
            like_lab,
            improve_lab,
            instructor_id
        )
        add_feedbacks(reg_details)
        flash("Your feedback has been submitted successfully.")
        return redirect(url_for("student_dashboard"))


@app.route("/instructor/dashboard")
def instructor_dashboard():
    if not is_login() or session.get("user_type") != "instructor":
        flash("Please log in as an instructor.", "error")
        return redirect(url_for("login"))
    instructor = Person.query.filter_by(username=session["username"]).first()
    return render_template("instructor_dashboard.html", instructor_name=instructor.name)


@app.route("/instructor/view_grade/<category>")
def instructor_view_grade(category):
    if not is_login() or session.get("user_type") != "instructor":
        flash("Please log in as an instructor.", "error")
        return redirect(url_for("login"))
    marks = Mark.query.filter_by(type=category).all()
    student_marks = []
    for item in marks:
        student_marks.append({
            "id": item.id,
            "student_name": item.student.name,
            "title": item.title,
            "score": item.mark,
            "date_posted": item.date_posted,
            "remark_status": item.remark_requests.status if item.remark_requests else "None"
        })
    return render_template("instructor_view_grade.html", student_marks=student_marks, category=category)


@app.route("/instructor/marks", methods=["GET", "POST"])
def instructor_marks():
    if not is_login() or session.get("user_type") != "instructor":
        flash("Please log in as an instructor.", "error")
        return redirect(url_for("login"))
    if request.method == "GET":
        student_list = Person.query.filter_by(user_type="student").all()
        return render_template("instructor_marks.html", students=student_list)
    else:
        student_id = request.form["student_id"]
        exam_type = request.form["exam_type"]
        title = request.form["title"]
        score = float(request.form["score"])
        new_mark = Mark(type=exam_type, title=title, mark=score, person_id=student_id, date_posted=datetime.now())
        db.session.add(new_mark)
        db.session.commit()
        flash("Marks updated successfully.", "success")
        return redirect(url_for("instructor_marks"))


@app.route("/instructor/feedback")
def instructor_feedback():
    if not is_login() or session.get("user_type") != "instructor":
        flash("Please log in as an instructor.", "error")
        return redirect(url_for("login"))
    instructor = Person.query.filter_by(username=session["username"]).first()
    feedbacks = Feedback.query.filter_by(instructor_id=instructor.id).all()
    return render_template("instructor_Anon_feedback.html", feedbacks=feedbacks)


@app.route("/instructor/remark_requests")
def instructor_remark_requests():
    if not is_login() or session.get("user_type") != "instructor":
        flash("Please log in as an instructor.", "error")
        return redirect(url_for("login"))
    requests = RemarkRequest.query.all()
    remark_requests = []
    for item in requests:
        student = Person.query.get(item.student_id)
        remark_requests.append({
            "student_name": student.name if student else "Unknown",
            "assignment": item.assignment_name,
            "reason": item.reason,
            "status": item.status,
            "request_id": item.id
        })
    return render_template("instructor_remark_requests.html", remark_requests=remark_requests)


@app.route("/instructor/update_remark", methods=["POST"])
def update_remark():
    if not is_login() or session.get("user_type") != "instructor":
        flash("Please log in as an instructor.", "error")
        return redirect(url_for("login"))
    request_id = request.form["request_id"]
    new_status = request.form["status"]
    new_score = request.form.get("score", None)
    remark = RemarkRequest.query.get(request_id)
    if remark:
        remark.status = new_status
        db.session.commit()
        if new_status == "Approved" and new_score:
            try:
                new_score_float = float(new_score)
                if remark.mark_id:
                    mark_record = Mark.query.get(remark.mark_id)
                    if mark_record:
                        mark_record.mark = new_score_float
                        db.session.commit()
                        flash("Score has been updated.")
                else:
                    flash("Mark_id is invalid.")
            except ValueError:
                flash("Your input is invalid, please reenter again.")
        else:
            flash("Remark request(Reject) updated successfully.")
    else:
        flash("Remark request can't be found.")

    return redirect(url_for("instructor_remark_requests"))


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        student1 = Person(name="Student One", username="student1", email="student1@example.com",
                          password=bcrypt.generate_password_hash("student1").decode("utf-8"), user_type="student")
        student2 = Person(name="Student Two", username="student2", email="student2@example.com",
                          password=bcrypt.generate_password_hash("student2").decode("utf-8"), user_type="student")
        instructor1 = Person(name="Instructor One", username="instructor1", email="instructor1@example.com",
                             password=bcrypt.generate_password_hash("instructor1").decode("utf-8"),
                             user_type="instructor")
        instructor2 = Person(name="Instructor Two", username="instructor2", email="instructor2@example.com",
                             password=bcrypt.generate_password_hash("instructor2").decode("utf-8"),
                             user_type="instructor")
        mark1 = Mark(type="assignments", title="Assignment 1", mark=85, person_id=1, date_posted=datetime.now())
        mark2 = Mark(type="assignments", title="Assignment 2", mark=88, person_id=1, date_posted=datetime.now())
        mark3 = Mark(type="assignments", title="Assignment 3", mark=80, person_id=1, date_posted=datetime.now())
        mark4 = Mark(type="midterm", title="Midterm Exam", mark=92, person_id=1, date_posted=datetime.now())
        mark5 = Mark(type="labs", title="Lab 1", mark=94, person_id=1, date_posted=datetime.now())
        mark6 = Mark(type="labs", title="Lab 2", mark=90, person_id=1, date_posted=datetime.now())
        mark7 = Mark(type="labs", title="Lab 3", mark=95, person_id=1, date_posted=datetime.now())
        mark8 = Mark(type="labs", title="Lab 4", mark=93, person_id=1, date_posted=datetime.now())
        mark9 = Mark(type="final", title="Final Exam", mark=87, person_id=1, date_posted=datetime.now())
        mark10 = Mark(type="assignments", title="Assignment 1", mark=90, person_id=2, date_posted=datetime.now())
        mark11 = Mark(type="assignments", title="Assignment 2", mark=78, person_id=2, date_posted=datetime.now())
        mark12 = Mark(type="assignments", title="Assignment 3", mark=82, person_id=2, date_posted=datetime.now())
        mark13 = Mark(type="midterm", title="Midterm Exam", mark=85, person_id=2, date_posted=datetime.now())
        mark14 = Mark(type="labs", title="Lab 1", mark=88, person_id=2, date_posted=datetime.now())
        mark15 = Mark(type="labs", title="Lab 2", mark=84, person_id=2, date_posted=datetime.now())
        mark16 = Mark(type="labs", title="Lab 3", mark=90, person_id=2, date_posted=datetime.now())
        mark17 = Mark(type="labs", title="Lab 4", mark=92, person_id=2, date_posted=datetime.now())
        mark18 = Mark(type="final", title="Final Exam", mark=80, person_id=2, date_posted=datetime.now())
        remark_request1 = RemarkRequest(student_id=1, mark_id=3, assignment_name="Assignment 3",
                                        reason="I think there is a mistake grading Q2.", status="Pending",
                                        date_posted=datetime.now())
        remark_request2 = RemarkRequest(student_id=1, mark_id=7, assignment_name="Lab 3",
                                        reason="I write it clearly at line 3.", status="Pending",
                                        date_posted=datetime.now())
        remark_request3 = RemarkRequest(student_id=2, mark_id=13, assignment_name="Midterm Exam",
                                        reason="I calculate right at Q4.", status="Pending", date_posted=datetime.now())
        remark_request4 = RemarkRequest(student_id=2, mark_id=18, assignment_name="Final Exam",
                                        reason="I write at the top, you miss it.", status="Pending",
                                        date_posted=datetime.now())
        feedback1 = Feedback(status="Pending", like_teach="I love your teaching very well.",
                             improve_teach="I think that I am engaging in the course",
                             like_lab="I think that lab sessions are very interesting",
                             improve_lab="I pretty like the labs", instructor_id=3,
                             date_posted=datetime.now())
        feedback2 = Feedback(status="Pending", like_teach="I feel quite engaged in your lectures.",
                             improve_teach="Your speed might be a little bit fast.",
                             like_lab="I learned a lot in the labs",
                             improve_lab="I want TA to ask us more to enhance understanding.", instructor_id=4,
                             date_posted=datetime.now())
        feedback3 = Feedback(status="Pending", like_teach="I think that the teacher tells good.",
                             improve_teach="I find it hard to keep pace with teacher.",
                             like_lab="I find it hard to follow.",
                             improve_lab="It would be nice if you can slow down a little bit.", instructor_id=3,
                             date_posted=datetime.now())
        feedback4 = Feedback(status="Pending", like_teach="The teacher tells slowly, I love it.",
                             improve_teach="Nothing. I really love it.",
                             like_lab="I find it hard to follow.",
                             improve_lab="Please slow down a little bit.", instructor_id=4,
                             date_posted=datetime.now())

        if not Person.query.first():
            db.session.add_all([student1, student2, instructor1, instructor2])
            db.session.commit()
        if not Mark.query.first():
            db.session.add_all([mark1, mark2, mark3, mark4, mark5, mark6, mark7, mark8, mark9, mark10, mark11, mark12,
                                mark13, mark14, mark15, mark16, mark17, mark18])
            db.session.commit()
        if not RemarkRequest.query.first():
            db.session.add_all([remark_request1, remark_request2, remark_request3, remark_request4])
            db.session.commit()
        if not Feedback.query.first():
            db.session.add_all([feedback1, feedback2, feedback3, feedback4])
            db.session.commit()

        db.session.close()
    app.run(debug=True)
