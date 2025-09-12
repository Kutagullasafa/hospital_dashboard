import os
import json
from flask import Flask, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'secret-key'

# Load patients from file if exists
DATA_FILE = 'patients.json'
if os.path.exists(DATA_FILE):
    with open(DATA_FILE, 'r') as f:
        try:
            patients = json.load(f)
        except json.JSONDecodeError:
            patients = []
else:
    patients = []


def load_users():
    if os.path.exists("users.json"):
        with open("users.json", "r") as f:
            return json.load(f)
    return []

@app.route('/', methods=['GET', 'POST'])
def home():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        users = load_users()
        for user in users:
            if user['username'] == username and check_password_hash(user['password'], password):
                return redirect(url_for('dashboard'))
        flash("Invalid username or password.")
        return redirect(url_for('home'))
    return render_template('login.html')


@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')  # No patients list by default

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        patient = {
            'id': len(patients) + 1,
            'first_name': request.form['first_name'],
            'middle_name': request.form['middle_name'],
            'last_name': request.form['last_name'],
            'dob': request.form['dob'],
            'age': request.form['age'],
            'gender': request.form['gender'],
            'membership': request.form['membership'],
            'phone': request.form['phone'],
            'email': request.form['email'],
            'country': request.form['country_custom'] if request.form['country_select'] == 'Other' else request.form['country_select'],
            'state': request.form['state_custom'] if request.form['state_select'] == 'Other' else request.form['state_select'],
            'diagnosis': request.form['diagnosis']
        }
        patients.append(patient)
        with open(DATA_FILE, 'w') as f:
            json.dump(patients, f, indent=4)
        flash('Patient registered successfully!')
        return redirect(url_for('register'))
    return render_template('register.html')

@app.route('/user-register', methods=['GET', 'POST'])
def user_register():
    if request.method == 'POST':
        new_user = {
            "username": request.form['username'],
            "password": generate_password_hash(request.form['password']),
            "security_question": request.form['security_question'],
            "security_answer": request.form['security_answer']
        }

        users = load_users()

        # Check if username already exists
        for user in users:
            if user['username'] == new_user['username']:
                flash("Username already exists. Please choose another.")
                return redirect(url_for('user_register'))

        users.append(new_user)

        with open("users.json", "w") as f:
            json.dump(users, f, indent=4)

        flash("User registered successfully. You can now log in.")
        return redirect(url_for('home'))

    return render_template('user_register.html')


@app.route('/patients')
def show_patients():
    return render_template('patients.html', patients=patients)

@app.route('/patients/general')
def general_patients():
    general_list = [p for p in patients if p['membership'].lower() == 'general']
    return render_template('patients.html', patients=general_list, heading="General Patients")

@app.route('/patients/premium')
def premium_patients():
    premium_list = [p for p in patients if p['membership'].lower() == 'premium']
    return render_template('patients.html', patients=premium_list, heading="Premium Patients")

@app.route('/patients/vpi')
def vpi_patients():
    vpi_list = [p for p in patients if p['membership'].lower() == 'vpi']
    return render_template('patients.html', patients=vpi_list, heading="VPI Patients")


@app.route('/search', methods=['POST'])
def search():
    name_query = request.form['name'].lower()
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r') as f:
            try:
                all_patients = json.load(f)
            except json.JSONDecodeError:
                all_patients = []
    else:
        all_patients = []
    results = [p for p in all_patients if name_query in p['first_name'].lower() 
               or name_query in p['middle_name'].lower() 
               or name_query in p['last_name'].lower()]
    return render_template('dashboard.html', patients=results, is_search=True)

@app.route('/delete/<int:patient_id>', methods=['POST'])
def delete_patient(patient_id):
    global patients
    patients = [p for p in patients if p['id'] != patient_id]
    with open(DATA_FILE, 'w') as f:
        json.dump(patients, f, indent=4)
    flash('Patient deleted successfully.')
    return redirect(url_for('show_patients'))

@app.route('/edit/<int:patient_id>', methods=['GET', 'POST'])
def edit_patient(patient_id):
    patient = next((p for p in patients if p['id'] == patient_id), None)
    if not patient:
        flash('Patient not found.')
        return redirect(url_for('show_patients'))
    if request.method == 'POST':
        patient['first_name'] = request.form['first_name']
        patient['middle_name'] = request.form['middle_name']
        patient['last_name'] = request.form['last_name']
        patient['dob'] = request.form['dob']
        patient['age'] = request.form['age']
        patient['gender'] = request.form['gender']
        patient['membership'] = request.form['membership']
        patient['phone'] = request.form['phone']
        patient['email'] = request.form['email']
        patient['country'] = request.form['country']
        patient['state'] = request.form['state']
        patient['diagnosis'] = request.form['diagnosis']
        with open(DATA_FILE, 'w') as f:
            json.dump(patients, f, indent=4)
        flash('Patient updated successfully.')
        return redirect(url_for('show_patients'))
    return render_template('edit.html', patient=patient)

@app.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        username = request.form.get('username')
        new_password = request.form.get('new_password')
        security_answer = request.form.get('security_answer')

        users = load_users()
        for user in users:
            if user['username'] == username:
                if user['security_answer'].lower() == security_answer.lower():
                    user['password'] = generate_password_hash(new_password)
                    with open('users.json', 'w') as f:
                        json.dump(users, f, indent=4)
                    flash('Password reset successfully.')
                    return redirect(url_for('home'))
                else:
                    flash('Incorrect security answer.')
                    return redirect(url_for('forgot_password'))

        flash('Username not found.')
        return redirect(url_for('forgot_password'))

    return render_template('forgot_password.html')



if __name__ == '__main__':
    app.run(debug=True)
