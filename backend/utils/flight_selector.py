"""
Flight Selection Logic
Implements intelligent flight selection based on different criteria
"""

import logging
from typing import List, Dict, Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

class FlightSelector:
    """Intelligent flight selection based on user criteria"""
    
    def __init__(self, config):
        self.config = config
    
    async def select_flight(
        self, 
        flights: List[Dict[str, Any]], 
        criteria: str = "lowest_price"
    ) -> Dict[str, Any]:
        """
        Select best flight based on criteria
        
        Args:
            flights: List of available flights
            criteria: Selection criteria (lowest_price/shortest_duration/earliest_departure)
            
        Returns:
            Selected flight data
        """
        
        if not flights:
            raise Exception("No flights available for selection")
        
        logger.info(f"Selecting flight using criteria: {criteria} from {len(flights)} options")
        
        # Clean and prepare flight data
        processed_flights = self._process_flight_data(flights)
        
        # Apply selection logic
        if criteria == "lowest_price":
            selected = self._select_cheapest_flight(processed_flights)
        elif criteria == "shortest_duration":
            selected = self._select_shortest_flight(processed_flights)
        elif criteria == "earliest_departure":
            selected = self._select_earliest_flight(processed_flights)
        else:
            logger.warning(f"Unknown criteria: {criteria}, defaulting to lowest_price")
            selected = self._select_cheapest_flight(processed_flights)
        
        logger.info(f"Selected flight: {selected['airline']} {selected['flight_no']} - {selected['price']}")
        return selected
    
    def _process_flight_data(self, flights: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Clean and standardize flight data for comparison"""
        
        processed = []
        
        for flight in flights:
            try:
                processed_flight = flight.copy()
                
                # Parse and standardize price
                processed_flight['price_numeric'] = self._parse_price(flight.get('price', '0'))
                
                # Parse and standardize duration
                processed_flight['duration_minutes'] = self._parse_duration(flight.get('duration', '0'))
                
                # Parse and standardize departure time
                processed_flight['departure_minutes'] = self._parse_time(flight.get('departure_time', '00:00'))
                
                # Add quality score
                processed_flight['quality_score'] = self._calculate_quality_score(processed_flight)
                
                processed.append(processed_flight)
                
            except Exception as e:
                logger.warning(f"Failed to process flight data: {e}")
                continue
        
        return processed
    
    def _parse_price(self, price_str: str) -> float:
        """Extract numeric price from price string"""
        
        if not price_str:
            return float('inf')  # Invalid price gets highest value
        
        try:
            # Remove currency symbols and commas
            price_clean = ''.join(c for c in price_str if c.isdigit() or c == '.')
            
            if price_clean:
                return float(price_clean)
            else:
                return float('inf')
                
        except Exception:
            return float('inf')
    
    def _parse_duration(self, duration_str: str) -> int:
        """Convert duration string to minutes"""
        
        if not duration_str:
            return 999999  # Invalid duration gets high value
        
        try:
            duration_clean = duration_str.lower().replace(' ', '')
            
            hours = 0
            minutes = 0
            
            # Parse "2h 30m" format
            if 'h' in duration_clean:
                h_parts = duration_clean.split('h')
                hours = int(''.join(c for c in h_parts[0] if c.isdigit()))
                
                if len(h_parts) > 1 and 'm' in h_parts[1]:
                    minutes = int(''.join(c for c in h_parts[1].replace('m', '') if c.isdigit()))
            
            # Parse "150m" format  
            elif 'm' in duration_clean:
                minutes = int(''.join(c for c in duration_clean.replace('m', '') if c.isdigit()))
            
            return (hours * 60) + minutes
            
        except Exception:
            return 999999
    
    def _parse_time(self, time_str: str) -> int:
        """Convert time string to minutes from midnight"""
        
        if not time_str:
            return 0
        
        try:
            # Handle "14:30" format
            if ':' in time_str:
                time_parts = time_str.split(':')
                hours = int(time_parts[0])
                minutes = int(time_parts[1])
                return (hours * 60) + minutes
            
            # Handle other formats
            time_clean = ''.join(c for c in time_str if c.isdigit())
            if len(time_clean) >= 4:
                hours = int(time_clean[:2])
                minutes = int(time_clean[2:4])
                return (hours * 60) + minutes
            
            return 0
            
        except Exception:
            return 0
    
    def _calculate_quality_score(self, flight: Dict[str, Any]) -> float:
        """Calculate overall quality score for flight"""
        
        score = 0.0
        
        # Price factor (lower is better)
        price = flight.get('price_numeric', float('inf'))
        if price < 5000:
            score += 30
        elif price < 7000:
            score += 20
        elif price < 10000:
            score += 10
        
        # Duration factor (shorter is better)
        duration = flight.get('duration_minutes', 999999)
        if duration < 180:  # Less than 3 hours
            score += 25
        elif duration < 240:  # Less than 4 hours
            score += 15
        elif duration < 300:  # Less than 5 hours
            score += 5
        
        # Airline preference
        airline = flight.get('airline', '').lower()
        preferred_airlines = ['indigo', 'vistara', 'air india']
        if any(pref in airline for pref in preferred_airlines):
            score += 15
        
        # Non-stop preference
        stops = flight.get('stops', '').lower()
        if 'non-stop' in stops or 'direct' in stops:
            score += 20
        
        # Departure time preference (avoid very early/late)
        departure_mins = flight.get('departure_minutes', 0)
        if 360 <= departure_mins <= 1200:  # 6 AM to 8 PM
            score += 10
        
        return score
    
    def _select_cheapest_flight(self, flights: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Select flight with lowest price"""
        
        return min(flights, key=lambda f: f['price_numeric'])
    
    def _select_shortest_flight(self, flights: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Select flight with shortest duration"""
        
        return min(flights, key=lambda f: f['duration_minutes'])
    
    def _select_earliest_flight(self, flights: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Select flight with earliest departure"""
        
        return min(flights, key=lambda f: f['departure_minutes'])
    
    def _select_best_quality(self, flights: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Select flight with best overall quality score"""
        
        return max(flights, key=lambda f: f['quality_score'])
    
    async def get_flight_recommendations(
        self, 
        flights: List[Dict[str, Any]], 
        count: int = 3
    ) -> List[Dict[str, Any]]:
        """Get top flight recommendations"""
        
        processed_flights = self._process_flight_data(flights)
        
        # Sort by quality score
        sorted_flights = sorted(processed_flights, key=lambda f: f['quality_score'], reverse=True)
        
        # Return top recommendations
        return sorted_flights[:count]
    
    def explain_selection(self, selected_flight: Dict[str, Any], criteria: str) -> str:
        """Explain why a particular flight was selected"""
        
        explanations = {
            "lowest_price": f"Selected for lowest price: {selected_flight.get('price', 'N/A')}",
            "shortest_duration": f"Selected for shortest duration: {selected_flight.get('duration', 'N/A')}",
            "earliest_departure": f"Selected for earliest departure: {selected_flight.get('departure_time', 'N/A')}",
        }
        
        return explanations.get(criteria, f"Selected based on {criteria} criteria")