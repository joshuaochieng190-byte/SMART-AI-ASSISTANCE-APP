# Add this code to flask_app.py after the add_symptoms route

# Route for adding vitals
@app.route('/visit/<int:visit_id>/add_vitals', methods=['GET', 'POST'])
@login_required
def add_vitals(visit_id):
    db.cursor.execute('''
        SELECT v.*, p.id, p.first_name, p.last_name
        FROM visits v JOIN patients p ON v.patient_id = p.id WHERE v.id = ?
    ''', (visit_id,))
    visit = db.cursor.fetchone()
    
    if not visit:
        return redirect('/dashboard')
    
    patient_id = visit[6]
    
    if re