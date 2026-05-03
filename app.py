from flask import Flask, render_template, request, redirect, session
from flask_sqlalchemy import SQLAlchemy
import os

app = Flask(__name__)
app.secret_key = 'secret'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///jobboard.db'

db = SQLAlchemy(app)

# MODELS
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100))
    password = db.Column(db.String(100))
    role = db.Column(db.String(20))

class Job(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200))
    company = db.Column(db.String(200))
    description = db.Column(db.Text)
    location = db.Column(db.String(100))
    salary = db.Column(db.String(50))

class Application(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer)
    job_id = db.Column(db.Integer)
    resume = db.Column(db.String(200))

# HOME
@app.route('/')
def home():
    jobs = Job.query.all()
    return render_template('home.html', jobs=jobs)

# JOBS
@app.route('/jobs')
def jobs():
    search = request.args.get('search')
    if search:
        jobs = Job.query.filter(Job.title.contains(search)).all()
    else:
        jobs = Job.query.all()
    return render_template('jobs.html', jobs=jobs)

# JOB DETAIL
@app.route('/job/<int:id>')
def job_detail(id):
    job = Job.query.get(id)
    return render_template('job_detail.html', job=job)

# REGISTER
@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        user = User(
            username=request.form['username'],
            password=request.form['password'],
            role=request.form['role']
        )
        db.session.add(user)
        db.session.commit()
        return redirect('/login')
    return render_template('register.html')

# LOGIN
@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(
            username=request.form['username'],
            password=request.form['password']
        ).first()
        if user:
            session['user_id'] = user.id
            session['role'] = user.role
            return redirect('/')
    return render_template('login.html')

# LOGOUT
@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

# EMPLOYER
@app.route('/employer', methods=['GET','POST'])
def employer():
    if session.get('role') != 'employer':
        return redirect('/login')

    if request.method == 'POST':
        job = Job(
            title=request.form['title'],
            company=request.form['company'],
            description=request.form['description'],
            location=request.form['location'],
            salary=request.form['salary']
        )
        db.session.add(job)
        db.session.commit()

    jobs = Job.query.all()
    return render_template('employer.html', jobs=jobs)

# CANDIDATE
@app.route('/candidate')
def candidate():
    if session.get('role') != 'candidate':
        return redirect('/login')

    apps = Application.query.filter_by(user_id=session['user_id']).all()
    return render_template('candidate.html', apps=apps)

# APPLY
@app.route('/apply/<int:id>', methods=['GET','POST'])
def apply(id):
    if request.method == 'POST':
        file = request.files['resume']

        if file:
            if not os.path.exists('uploads'):
                os.mkdir('uploads')

            filename = file.filename
            file.save(os.path.join('uploads', filename))

            app_data = Application(
                user_id=session['user_id'],
                job_id=id,
                resume=filename
            )
            db.session.add(app_data)
            db.session.commit()

            return """
            <h2>✅ Application Submitted Successfully!</h2>
            <p>Your resume has been uploaded.</p>

            <a href="/jobs">🔍 Browse More Jobs</a><br><br>
            <a href="/candidate">👤 View My Applications</a>
            """

    return render_template('apply.html')

# RUN
if __name__ == '__main__':
    with app.app_context():
        db.create_all()

        if Job.query.count() == 0:
            jobs = [
                Job(title="💻 Software Engineer", company="Google", description="Develop scalable apps", location="Hyderabad", salary="₹10 LPA"),
        Job(title="🎨 UI/UX Designer", company="Adobe", description="Design modern UI", location="Bangalore", salary="₹7 LPA"),
        Job(title="📊 Data Analyst", company="TCS", description="Analyze business data", location="Chennai", salary="₹6 LPA"),
        Job(title="🤖 Machine Learning Engineer", company="Infosys", description="Build ML models", location="Pune", salary="₹12 LPA"),
        Job(title="🌐 Web Developer", company="Amazon", description="Build websites", location="Delhi", salary="₹8 LPA"),
        Job(title="📱 Mobile App Developer", company="Flipkart", description="Android/iOS apps", location="Noida", salary="₹9 LPA"),
        Job(title="🔐 Cyber Security Analyst", company="Wipro", description="Secure systems", location="Hyderabad", salary="₹11 LPA"),
        Job(title="☁️ Cloud Engineer", company="IBM", description="Cloud infrastructure", location="Mumbai", salary="₹13 LPA"),
        Job(title="⚙️ DevOps Engineer", company="Accenture", description="CI/CD pipelines", location="Bangalore", salary="₹12 LPA"),
        Job(title="🧪 QA Tester", company="Capgemini", description="Test applications", location="Chennai", salary="₹5 LPA"),
        Job(title="📈 Business Analyst", company="Deloitte", description="Business insights", location="Gurgaon", salary="₹9 LPA"),
        Job(title="🖥️ Backend Developer", company="Microsoft", description="Server-side logic", location="Hyderabad", salary="₹14 LPA"),
        Job(title="🛒 E-commerce Manager", company="Meesho", description="Manage online store", location="Bangalore", salary="₹8 LPA"),
        Job(title="📣 Digital Marketing Executive", company="Zomato", description="Marketing campaigns", location="Delhi", salary="₹6 LPA"),
        Job(title="🎓 Intern - Software Developer", company="Startup", description="Learn and build", location="Remote", salary="₹2 LPA"),

            ]
            db.session.bulk_save_objects(jobs)
            db.session.commit()

    app.run(debug=True, port=5001)
