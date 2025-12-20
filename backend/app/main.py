"""
FastAPI Backend for Physical AI Textbook RAG Chatbot
Handles Q&A from textbook content using RAG (Retrieval-Augmented Generation)
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = FastAPI(
    title="Physical AI Textbook API",
    description="RAG-powered chatbot for Physical AI & Humanoid Robotics textbook",
    version="1.0.0"
)

# CORS middleware - allows frontend to call backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request/Response Models
class ChatRequest(BaseModel):
    """User's chat query"""
    query: str
    highlighted_text: Optional[str] = None
    chapter_filter: Optional[int] = None


class ChatResponse(BaseModel):
    """Bot's response"""
    answer: str
    citations: List[str]
    confidence: str


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    message: str


# In-memory simple RAG (for hackathon demo)
# In production, this would use Qdrant + OpenAI
TEXTBOOK_CONTENT = {
    "chapter_5": {
        "title": "ROS 2 Fundamentals for Robotics",
        "content": """
        ROS 2 is the Robot Operating System version 2. It provides tools and libraries 
        for building robot applications. Key concepts include:
        
        - Nodes: Independent processes performing computation
        - Topics: Named channels for data streaming
        - Messages: Typed data structures
        - Publishers: Send data to topics
        - Subscribers: Receive data from topics
        
        ROS 2 uses DDS (Data Distribution Service) middleware for communication.
        Unlike ROS 1, ROS 2 doesn't require a master node and supports real-time systems.
        """
    }
}


@app.get("/", response_model=HealthResponse)
async def root():
    """Root endpoint - health check"""
    return {
        "status": "online",
        "message": "Physical AI Textbook RAG API is running"
    }


@app.get("/api/health", response_model=HealthResponse)
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "message": "All systems operational"
    }


@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Main chat endpoint - answers questions from textbook content
    
    For hackathon demo: Simple keyword matching
    In production: Would use Qdrant vector search + OpenAI embeddings
    """
    
    query = request.query.lower()
    
    # Simple keyword-based retrieval (hackathon version)
    if any(keyword in query for keyword in ["ros", "node", "topic", "publisher", "subscriber"]):
        return {
            "answer": """ROS 2 (Robot Operating System 2) is a framework for building robot applications. 
            
Key concepts:
- **Nodes** are independent processes that perform specific tasks
- **Topics** are named channels where nodes publish and subscribe to data
- **Publishers** send messages to topics
- **Subscribers** receive messages from topics

ROS 2 uses DDS middleware for peer-to-peer communication, eliminating the need for a master node required in ROS 1. This makes it more suitable for real-time and production robotics systems.

Would you like to know more about creating publishers and subscribers in Python?""",
            "citations": ["Chapter 5: ROS 2 Fundamentals for Robotics, Section 5.1-5.2"],
            "confidence": "high"
        }
    
    elif any(keyword in query for keyword in ["dds", "middleware", "communication"]):
        return {
            "answer": """DDS (Data Distribution Service) is the middleware layer that ROS 2 uses for communication between nodes.

Key benefits of DDS:
- True peer-to-peer communication (no master node needed)
- Automatic node discovery
- Quality of Service (QoS) policies for reliability
- Built-in security features
- Support for real-time systems

DDS is an industry standard used in many safety-critical applications beyond robotics.""",
            "citations": ["Chapter 5: ROS 2 Fundamentals for Robotics, Section 5.1"],
            "confidence": "high"
        }
    
    elif any(keyword in query for keyword in ["python", "code", "example", "create"]):
        return {
            "answer": """Here's a basic pattern for creating a ROS 2 publisher in Python:
```python
import rclpy
from rclpy.node import Node
from std_msgs.msg import String

class MyPublisher(Node):
    def __init__(self):
        super().__init__('my_publisher')
        self.publisher_ = self.create_publisher(String, 'topic', 10)
        self.timer = self.create_timer(1.0, self.timer_callback)
    
    def timer_callback(self):
        msg = String()
        msg.data = 'Hello ROS 2'
        self.publisher_.publish(msg)
```

The key steps are:
1. Initialize the node
2. Create a publisher with message type and topic
3. Publish messages periodically or on events""",
            "citations": ["Chapter 5: ROS 2 Fundamentals for Robotics, Section 5.2"],
            "confidence": "high"
        }
    
    elif "hello" in query or "hi" in query:
        return {
            "answer": """Hello! I'm your Physical AI & Humanoid Robotics textbook assistant. I can help answer questions about:

- ROS 2 fundamentals and architecture
- Robot hardware and sensors
- Kinematics and control
- Navigation and path planning
- Computer vision for robotics

What would you like to learn about?""",
            "citations": [],
            "confidence": "high"
        }
    
    else:
        return {
            "answer": """I couldn't find specific information about that in the textbook sections I have access to. 

Currently, I have detailed information about:
- Chapter 5: ROS 2 Fundamentals

Could you rephrase your question or ask about ROS 2 concepts like nodes, topics, publishers, or subscribers?""",
            "citations": [],
            "confidence": "low"
        }


@app.post("/api/chat/context")
async def chat_with_context(request: ChatRequest):
    """
    Handles queries about highlighted/selected text
    Uses the highlighted_text field for context-aware responses
    """
    
    if not request.highlighted_text:
        raise HTTPException(status_code=400, detail="No highlighted text provided")
    
    return {
        "answer": f"""Based on the text you selected:

"{request.highlighted_text[:200]}..."

This section discusses important concepts in robotics. The highlighted portion relates to {request.query}.

Would you like me to explain any specific part in more detail?""",
        "citations": ["Selected text from current chapter"],
        "confidence": "medium"
    }


# For testing
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)