#!/usr/bin/env python3
"""
AI-Powered Flight Booking Automation System
Main orchestration script for automating flight booking process
"""

import asyncio
import json
import logging
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, Any, Optional

# Import our modules
from config.settings import Config
from ai_generator.input_generator import AIInputGenerator
from browser_agent.automation_agent import BrowserAutomationAgent
from utils.data_extractor import DataExtractor
from utils.flight_selector import FlightSelector
from utils.reporter import Reporter
from utils.logger_setup import setup_logging

# Setup logging
logger = setup_logging()

class FlightBookingOrchestrator:
    """Main orchestrator for the flight booking automation process"""
    
    def __init__(self, config: Config):
        self.config = config
        self.ai_generator = AIInputGenerator(config)
        self.browser_agent = BrowserAutomationAgent(config)
        self.flight_selector = FlightSelector(config)
        self.data_extractor = DataExtractor(config)
        self.reporter = Reporter(config)
        self.progress_callback = None
        
    def set_progress_callback(self, callback):
        """Set callback function for progress updates"""
        self.progress_callback = callback
        
    def _update_progress(self, step: str, status: str, message: str):
        """Update progress and notify callback"""
        logger.info(f"{step}: {message} ({status})")
        if self.progress_callback:
            self.progress_callback(step, status, message)
    
    async def run_automation(
        self, 
        website: str = "makemytrip",
        mode: str = "ai_generated",
        criteria: str = "lowest_price",
        manual_inputs: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Main automation flow
        
        Args:
            website: Target website (makemytrip/goibibo)
            mode: Input mode (ai_generated/manual)
            criteria: Selection criteria (lowest_price/shortest_duration/earliest_departure)
            manual_inputs: Manual inputs if mode is manual
            
        Returns:
            Dict containing automation results
        """
        
        run_id = f"run_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        start_time = datetime.now()
        
        try:
            # Step 1: AI Input Generation
            self._update_progress("ai_generation", "running", "Generating travel inputs using AI...")
            
            if mode == "manual" and manual_inputs:
                travel_inputs = manual_inputs
                self._update_progress("ai_generation", "completed", "Using manual inputs")
            else:
                travel_inputs = await self.ai_generator.generate_travel_inputs()
                self._update_progress("ai_generation", "completed", f"Generated inputs for {travel_inputs.get('passenger_name', 'traveler')}")
            
            # Step 2: Browser Launch
            self._update_progress("browser_launch", "running", f"Launching browser and opening {website}...")
            await self.browser_agent.initialize()
            await self.browser_agent.navigate_to_website(website)
            self._update_progress("browser_launch", "completed", f"Successfully opened {website}")
            
            # Step 3: Flight Search
            self._update_progress("search", "running", "Searching for flights DEL → BOM...")
            search_results = await self.browser_agent.search_flights(
                origin="DEL",
                destination="BOM", 
                travel_date=travel_inputs.get("travel_date", "2025-02-01"),
                passengers=travel_inputs.get("passengers", 1)
            )
            self._update_progress("search", "completed", f"Found {len(search_results)} flights")
            
            # Step 4: Flight Selection
            self._update_progress("selection", "running", f"Selecting flight based on {criteria}...")
            selected_flight = await self.flight_selector.select_flight(search_results, criteria)
            await self.browser_agent.select_flight(selected_flight)
            self._update_progress("selection", "completed", f"Selected {selected_flight.get('airline', '')} flight")
            
            # Step 5: Form Filling
            self._update_progress("form_filling", "running", "Filling passenger details...")
            await self.browser_agent.fill_passenger_form(travel_inputs)
            self._update_progress("form_filling", "completed", "Form filled successfully")
            
            # Step 6: Data Extraction
            self._update_progress("extraction", "running", "Extracting flight details...")
            flight_details = await self.data_extractor.extract_flight_details()
            booking_details = await self.data_extractor.extract_booking_details()
            
            # Take screenshot
            screenshot_path = await self.browser_agent.take_screenshot(f"booking_{run_id}")
            self._update_progress("extraction", "completed", "Flight details extracted successfully")
            
            # Step 7: Completion
            self._update_progress("completion", "running", "Saving results...")
            
            # Compile results
            end_time = datetime.now()
            results = {
                "id": run_id,
                "timestamp": start_time.isoformat(),
                "website": website,
                "inputs": travel_inputs,
                "flight": flight_details,
                "booking": booking_details,
                "screenshot_path": screenshot_path,
                "run_metadata": {
                    "duration": str(end_time - start_time),
                    "browser": self.browser_agent.get_browser_info(),
                    "user_agent": await self.browser_agent.get_user_agent(),
                    "criteria": criteria,
                    "mode": mode
                },
                "raw_data": {
                    "search_results": search_results,
                    "selected_flight": selected_flight
                }
            }
            
            # Save results
            await self.reporter.save_results(results)
            await self.reporter.generate_html_report(results)
            
            self._update_progress("completion", "completed", f"Results saved - Run ID: {run_id}")
            
            return results
            
        except Exception as e:
            error_msg = f"Automation failed: {str(e)}"
            logger.error(error_msg, exc_info=True)
            self._update_progress("error", "error", error_msg)
            raise
            
        finally:
            # Cleanup
            if hasattr(self.browser_agent, 'page') and self.browser_agent.page:
                await self.browser_agent.cleanup()

async def main():
    """Main entry point for CLI usage"""
    import argparse
    
    parser = argparse.ArgumentParser(description="AI Flight Booking Automation")
    parser.add_argument("--website", choices=["makemytrip", "goibibo"], default="makemytrip")
    parser.add_argument("--mode", choices=["ai_generated", "manual"], default="ai_generated")
    parser.add_argument("--criteria", choices=["lowest_price", "shortest_duration", "earliest_departure"], default="lowest_price")
    parser.add_argument("--config", help="Path to config file")
    
    args = parser.parse_args()
    
    # Load configuration
    config = Config()
    if args.config:
        config.load_from_file(args.config)
    
    # Initialize orchestrator
    orchestrator = FlightBookingOrchestrator(config)
    
    # Run automation
    try:
        results = await orchestrator.run_automation(
            website=args.website,
            mode=args.mode,
            criteria=args.criteria
        )
        
        print(f"\n✅ Automation completed successfully!")
        print(f"Run ID: {results['id']}")
        print(f"Selected Flight: {results['flight']['airline']} {results['flight']['flightNo']}")
        print(f"Price: {results['flight']['price']}")
        print(f"Screenshot: {results['screenshot_path']}")
        
    except Exception as e:
        print(f"\n❌ Automation failed: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())