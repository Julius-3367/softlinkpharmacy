/** @odoo-module **/

import { Component, useState, onWillStart } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { jsonrpc } from "@web/core/network/rpc";

export class PharmacyDashboard extends Component {
    setup() {
        this.orm = useService("orm");
        this.state = useState({
            stats: {
                today_revenue: 0,
                today_sales: 0,
                week_revenue: 0,
                month_revenue: 0,
                low_stock: 0,
                out_of_stock: 0,
                near_expiry: 0,
                expired: 0,
                pending_prescriptions: 0,
                pending_approvals: 0,
            },
            topSellers: [],
            dailySales: [],
            alerts: {
                low_stock: [],
                near_expiry: [],
            },
            loading: true,
        });

        onWillStart(async () => {
            await this.loadDashboardData();
        });
    }

    async loadDashboardData() {
        try {
            this.state.loading = true;
            const data = await jsonrpc('/pharmacy/dashboard/data', {});
            
            if (data && data.stats) {
                this.state.stats = data.stats;
                this.state.topSellers = data.top_sellers || [];
                this.state.dailySales = data.daily_sales || [];
                this.state.alerts = data.alerts || { low_stock: [], near_expiry: [] };
                console.log('Dashboard data loaded:', data);
            } else {
                console.warn('Dashboard returned empty data');
            }
            
            this.state.loading = false;
            
            // Render charts after data loads
            setTimeout(() => this.renderCharts(), 100);
        } catch (error) {
            console.error('Error loading dashboard:', error);
            this.state.loading = false;
        }
    }

    renderCharts() {
        // Daily Sales Chart
        const salesCanvas = document.getElementById('dailySalesChart');
        if (salesCanvas && this.state.dailySales.length > 0) {
            const ctx = salesCanvas.getContext('2d');
            this.drawSalesChart(ctx, this.state.dailySales);
        }

        // Top Sellers Chart
        const sellersCanvas = document.getElementById('topSellersChart');
        if (sellersCanvas && this.state.topSellers.length > 0) {
            const ctx = sellersCanvas.getContext('2d');
            this.drawTopSellersChart(ctx, this.state.topSellers);
        }
    }

    drawSalesChart(ctx, data) {
        const canvas = ctx.canvas;
        const width = canvas.width;
        const height = canvas.height;
        const padding = 40;
        
        ctx.clearRect(0, 0, width, height);
        
        // Find max value
        const maxRevenue = Math.max(...data.map(d => d.revenue), 1);
        
        // Draw axes
        ctx.strokeStyle = '#ddd';
        ctx.lineWidth = 1;
        ctx.beginPath();
        ctx.moveTo(padding, padding);
        ctx.lineTo(padding, height - padding);
        ctx.lineTo(width - padding, height - padding);
        ctx.stroke();
        
        // Draw bars
        const barWidth = (width - 2 * padding) / data.length - 10;
        ctx.fillStyle = '#28a745';
        
        data.forEach((day, index) => {
            const barHeight = (day.revenue / maxRevenue) * (height - 2 * padding);
            const x = padding + index * ((width - 2 * padding) / data.length) + 5;
            const y = height - padding - barHeight;
            
            ctx.fillRect(x, y, barWidth, barHeight);
            
            // Draw labels
            ctx.fillStyle = '#666';
            ctx.font = '10px Arial';
            ctx.textAlign = 'center';
            ctx.fillText(day.date, x + barWidth / 2, height - padding + 15);
            ctx.fillText(`KES ${day.revenue.toFixed(0)}`, x + barWidth / 2, y - 5);
        });
    }

    drawTopSellersChart(ctx, data) {
        const canvas = ctx.canvas;
        const width = canvas.width;
        const height = canvas.height;
        const padding = 40;
        
        ctx.clearRect(0, 0, width, height);
        
        // Find max value
        const maxRevenue = Math.max(...data.map(d => d.revenue), 1);
        
        // Draw horizontal bars
        const barHeight = (height - 2 * padding) / data.length - 10;
        const colors = ['#007bff', '#28a745', '#ffc107', '#17a2b8', '#6c757d'];
        
        data.forEach((item, index) => {
            const barWidth = (item.revenue / maxRevenue) * (width - 2 * padding - 120);
            const y = padding + index * ((height - 2 * padding) / data.length) + 5;
            
            ctx.fillStyle = colors[index] || '#6c757d';
            ctx.fillRect(padding + 120, y, barWidth, barHeight);
            
            // Draw labels
            ctx.fillStyle = '#333';
            ctx.font = '11px Arial';
            ctx.textAlign = 'right';
            ctx.fillText(item.name.substring(0, 15), padding + 115, y + barHeight / 2 + 4);
            
            ctx.textAlign = 'left';
            ctx.fillText(`KES ${item.revenue.toFixed(0)}`, padding + 125 + barWidth, y + barHeight / 2 + 4);
        });
    }

    formatCurrency(amount) {
        const value = amount || 0;
        return `KES ${value.toLocaleString('en-KE', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
    }

    async refresh() {
        this.state.loading = true;
        await this.loadDashboardData();
    }
}

PharmacyDashboard.template = "softlinkpharmacy.Dashboard";

registry.category("actions").add("pharmacy_dashboard", PharmacyDashboard);
