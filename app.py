from flask import Flask, render_template, request, jsonify
import hashlib
from datetime import datetime

app = Flask(__name__)

# Emission factors
EMISSION_FACTORS = {
    'coal': 2.42,
    'oil': 2.28,
    'gas': 1.89,
    'cement': 0.5,
    'flaring': 1.0,
    'other': 0.8
}

# Country data
COUNTRIES = {
    'USA': {'avg_emission': 15230, 'color': '#ff6b6b', 'name': 'United States'},
    'China': {'avg_emission': 7700, 'color': '#4ecdc4', 'name': 'China'},
    'India': {'avg_emission': 1900, 'color': '#45b7d1', 'name': 'India'},
    'Germany': {'avg_emission': 8800, 'color': '#96ceb4', 'name': 'Germany'},
    'UK': {'avg_emission': 5600, 'color': '#ffeaa7', 'name': 'United Kingdom'},
    'Japan': {'avg_emission': 8900, 'color': '#a8e6cf', 'name': 'Japan'},
    'Brazil': {'avg_emission': 2400, 'color': '#ffd3b6', 'name': 'Brazil'},
    'Australia': {'avg_emission': 15210, 'color': '#ffaaa5', 'name': 'Australia'},
}

blockchain_credits = []

def calculate_emission(data):
    """Calculate total carbon emission"""
    total = 0
    for source in ['coal', 'oil', 'gas', 'cement', 'flaring', 'other']:
        total += data.get(source, 0) * EMISSION_FACTORS.get(source, 1.0)
    total *= (data.get('per_capita', 1000) / 1000)
    return total

def get_emission_status(emission_kg):
    """Get emission status"""
    if emission_kg < 2000:
        return {'level': 'Excellent', 'color': '#4CAF50', 'icon': '🌟', 
                'message': 'You\'re a climate champion!'}
    elif emission_kg < 5000:
        return {'level': 'Good', 'color': '#8BC34A', 'icon': '👍', 
                'message': 'Good job! Keep improving.'}
    elif emission_kg < 10000:
        return {'level': 'Moderate', 'color': '#FFC107', 'icon': '⚠️', 
                'message': 'Consider reducing emissions.'}
    else:
        return {'level': 'High', 'color': '#F44336', 'icon': '🔥', 
                'message': 'Take action to reduce emissions!'}

def calculate_trees_needed(emission_kg):
    """Calculate trees needed"""
    return max(1, int(emission_kg / 21))

def generate_carbon_credit(user_name, emission_reduction):
    """Generate carbon credit"""
    credit = {
        'id': len(blockchain_credits) + 1,
        'owner': user_name,
        'amount': round(emission_reduction, 2),
        'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'hash': hashlib.sha256(f"{user_name}{emission_reduction}{datetime.now()}".encode()).hexdigest()[:16],
    }
    blockchain_credits.append(credit)
    return credit

@app.route('/', methods=['GET', 'POST'])
def index():
    """Home page with POST handling to retain data"""
    result = None
    inputs = {
        'coal': 0, 'oil': 0, 'gas': 0, 'cement': 0, 
        'flaring': 0, 'other': 0, 'per_capita': 1000
    }
    selected_country = 'India'
    user_name = 'User'
    
    if request.method == 'POST':
        try:
            # Get all form data
            user_name = request.form.get('user_name', 'User')
            selected_country = request.form.get('country', 'India')
            
            # Get emission inputs
            for field in inputs.keys():
                value = request.form.get(field, '0')
                inputs[field] = float(value) if value and value != '' else 0
            
            # Calculate emission
            total_emission_tons = calculate_emission(inputs)
            total_emission_kg = total_emission_tons * 1000
            
            # Get status and trees
            status = get_emission_status(total_emission_kg)
            trees_needed = calculate_trees_needed(total_emission_kg)
            
            # Country comparison
            country_info = COUNTRIES.get(selected_country, COUNTRIES['India'])
            country_avg = country_info['avg_emission']
            comparison_percent = (total_emission_kg / country_avg) * 100 if country_avg > 0 else 0
            
            # Generate carbon credit if applicable
            carbon_credit = None
            if total_emission_kg < country_avg:
                reduction = country_avg - total_emission_kg
                carbon_credit = generate_carbon_credit(user_name, reduction)
            
            result = {
                'emission_kg': round(total_emission_kg, 2),
                'emission_tons': round(total_emission_tons, 2),
                'status': status,
                'trees_needed': trees_needed,
                'country': selected_country,
                'country_avg': country_avg,
                'comparison_percent': round(comparison_percent, 2),
                'carbon_credit': carbon_credit,
                'user_name': user_name
            }
            
        except Exception as e:
            result = {'error': str(e)}
    
    # Pass inputs and selected country back to template for retention
    return render_template('index.html', 
                         countries=COUNTRIES,
                         inputs=inputs,
                         selected_country=selected_country,
                         user_name=user_name,
                         result=result)

@app.route('/api/credits')
def get_credits():
    """Get all blockchain credits"""
    return jsonify(blockchain_credits)

if __name__ == '__main__':
    app.run(debug=True)