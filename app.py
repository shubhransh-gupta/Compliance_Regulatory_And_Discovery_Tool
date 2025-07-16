"""
Main Flask application - Clean and modular version
"""
from flask import Flask, render_template, request, jsonify, redirect, url_for
import json
from backend.database import DatabaseManager
from backend.ai_service import AIService
from backend.scraper_service import ScraperService
from backend.background_service import BackgroundService
from backend.config import Config

app = Flask(__name__)

# Initialize services
db_manager = DatabaseManager()
ai_service = AIService()
scraper_service = ScraperService()
background_service = BackgroundService()

# Routes
@app.route('/')
def index():
    """Homepage"""
    return render_template('index.html')

@app.route('/setup')
def setup():
    """Organization setup page"""
    return render_template('setup.html')

@app.route('/company_setup')
def company_setup():
    """Company configuration page"""
    return render_template('company_setup.html')

@app.route('/circular/<int:circular_id>')
def circular_details(circular_id):
    """Circular details page"""
    circular = db_manager.get_circular_by_id(circular_id)
    if not circular:
        flash('Circular not found', 'danger')
        return redirect(url_for('dashboard'))
    return render_template('circular_details.html', circular=circular)

@app.route('/dashboard')
@app.route('/dashboard/<int:page>')
def dashboard(page=1):
    """Dashboard page with pagination and filtering"""
    # Get filter parameters from request
    regulator_filter = request.args.get('regulator', '')
    status_filter = request.args.get('status', '')
    risk_filter = request.args.get('risk', '')
    
    # Get paginated circulars with filters
    per_page = Config.CIRCULARS_PER_PAGE
    filters = {}
    if regulator_filter:
        filters['source'] = regulator_filter  # Changed from 'regulator' to 'source' to match database column
        # Debug print to see what's being filtered
        print(f"Filtering by regulator: {regulator_filter}")
    if status_filter:
        filters['status'] = status_filter
        print(f"Filtering by status: {status_filter}")
    if risk_filter:
        filters['severity'] = risk_filter  # Changed from 'risk' to 'severity' to match database column
        print(f"Filtering by risk: {risk_filter}")
        
    # Use company-filtered circulars instead of all circulars
    result = db_manager.get_circulars_filtered_by_company(page, per_page, regulator_filter, status_filter, risk_filter)
    circulars = result['circulars']
    total_count = result['total_count']
    
    # Calculate pagination info
    total_pages = max(1, (total_count + per_page - 1) // per_page)
    has_prev = page > 1
    has_next = page < total_pages
    
    # Get organizations for filtering
    organizations = db_manager.get_organizations()
    
    # Get statistics for charts
    # 1. Regulatory Distribution
    regulator_stats = db_manager.get_regulator_distribution(filters=filters)
    
    # 2. Risk Distribution
    risk_stats = db_manager.get_risk_distribution(filters=filters)
    
    # 3. Compliance Status
    status_stats = db_manager.get_compliance_status(filters=filters)
    
    # 4. Monthly Trend
    monthly_trend = db_manager.get_monthly_trend()
    
    # Convert stats to JSON for charts
    chart_data = {
        'regulator_stats': json.dumps(regulator_stats),
        'risk_stats': json.dumps(risk_stats),
        'status_stats': json.dumps(status_stats),
        'monthly_trend': json.dumps(monthly_trend)
    }
    
    return render_template('dashboard_new.html', 
                         circulars=circulars,
                         page=page,
                         total_pages=total_pages,
                         has_prev=has_prev,
                         has_next=has_next,
                         total_count=total_count,
                         organizations=organizations,
                         chart_data=chart_data)

# API Routes
@app.route('/api/save_organization', methods=['POST'])
def save_organization():
    """Save organization data"""
    try:
        data = request.json
        org_id = db_manager.save_organization(data)
        return jsonify({'success': True, 'org_id': org_id})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/update_status', methods=['POST'])
def update_status():
    """Update circular status"""
    try:
        data = request.get_json()
        circular_id = data.get('circular_id')
        new_status = data.get('status')
        
        db_manager.update_circular_status(circular_id, new_status)
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/refresh_circulars', methods=['POST'])
def refresh_circulars():
    """Manual refresh of circulars"""
    try:
        print("Manual refresh triggered...")
        new_count = background_service.update_circulars()
        return jsonify({
            'success': True, 
            'message': f'Circulars refreshed successfully! Added {new_count} new circulars.'
        })
    except Exception as e:
        print(f"Error during manual refresh: {e}")
        return jsonify({'success': False, 'message': str(e)})

# Company Configuration API Endpoints
@app.route('/api/get_company_config', methods=['GET'])
def get_company_config():
    """Get company configuration from the new Company table"""
    try:
        config = db_manager.get_company()
        return jsonify({'success': True, 'config': config})
    except Exception as e:
        print(f"Error getting company config: {str(e)}")
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/save_company_config', methods=['POST'])
def save_company_config():
    """Save company configuration to the new Company table"""
    try:
        data = request.json
        # Save to the new Company table
        result = db_manager.save_company(data)
        if result:
            return jsonify({'success': True})
        else:
            return jsonify({'success': False, 'error': 'Failed to save company data'})
    except Exception as e:
        print(f"Error saving company config: {str(e)}")
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/save_team', methods=['POST'])
def save_team():
    """Save team information"""
    try:
        data = request.json
        
        # Validate required fields
        if not data.get('name'):
            return jsonify({'success': False, 'error': 'Team name is required'})
        
        result = db_manager.save_team(data)
        return jsonify({'success': result})
    except Exception as e:
        print(f"Error saving team: {str(e)}")
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/enhance_analysis', methods=['POST'])
def enhance_analysis():
    """Trigger enhanced AI analysis of all circulars"""
    try:
        result = db_manager.enhance_circular_analysis()
        if result:
            return jsonify({'success': True, 'message': 'Enhanced analysis completed successfully'})
        else:
            return jsonify({'success': False, 'error': 'Enhanced analysis failed'})
    except Exception as e:
        print(f"Error during enhanced analysis: {str(e)}")
        return jsonify({'success': False, 'error': str(e)})

# Legacy API route for backward compatibility
@app.route('/api/update_circular_status', methods=['POST'])
def update_circular_status():
    """Legacy route - redirects to update_status"""
    return update_status()

if __name__ == '__main__':
    # Initialize database
    db_manager.init_db()
    
    # Start background service
    background_service.start_background_service()
    
    # Run initial update
    print("Running initial circular update...")
    background_service.update_circulars()
    
    # Start Flask application
    print(f"Starting Flask application on {Config.HOST}:{Config.PORT}...")
    app.run(debug=Config.DEBUG, host=Config.HOST, port=Config.PORT)
