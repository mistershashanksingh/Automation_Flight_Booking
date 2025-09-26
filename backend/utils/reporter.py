"""
Results Reporter
Generates reports and saves automation results
"""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, Any
import jinja2

logger = logging.getLogger(__name__)

class Reporter:
    """Generates reports and saves automation results"""
    
    def __init__(self, config):
        self.config = config
        
    async def save_results(self, results: Dict[str, Any]) -> str:
        """Save results to JSON file"""
        
        try:
            # Create filename with timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"flight_booking_results_{timestamp}.json"
            filepath = self.config.data_dir / filename
            
            # Save JSON data
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(results, f, indent=2, ensure_ascii=False, default=str)
            
            logger.info(f"Results saved to: {filepath}")
            return str(filepath)
            
        except Exception as e:
            logger.error(f"Failed to save results: {e}")
            raise
    
    async def generate_html_report(self, results: Dict[str, Any]) -> str:
        """Generate HTML report"""
        
        try:
            # Create HTML report
            html_content = self._create_html_report(results)
            
            # Save HTML file
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"flight_booking_report_{timestamp}.html"
            filepath = self.config.reports_dir / filename
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(html_content)
            
            logger.info(f"HTML report generated: {filepath}")
            return str(filepath)
            
        except Exception as e:
            logger.error(f"Failed to generate HTML report: {e}")
            raise
    
    def _create_html_report(self, results: Dict[str, Any]) -> str:
        """Create HTML report content"""
        
        html_template = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Flight Booking Automation Report</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            line-height: 1.6;
            color: #333;
            background: #f5f7fa;
            padding: 20px;
        }
        
        .container {
            max-width: 1000px;
            margin: 0 auto;
            background: white;
            border-radius: 12px;
            box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
            overflow: hidden;
        }
        
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            text-align: center;
        }
        
        .header h1 {
            font-size: 2.5rem;
            margin-bottom: 10px;
        }
        
        .header p {
            opacity: 0.9;
            font-size: 1.1rem;
        }
        
        .content {
            padding: 30px;
        }
        
        .section {
            margin-bottom: 30px;
            padding: 25px;
            background: #f8fafc;
            border-radius: 8px;
            border-left: 4px solid #667eea;
        }
        
        .section h2 {
            color: #2d3748;
            margin-bottom: 15px;
            font-size: 1.5rem;
        }
        
        .flight-card {
            background: white;
            border-radius: 8px;
            padding: 25px;
            box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
            margin: 20px 0;
        }
        
        .flight-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 20px;
            padding-bottom: 15px;
            border-bottom: 2px solid #e2e8f0;
        }
        
        .airline-info {
            display: flex;
            align-items: center;
            gap: 15px;
        }
        
        .airline-name {
            font-size: 1.5rem;
            font-weight: 600;
            color: #2d3748;
        }
        
        .flight-number {
            background: #667eea;
            color: white;
            padding: 6px 12px;
            border-radius: 20px;
            font-weight: 600;
            font-size: 0.9rem;
        }
        
        .price {
            font-size: 2rem;
            font-weight: 700;
            color: #38a169;
        }
        
        .flight-details {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-top: 20px;
        }
        
        .detail-item {
            text-align: center;
            padding: 15px;
            background: #f7fafc;
            border-radius: 8px;
        }
        
        .detail-label {
            font-size: 0.9rem;
            color: #718096;
            margin-bottom: 5px;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }
        
        .detail-value {
            font-size: 1.2rem;
            font-weight: 600;
            color: #2d3748;
        }
        
        .metadata {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 15px;
        }
        
        .meta-item {
            padding: 15px;
            background: white;
            border-radius: 6px;
            border: 1px solid #e2e8f0;
        }
        
        .meta-label {
            font-size: 0.85rem;
            color: #718096;
            margin-bottom: 5px;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }
        
        .meta-value {
            font-weight: 600;
            color: #2d3748;
        }
        
        .status-badge {
            display: inline-block;
            padding: 6px 14px;
            border-radius: 20px;
            font-size: 0.85rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }
        
        .status-success {
            background: #c6f6d5;
            color: #22543d;
        }
        
        .status-pending {
            background: #fed7aa;
            color: #9c2a00;
        }
        
        .screenshot-section {
            text-align: center;
            margin: 20px 0;
        }
        
        .screenshot-button {
            display: inline-block;
            padding: 12px 24px;
            background: #667eea;
            color: white;
            text-decoration: none;
            border-radius: 8px;
            font-weight: 600;
            transition: background 0.3s ease;
        }
        
        .screenshot-button:hover {
            background: #5a67d8;
        }
        
        .footer {
            background: #2d3748;
            color: white;
            padding: 20px;
            text-align: center;
            margin-top: 30px;
        }
        
        @media (max-width: 768px) {
            .flight-header {
                flex-direction: column;
                gap: 15px;
                text-align: center;
            }
            
            .flight-details {
                grid-template-columns: 1fr;
            }
            
            .metadata {
                grid-template-columns: 1fr;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>✈️ Flight Booking Report</h1>
            <p>AI-Powered Automation Results</p>
        </div>
        
        <div class="content">
            <!-- Flight Information -->
            <div class="section">
                <h2>🎯 Selected Flight</h2>
                <div class="flight-card">
                    <div class="flight-header">
                        <div class="airline-info">
                            <div class="airline-name">{{ flight.airline }}</div>
                            <div class="flight-number">{{ flight.flightNo }}</div>
                        </div>
                        <div class="price">{{ flight.price }}</div>
                    </div>
                    
                    <div class="flight-details">
                        <div class="detail-item">
                            <div class="detail-label">Departure</div>
                            <div class="detail-value">{{ flight.departure_time }}</div>
                            <div style="font-size: 0.9rem; color: #718096; margin-top: 5px;">{{ flight.departure }}</div>
                        </div>
                        
                        <div class="detail-item">
                            <div class="detail-label">Arrival</div>
                            <div class="detail-value">{{ flight.arrival_time }}</div>
                            <div style="font-size: 0.9rem; color: #718096; margin-top: 5px;">{{ flight.arrival }}</div>
                        </div>
                        
                        <div class="detail-item">
                            <div class="detail-label">Duration</div>
                            <div class="detail-value">{{ flight.duration }}</div>
                        </div>
                        
                        <div class="detail-item">
                            <div class="detail-label">Price</div>
                            <div class="detail-value">{{ flight.price }}</div>
                        </div>
                    </div>
                </div>
            </div>
            
            <!-- Booking Information -->
            <div class="section">
                <h2>📋 Booking Details</h2>
                <div class="metadata">
                    <div class="meta-item">
                        <div class="meta-label">PNR Number</div>
                        <div class="meta-value">{{ booking.pnr }}</div>
                    </div>
                    
                    <div class="meta-item">
                        <div class="meta-label">Booking Reference</div>
                        <div class="meta-value">{{ booking.booking_reference }}</div>
                    </div>
                    
                    <div class="meta-item">
                        <div class="meta-label">Status</div>
                        <div class="meta-value">
                            <span class="status-badge status-pending">{{ booking.booking_status }}</span>
                        </div>
                    </div>
                    
                    <div class="meta-item">
                        <div class="meta-label">Total Amount</div>
                        <div class="meta-value">{{ booking.total_amount }}</div>
                    </div>
                </div>
            </div>
            
            <!-- Passenger Information -->
            <div class="section">
                <h2>👤 Passenger Information</h2>
                <div class="metadata">
                    <div class="meta-item">
                        <div class="meta-label">Name</div>
                        <div class="meta-value">{{ inputs.passenger_name }}</div>
                    </div>
                    
                    <div class="meta-item">
                        <div class="meta-label">Email</div>
                        <div class="meta-value">{{ inputs.email }}</div>
                    </div>
                    
                    <div class="meta-item">
                        <div class="meta-label">Phone</div>
                        <div class="meta-value">{{ inputs.phone }}</div>
                    </div>
                    
                    <div class="meta-item">
                        <div class="meta-label">Travel Date</div>
                        <div class="meta-value">{{ inputs.travel_date }}</div>
                    </div>
                </div>
            </div>
            
            <!-- Screenshot Section -->
            <div class="section">
                <h2>📸 Screenshot</h2>
                <div class="screenshot-section">
                    <p style="margin-bottom: 15px;">Booking confirmation page screenshot captured</p>
                    <a href="{{ screenshot_path }}" class="screenshot-button" target="_blank">
                        View Screenshot
                    </a>
                </div>
            </div>
            
            <!-- Run Metadata -->
            <div class="section">
                <h2>⚙️ Run Information</h2>
                <div class="metadata">
                    <div class="meta-item">
                        <div class="meta-label">Run ID</div>
                        <div class="meta-value">{{ id }}</div>
                    </div>
                    
                    <div class="meta-item">
                        <div class="meta-label">Website</div>
                        <div class="meta-value">{{ website|title }}</div>
                    </div>
                    
                    <div class="meta-item">
                        <div class="meta-label">Duration</div>
                        <div class="meta-value">{{ run_metadata.duration }}</div>
                    </div>
                    
                    <div class="meta-item">
                        <div class="meta-label">Browser</div>
                        <div class="meta-value">{{ run_metadata.browser }}</div>
                    </div>
                    
                    <div class="meta-item">
                        <div class="meta-label">Timestamp</div>
                        <div class="meta-value">{{ timestamp }}</div>
                    </div>
                    
                    <div class="meta-item">
                        <div class="meta-label">Input Mode</div>
                        <div class="meta-value">{{ run_metadata.mode|title }}</div>
                    </div>
                </div>
            </div>
        </div>
        
        <div class="footer">
            <p>Generated by AI Flight Booking Automation System</p>
            <p style="opacity: 0.7; font-size: 0.9rem; margin-top: 5px;">
                Report generated on {{ report_timestamp }}
            </p>
        </div>
    </div>
</body>
</html>
        """
        
        # Prepare template data
        template_data = results.copy()
        template_data['report_timestamp'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Render template
        template = jinja2.Template(html_template)
        return template.render(**template_data)
    
    async def generate_summary_report(self, results_list: list) -> str:
        """Generate summary report for multiple runs"""
        
        if not results_list:
            return "No results to summarize"
        
        summary = {
            'total_runs': len(results_list),
            'successful_runs': sum(1 for r in results_list if r.get('flight', {}).get('airline') != 'N/A'),
            'average_price': self._calculate_average_price(results_list),
            'most_common_airline': self._find_most_common_airline(results_list),
            'average_duration': self._calculate_average_duration(results_list)
        }
        
        logger.info(f"Generated summary for {summary['total_runs']} runs")
        return json.dumps(summary, indent=2)
    
    def _calculate_average_price(self, results_list: list) -> str:
        """Calculate average price from results"""
        
        prices = []
        for result in results_list:
            price_str = result.get('flight', {}).get('price', '0')
            # Extract numeric value
            import re
            numbers = re.findall(r'\d+', price_str)
            if numbers:
                prices.append(int(''.join(numbers)))
        
        if prices:
            avg = sum(prices) / len(prices)
            return f"₹{int(avg):,}"
        
        return "N/A"
    
    def _find_most_common_airline(self, results_list: list) -> str:
        """Find most frequently selected airline"""
        
        airlines = {}
        for result in results_list:
            airline = result.get('flight', {}).get('airline', 'Unknown')
            airlines[airline] = airlines.get(airline, 0) + 1
        
        if airlines:
            return max(airlines, key=airlines.get)
        
        return "N/A"
    
    def _calculate_average_duration(self, results_list: list) -> str:
        """Calculate average flight duration"""
        
        durations = []
        for result in results_list:
            duration_str = result.get('flight', {}).get('duration', '0h 0m')
            # Parse duration
            import re
            h_match = re.search(r'(\d+)h', duration_str)
            m_match = re.search(r'(\d+)m', duration_str)
            
            hours = int(h_match.group(1)) if h_match else 0
            minutes = int(m_match.group(1)) if m_match else 0
            
            total_minutes = (hours * 60) + minutes
            if total_minutes > 0:
                durations.append(total_minutes)
        
        if durations:
            avg_minutes = sum(durations) / len(durations)
            hours = int(avg_minutes // 60)
            minutes = int(avg_minutes % 60)
            return f"{hours}h {minutes}m"
        
        return "N/A"