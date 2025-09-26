"""
FastAPI Server
Provides REST API endpoints for the flight booking automation
Uses browser-use, Scrapybara, and Browserbase as per assignment requirements
"""

import asyncio
import json
import logging
from datetime import datetime
from typing import Dict, Any, Optional
import uvicorn
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

# Import automation components
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from main import FlightBookingOrchestrator
from config.settings import Config

logger = logging.getLogger(__name__)

# Pydantic models
class AutomationRequest(BaseModel):
    website: str = "makemytrip"
    mode: str = "ai_generated"  
    criteria: str = "lowest_price"
    manual_inputs: Optional[Dict[str, Any]] = None

class AutomationResponse(BaseModel):
    success: bool
    message: str
    run_id: Optional[str] = None
    results: Optional[Dict[str, Any]] = None

# FastAPI app
app = FastAPI(
    title="AI Flight Booking Automation API",
    description="REST API for automated flight booking using AI (browser-use + Scrapybara/Browserbase)",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173", 
        "http://localhost:3000", 
        "http://127.0.0.1:5173",
        "http://127.0.0.1:3000",
        "http://localhost:8000"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global state
config = Config()
active_runs = {}

@app.on_event("startup")
async def startup_event():
    """Initialize the application"""
    logger.info("Starting AI Flight Booking Automation API")
    logger.info("Tech Stack: browser-use + Scrapybara/Browserbase + Hugging Face")

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("Shutting down AI Flight Booking Automation API")

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "message": "AI Flight Booking Automation API",
        "status": "running",
        "version": "1.0.0",
        "tech_stack": {
            "browser_automation": "browser-use",
            "cloud_browsers": ["Scrapybara", "Browserbase"],
            "ai_models": "Hugging Face Transformers"
        },
        "timestamp": datetime.now().isoformat()
    }

@app.get("/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "config_loaded": bool(config),
        "output_dir": str(config.output_dir),
        "active_runs": len(active_runs),
        "assignment_compliance": {
            "browser_use": True,
            "scrapybara": bool(config.scrapybara_api_key),
            "browserbase": bool(config.browserbase_api_key),
            "huggingface": bool(config.huggingface_token)
        }
    }

@app.post("/api/run-automation")
async def run_automation_endpoint(request: AutomationRequest):
    """Start automation with real-time progress updates"""
    
    try:
        # Create orchestrator
        orchestrator = FlightBookingOrchestrator(config)
        
        # Setup progress tracking
        progress_updates = []
        
        def progress_callback(step, status, message):
            progress_data = {
                "step": step,
                "status": status, 
                "message": message,
                "timestamp": datetime.now().isoformat()
            }
            progress_updates.append(progress_data)
        
        orchestrator.set_progress_callback(progress_callback)
        
        # Create streaming response generator
        async def generate_progress():
            try:
                # Start automation in background
                task = asyncio.create_task(
                    orchestrator.run_automation(
                        website=request.website,
                        mode=request.mode,
                        criteria=request.criteria,
                        manual_inputs=request.manual_inputs
                    )
                )
                
                last_sent = 0
                
                # Send progress updates
                while not task.done():
                    # Send new progress updates
                    while last_sent < len(progress_updates):
                        update = progress_updates[last_sent]
                        step_index = _get_step_index(update["step"])
                        
                        yield f"data: {json.dumps({'type': 'progress', 'progress': update, 'step_index': step_index})}\n\n"
                        last_sent += 1
                    
                    await asyncio.sleep(0.5)  # Check every 500ms
                
                # Get final results
                results = await task
                
                # Send completion
                yield f"data: {json.dumps({'type': 'result', 'result': results})}\n\n"
                
            except Exception as e:
                logger.error(f"Automation failed: {e}")
                error_data = {
                    "type": "error",
                    "error": str(e),
                    "timestamp": datetime.now().isoformat()
                }
                yield f"data: {json.dumps(error_data)}\n\n"
        
        return StreamingResponse(
            generate_progress(),
            media_type="text/plain",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
            }
        )
        
    except Exception as e:
        logger.error(f"Failed to start automation: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/run-automation-sync", response_model=AutomationResponse)
async def run_automation_sync(request: AutomationRequest, background_tasks: BackgroundTasks):
    """Run automation synchronously (alternative endpoint)"""
    
    try:
        # Create orchestrator
        orchestrator = FlightBookingOrchestrator(config)
        
        # Run automation
        results = await orchestrator.run_automation(
            website=request.website,
            mode=request.mode,
            criteria=request.criteria,
            manual_inputs=request.manual_inputs
        )
        
        return AutomationResponse(
            success=True,
            message="Automation completed successfully",
            run_id=results["id"],
            results=results
        )
        
    except Exception as e:
        logger.error(f"Automation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/config")
async def get_config():
    """Get current configuration"""
    return {
        "websites": list(config.websites.keys()),
        "output_dir": str(config.output_dir),
        "ai_model": config.ai_model,
        "browser_headless": config.browser_headless,
        "default_route": config.default_route,
        "tech_stack_status": {
            "browser_use": "enabled",
            "scrapybara": "enabled" if config.scrapybara_api_key else "disabled",
            "browserbase": "enabled" if config.browserbase_api_key else "disabled",
            "huggingface": "enabled" if config.huggingface_token else "disabled"
        }
    }

@app.get("/api/results")
async def list_results():
    """List all saved results"""
    
    try:
        results_files = list(config.data_dir.glob("flight_booking_results_*.json"))
        results = []
        
        for file_path in sorted(results_files, reverse=True)[:10]:  # Latest 10
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    results.append({
                        "id": data.get("id"),
                        "timestamp": data.get("timestamp"),
                        "website": data.get("website"),
                        "airline": data.get("flight", {}).get("airline"),
                        "price": data.get("flight", {}).get("price"),
                        "file_path": str(file_path)
                    })
            except Exception as e:
                logger.warning(f"Failed to read result file {file_path}: {e}")
                continue
        
        return {"results": results}
        
    except Exception as e:
        logger.error(f"Failed to list results: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/results/{run_id}")
async def get_result(run_id: str):
    """Get specific result by run ID"""
    
    try:
        # Find result file
        result_files = config.data_dir.glob(f"*{run_id}*.json")
        
        for file_path in result_files:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                logger.warning(f"Failed to read result file {file_path}: {e}")
                continue
        
        raise HTTPException(status_code=404, detail=f"Result not found for run ID: {run_id}")
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get result: {e}")
        raise HTTPException(status_code=500, detail=str(e))

def _get_step_index(step_name: str) -> int:
    """Get step index for progress tracking"""
    
    step_mapping = {
        'ai_generation': 0,
        'browser_launch': 1, 
        'search': 2,
        'selection': 3,
        'form_filling': 4,
        'extraction': 5,
        'completion': 6,
        'error': 7
    }
    
    return step_mapping.get(step_name, 0)

if __name__ == "__main__":
    # Run the server
    uvicorn.run(
        "server:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
        log_level="info"
    )