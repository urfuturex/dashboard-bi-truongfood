"""
PostgreSQL Direct Connection for Odoo Dashboard
Connect directly to Odoo PostgreSQL database for real-time data
"""

import psycopg2
from psycopg2.extras import RealDictCursor
from flask import Flask, jsonify, request
from flask_cors import CORS
from datetime import datetime, timedelta
import json
import os

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend

# Salesperson email to name mapping
SALESPERSON_MAPPING = {
    'toandep04@gmail.com': 'Đỗ Tiến Toàn',
    'nguyenquynhga2@gmail.com': 'Nguyễn Quỳnh Nga',
    'nguyenxuanhieu@gmail.com': 'Nguyễn Xuân Hiếu',
    'tranthikhanhhuyen@gmail.com': 'Trần Thị Khánh Huyền',
    'dauklhanhlinh@gmail.com': 'Đậu Khánh Linh'
}

def get_salesperson_name(email):
    """Convert email to Vietnamese name"""
    return SALESPERSON_MAPPING.get(email, email)

# Database configuration - support both direct and Docker deployment
DB_CONFIG = {
    'host': os.getenv('DB_HOST', '172.17.0.2'),  # Docker container IP or hostname
    'port': int(os.getenv('DB_PORT', 5432)),
    'database': os.getenv('DB_NAME', 'odoo'),
    'user': os.getenv('DB_USER', 'odoo'),
    'password': os.getenv('DB_PASSWORD', 'odoo')
}

def get_db_connection():
    """Create database connection"""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        return conn
    except Exception as e:
        print(f"❌ Database connection error: {e}")
        return None

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    conn = get_db_connection()
    if conn:
        conn.close()
        return jsonify({'status': 'ok', 'timestamp': datetime.now().isoformat()})
    return jsonify({'status': 'error', 'message': 'Cannot connect to database'}), 500

