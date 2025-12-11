/**
 * Real-time Odoo Data Connector
 * Connects dashboard to PostgreSQL API for live data updates
 */

class RealtimeOdooConnector {
    constructor(apiUrl = 'http://localhost:5000') {
        this.apiUrl = apiUrl;
        this.refreshInterval = null;
        this.autoRefreshSeconds = 30; // Auto-refresh every 30 seconds
    }

    /**
     * Check API health
     */
    async checkHealth() {
        try {
            const response = await fetch(`${this.apiUrl}/api/health`);
            const data = await response.json();
            console.log('✅ API Health:', data.status);
            return data.status === 'ok';
        } catch (error) {
            console.error('❌ API Health Check Failed:', error);
            return false;
        }
    }

    /**
     * Load sales data from Odoo
     */
    async loadSalesData(dateFrom = null, dateTo = null) {
        try {
            let url = `${this.apiUrl}/api/sales`;
            
            // Add date filters if provided
            const params = new URLSearchParams();
            if (dateFrom) params.append('date_from', dateFrom);
            if (dateTo) params.append('date_to', dateTo);
            
            if (params.toString()) {
                url += `?${params.toString()}`;
            }

            const response = await fetch(url);
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            
            const data = await response.json();
            console.log(`📊 Loaded ${data.length} sales orders from Odoo`);
            return data;
        } catch (error) {
            console.error('❌ Error loading sales data:', error);
            throw error;
        }
    }

    /**
     * Load leads data from Odoo
     */
    async loadLeadsData() {
        try {
            const response = await fetch(`${this.apiUrl}/api/leads`);
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            
            const data = await response.json();
            console.log(`🎯 Loaded ${data.length} leads from Odoo`);
            return data;
        } catch (error) {
            console.error('❌ Error loading leads data:', error);
            throw error;
        }
    }

    /**
     * Load products data from Odoo
     */
    async loadProductsData() {
        try {
            const response = await fetch(`${this.apiUrl}/api/products`);
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            
            const data = await response.json();
            console.log(`📦 Loaded ${data.length} products from Odoo`);
            return data;
        } catch (error) {
            console.error('❌ Error loading products data:', error);
            throw error;
        }
    }

    /**
     * Load all data from Odoo
     */
    async loadAllData() {
        try {
            console.log('🔄 Loading all data from Odoo...');
            
            const [sales, leads, products] = await Promise.all([
                this.loadSalesData(),
                this.loadLeadsData(),
                this.loadProductsData()
            ]);

            return {
                sales,
                leads,
                products,
                timestamp: new Date().toISOString()
            };
        } catch (error) {
            console.error('❌ Error loading all data:', error);
            throw error;
        }
    }

    /**
     * Start auto-refresh
     */
    startAutoRefresh(callback, seconds = this.autoRefreshSeconds) {
        console.log(`🔄 Starting auto-refresh every ${seconds} seconds`);
        
        // Stop existing interval if any
        this.stopAutoRefresh();
        
        // Set new interval
        this.refreshInterval = setInterval(async () => {
            try {
                console.log('🔄 Auto-refreshing data...');
                const data = await this.loadAllData();
                if (callback) {
                    callback(data);
                }
            } catch (error) {
                console.error('❌ Auto-refresh error:', error);
            }
        }, seconds * 1000);
    }

    /**
     * Stop auto-refresh
     */
    stopAutoRefresh() {
        if (this.refreshInterval) {
            clearInterval(this.refreshInterval);
            this.refreshInterval = null;
            console.log('⏸️ Auto-refresh stopped');
        }
    }

    /**
     * Refresh all data and trigger update
     */
    async refresh() {
        try {
            const response = await fetch(`${this.apiUrl}/api/refresh`, {
                method: 'POST'
            });
            
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            
            const result = await response.json();
            console.log('✅ Data refreshed:', result);
            return result;
        } catch (error) {
            console.error('❌ Refresh error:', error);
            throw error;
        }
    }
}

// Export for use in dashboard
if (typeof window !== 'undefined') {
    window.RealtimeOdooConnector = RealtimeOdooConnector;
}
