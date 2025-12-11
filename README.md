# 📊 Real-time Odoo Sales Analytics Dashboard

## 🎯 Features
- ✅ **Real-time data** from Odoo PostgreSQL
- ✅ **Auto-refresh** every 30 seconds
- ✅ **5 analytical pages**: Sales Overview, Pipeline & Forecast, Performance, Lead Quality, Product Analysis
- ✅ **Interactive charts** with Chart.js
- ✅ **Responsive design** with Truongfoods branding

## ⚡ Quick Start

### 1. Install Dependencies
```bash
pip3 install -r requirements.txt
```

### 2. Configure Database
Edit `odoo-api-server.py`:
```python
DB_CONFIG = {
    'host': 'localhost',      # Your PostgreSQL host
    'port': 5432,
    'database': 'odoo',       # Your Odoo database
    'user': 'odoo',
    'password': 'odoo'
}
```

### 3. Start API Server
```bash
python3 odoo-api-server.py
```

### 4. Open Dashboard
Navigate to:
```
http://localhost/Truongfood-bi/Sales%20Analytics%20Dashboard.html
```

### 5. Load Real-time Data
- Click **"Load from Odoo"** button
- Enable **"Auto-refresh"** checkbox
- Data updates every 30 seconds automatically! 🎉

## 📁 Files Structure

```
├── Sales Analytics Dashboard.html  # Main dashboard
├── style.css                       # Styles with Truongfoods colors
├── realtime-connector.js           # JavaScript Odoo connector
├── odoo-api-server.py             # Python Flask API server
├── requirements.txt                # Python dependencies
├── start-dashboard.sh             # Quick start script
└── REALTIME_SETUP.md              # Detailed setup guide
```

## 🐳 Docker Setup

If your Odoo is in Docker, find credentials:
```bash
# List containers
docker ps

# Inspect Odoo container
docker inspect <container_name> | grep -A 10 Env

# Get PostgreSQL IP if needed
docker inspect <postgres_container> | grep IPAddress
```

## 🔍 Testing

Test API endpoints:
```bash
# Health check
curl http://localhost:5000/api/health

# Get sales data
curl http://localhost:5000/api/sales

# Get leads
curl http://localhost:5000/api/leads

# Get products
curl http://localhost:5000/api/products
```

## 📊 Dashboard Pages

1. **Sales Overview** - Revenue, orders, trends
2. **Pipeline & Forecast** - CRM pipeline funnel
3. **Sales Performance** - Team performance metrics
4. **Lead Quality** - Lead analysis by priority
5. **Product Performance** - Best-selling products

## 🎨 Truongfoods Branding

Colors:
- Primary Green: `#2d7a3e`
- Accent Orange: `#ff8c42`
- Brown: `#8b4513`

## 🛠️ Troubleshooting

**Connection failed?**
- Check API server is running on port 5000
- Verify database credentials
- Check PostgreSQL is accessible

**CORS errors?**
- Already handled by Flask-CORS
- Check browser console for details

**No data loading?**
- Verify Odoo has data
- Check date filters
- Look at terminal for error logs

For detailed troubleshooting, see `REALTIME_SETUP.md`

## 📝 License

Internal use for Truongfoods company.

---

**Built with ❤️ for Truongfoods.vn**
