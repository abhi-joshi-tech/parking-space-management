from flask import Flask, render_template, request, redirect, session
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)

# Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///parking.db'
app.config['SECRET_KEY'] = 'secretkey'

db = SQLAlchemy(app)

# =========================
# DATABASE MODELS
# =========================

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    username = db.Column(db.String(100), unique=True)
    password = db.Column(db.String(100))


class ParkingSlot(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    slot_number = db.Column(db.String(20))

    is_occupied = db.Column(db.Boolean, default=False)

    vehicle_number = db.Column(db.String(50))

    entry_time = db.Column(db.DateTime)


# =========================
# CREATE DATABASE
# =========================

with app.app_context():

    db.create_all()

    # Create default slots
    if ParkingSlot.query.count() == 0:

        for i in range(1, 11):

            slot = ParkingSlot(
                slot_number=f"SLOT-{i}"
            )

            db.session.add(slot)

        db.session.commit()


# =========================
# HOME PAGE
# =========================

@app.route('/')
def home():

    slots = ParkingSlot.query.all()

    return render_template(
        'index.html',
        slots=slots
    )


# =========================
# REGISTER
# =========================

@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        user = User(
            username=username,
            password=password
        )

        db.session.add(user)
        db.session.commit()

        return redirect('/login')

    return render_template('register.html')


# =========================
# LOGIN
# =========================

@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        user = User.query.filter_by(
            username=username,
            password=password
        ).first()

        if user:

            session['user'] = username

            return redirect('/dashboard')

    return render_template('login.html')


# =========================
# DASHBOARD
# =========================

@app.route('/dashboard')
def dashboard():

    if 'user' not in session:

        return redirect('/login')

    slots = ParkingSlot.query.all()

    return render_template(
        'dashboard.html',
        slots=slots
    )


# =========================
# BOOK SLOT
# =========================

@app.route('/book/<int:id>', methods=['POST'])
def book_slot(id):

    if 'user' not in session:

        return redirect('/login')

    slot = ParkingSlot.query.get(id)

    if not slot.is_occupied:

        slot.is_occupied = True

        slot.vehicle_number = request.form['vehicle_number']

        slot.entry_time = datetime.now()

        db.session.commit()

    return redirect('/dashboard')


# =========================
# RELEASE SLOT
# =========================

@app.route('/release/<int:id>')
def release_slot(id):

    if 'user' not in session:

        return redirect('/login')

    slot = ParkingSlot.query.get(id)

    if slot.is_occupied:

        exit_time = datetime.now()

        duration = exit_time - slot.entry_time

        print(f"Vehicle: {slot.vehicle_number}")
        print(f"Parking Duration: {duration}")

        slot.is_occupied = False
        slot.vehicle_number = None
        slot.entry_time = None

        db.session.commit()

    return redirect('/dashboard')


# =========================
# LOGOUT
# =========================

@app.route('/logout')
def logout():

    session.pop('user', None)

    return redirect('/')


# =========================
# RUN APP
# =========================

if __name__ == '__main__':

    app.run(debug=True)
    app.run(host='0.0.0.0', port=5000, debug=True)