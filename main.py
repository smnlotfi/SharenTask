from ami_connection import AMIManager
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from typing import List, Dict, Any, Optional
import os
import sys
from dotenv import load_dotenv
from pydantic import BaseModel


class ExtensionStatus(BaseModel):
    """Model for extension status"""
    extension: str
    status: str

# Create FastAPI app
app = FastAPI(
    title="Asterisk Extension Status API",
    description="API for monitoring Asterisk extension status",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

# Global AMI manager instance
ami_manager = None

# Dependency to get AMI manager
def get_ami_manager():
    global ami_manager
    if ami_manager is None or not ami_manager.logged_in:
        ami_manager = AMIManager()
        if not ami_manager.connect():
            raise HTTPException(status_code=500, detail="Failed to connect to Asterisk AMI")
    return ami_manager

@app.on_event("startup")
async def startup_event():
    global ami_manager
    load_dotenv()  # Load environment variables
    ami_manager = AMIManager()
    if not ami_manager.connect():
        print("Warning: Failed to connect to Asterisk AMI on startup")

@app.on_event("shutdown")
async def shutdown_event():
    global ami_manager
    if ami_manager and ami_manager.connected:
        ami_manager.disconnect()

@app.get("/extensions", response_model=List[ExtensionStatus], tags=["Extensions"])
def get_all_extensions(ami: AMIManager = Depends(get_ami_manager)):
    try:
        # Get raw peer entries
        peer_entries = ami.get_extensions()
        
        if not peer_entries:
            return []
            
        # Parse the peer entries
        peers = ami.parse_peer_data(peer_entries)
        
        # Convert to response format
        result = []
        for peer in peers:
            ext_status = ExtensionStatus(
                extension=peer['objectname'],
                status=peer['status'].split('/')[0] if '/' in peer['status'] else peer['status']
            )
            result.append(ext_status)
            
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching extensions: {str(e)}")
    




if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)