@app.route('/api/sales', methods=['GET'])
def get_sales_data():
    """Get sales orders from Odoo"""
    date_from = request.args.get('date_from', (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d'))
    date_to = request.args.get('date_to', datetime.now().strftime('%Y-%m-%d'))
    
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            query = """
                SELECT 
                    so.name as id,
                    so.date_order::date as date,
                    rp.name as customer,
                    ru.login as salesperson,
                    so.amount_total as total,
                    CASE 
                        WHEN so.state = 'sale' THEN 'Đơn bán hàng'
                        WHEN so.state = 'done' THEN 'Hoàn thành'
                        ELSE 'Báo giá'
                    END as status
                FROM sale_order so
                LEFT JOIN res_partner rp ON so.partner_id = rp.id
                LEFT JOIN res_users ru ON so.user_id = ru.id
                WHERE so.date_order::date >= %s 
                    AND so.date_order::date <= %s
                    AND so.state IN ('sale', 'done', 'sent')
                ORDER BY so.date_order DESC
            """
            
            cursor.execute(query, (date_from, date_to))
            results = cursor.fetchall()
            
            # Convert to JSON-serializable format
            data = []
            for row in results:
                data.append({
                    'id': row['id'],
                    'date': row['date'].strftime('%Y-%m-%d') if row['date'] else '',
                    'customer': row['customer'] or 'Unknown',
                    'salesperson': get_salesperson_name(row['salesperson']) if row['salesperson'] else 'Unknown',
                    'total': float(row['total']) if row['total'] else 0,
                    'status': row['status']
                })
            
            conn.close()
            return jsonify(data)
            
    except Exception as e:
        print(f"❌ Query error: {e}")
        conn.close()
        return jsonify({'error': str(e)}), 500

@app.route('/api/leads', methods=['GET'])
def get_leads_data():
    """Get CRM leads/opportunities from Odoo"""
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            query = """
                SELECT 
                    cl.name as opportunity,
                    cs.name as stage,
                    cl.probability,
                    rp.name as company,
                    cl.expected_revenue as revenue,
                    cl.priority,
                    ru.login as salesperson,
                    CASE 
                        WHEN cl.active = true THEN 'Đang chờ'
                        ELSE 'Đóng'
                    END as status
                FROM crm_lead cl
                LEFT JOIN crm_stage cs ON cl.stage_id = cs.id
                LEFT JOIN res_partner rp ON cl.partner_id = rp.id
                LEFT JOIN res_users ru ON cl.user_id = ru.id
                WHERE cl.type = 'opportunity'
                ORDER BY cl.expected_revenue DESC
            """
            
            cursor.execute(query)
            results = cursor.fetchall()
            
            priority_map = {'0': 'Thấp', '1': 'Phương tiện', '2': 'Cao', '3': 'Rất cao'}
            
            data = []
            for row in results:
                # Extract stage from JSONB
                stage = row['stage']
                if isinstance(stage, dict):
                    stage = stage.get('en_US') or stage.get('vi_VN') or 'New Lead'
                elif not stage:
                    stage = 'New Lead'
                
                # Extract company from JSONB
                company = row['company']
                if isinstance(company, dict):
                    company = company.get('vi_VN') or company.get('en_US') or ''
                elif not company:
                    company = ''
                
                data.append({
                    'opportunity': row['opportunity'] or 'Unknown',
                    'stage': stage,
                    'probability': float(row['probability']) if row['probability'] else 0,
                    'company': company,
                    'revenue': float(row['revenue']) if row['revenue'] else 0,
                    'priority': priority_map.get(row['priority'], 'Thấp'),
                    'salesperson': get_salesperson_name(row['salesperson']) if row['salesperson'] else 'Unknown',
                    'status': row['status']
                })
            
            conn.close()
            return jsonify(data)
            
    except Exception as e:
        print(f"❌ Query error: {e}")
        conn.close()
        return jsonify({'error': str(e)}), 500

@app.route('/api/products', methods=['GET'])
def get_products_data():
    """Get products with sales data from Odoo"""
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            query = """
                SELECT 
                    pt.name as product_name,
                    pt.list_price as price,
                    COALESCE(SUM(sol.product_uom_qty), 0) as qty_sold,
                    COALESCE(sq.quantity, 0) as inventory
                FROM product_product pp
                INNER JOIN product_template pt ON pp.product_tmpl_id = pt.id
                LEFT JOIN sale_order_line sol ON pp.id = sol.product_id 
                    AND sol.order_id IN (
                        SELECT id FROM sale_order 
                        WHERE state IN ('sale', 'done')
                    )
                LEFT JOIN stock_quant sq ON pp.id = sq.product_id
                WHERE pt.sale_ok = true
                GROUP BY pt.name, pt.list_price, sq.quantity
                ORDER BY qty_sold DESC
            """
            
            cursor.execute(query)
            results = cursor.fetchall()
            
            data = []
            for row in results:
                # Extract product name from JSONB (psycopg2 auto-parses to dict)
                product_name = row['product_name']
                if isinstance(product_name, dict):
                    product_name = product_name.get('vi_VN') or product_name.get('en_US') or 'Unknown'
                elif not product_name:
                    product_name = 'Unknown'
                    
                data.append({
                    'name': str(product_name),
                    'price': float(row['price']) if row['price'] else 0,
                    'qty_sold': int(row['qty_sold']) if row['qty_sold'] else 0,
                    'inventory': float(row['inventory']) if row['inventory'] else 0
                })
            
            conn.close()
            return jsonify(data)
            
    except Exception as e:
        print(f"❌ Query error: {e}")
        conn.close()
        return jsonify({'error': str(e)}), 500

@app.route('/api/refresh', methods=['POST'])
def refresh_all_data():
    """Refresh all dashboard data"""
    try:
        # Get all data
        sales = get_sales_data()
        leads = get_leads_data()
        products = get_products_data()
        
        return jsonify({
            'status': 'success',
            'timestamp': datetime.now().isoformat(),
            'counts': {
                'sales': len(sales.json) if hasattr(sales, 'json') else 0,
                'leads': len(leads.json) if hasattr(leads, 'json') else 0,
                'products': len(products.json) if hasattr(products, 'json') else 0
            }
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

if __name__ == '__main__':
    print("🚀 Starting Odoo Dashboard API Server...")
    print("📊 Dashboard API running on http://localhost:5000")
    print("🔗 Connect your dashboard to this API")
    print("\nEndpoints:")
    print("  GET  /api/health          - Health check")
    print("  GET  /api/sales           - Get sales orders")
    print("  GET  /api/leads           - Get CRM leads")
    print("  GET  /api/products        - Get products")
    print("  POST /api/refresh         - Refresh all data")
    
    app.run(host='0.0.0.0', port=5000, debug=True)
