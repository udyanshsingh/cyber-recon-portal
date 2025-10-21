# ... (your existing imports and configuration - keeping everything the same)

# ... (all your existing classes and functions)

# ... (all your existing routes up to tools)

@app.route('/tools')
@login_required
def tools():
    """Additional cybersecurity tools"""
    return render_template('tools.html')

@app.route('/people-search')
@login_required
def people_search():
    """Advanced People Search Tool"""
    return render_template('people_search.html')

@app.route('/api/geoip/<ip>')
@login_required
def api_geoip(ip):
    """API endpoint for GeoIP lookup"""
    geoip_info = intel_service.get_geoip_info(ip)
    return jsonify(geoip_info if geoip_info else {'error': 'GeoIP lookup failed'})

# ... (rest of your existing routes)
