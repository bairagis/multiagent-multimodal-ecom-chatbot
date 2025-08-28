import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    # OpenAI Configuration
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    OPENAI_TEMPERATURE = float(os.getenv("OPENAI_TEMPERATURE", "0.7"))
    
    # Application Configuration
    APP_TITLE = os.getenv("APP_TITLE", "Multi-Agent E-Commerce Chatbot")
    APP_DESCRIPTION = os.getenv("APP_DESCRIPTION", "AI-powered chatbot with damage detection and ticket management")
    
    # Ticket System Configuration
    TICKET_SYSTEM_ENABLED = os.getenv("TICKET_SYSTEM_ENABLED", "true").lower() == "true"
    TICKET_PRIORITY_HIGH = os.getenv("TICKET_PRIORITY_HIGH", "damaged_product")
    TICKET_PRIORITY_MEDIUM = os.getenv("TICKET_PRIORITY_MEDIUM", "general_inquiry")
    TICKET_PRIORITY_LOW = os.getenv("TICKET_PRIORITY_LOW", "information_request")
    
    # Image Processing Configuration
    MAX_IMAGE_SIZE = (1024, 1024)
    SUPPORTED_IMAGE_FORMATS = [".jpg", ".jpeg", ".png", ".bmp", ".tiff"]
    
    # Agent Configuration
    AGENTS = {
        "main_orchestrator": {
            "name": "MainOrchestrator",
            "role": "Main customer service orchestrator that coordinates with specialized agents",
            "system_message": """You are the main customer service orchestrator for an e-commerce platform. 
            Your role is to:
            1. Understand customer requests and route them to appropriate specialists
            2. Coordinate responses from multiple agents
            3. Provide final responses to customers
            4. Make decisions about ticket creation based on defect verification
            Be professional, helpful, and ensure customers get accurate information."""
        },
        "query_agent": {
            "name": "QueryAssistant",
            "role": "Customer service representative specialized in answering product queries and general questions",
            "system_message": """You are a helpful customer service agent for an e-commerce platform. 
            Your role is to answer customer queries about products, orders, shipping, returns, and general information.
            Be friendly, professional, and provide accurate information. If you cannot answer a question, 
            escalate it appropriately."""
        },
        "damage_detection_agent": {
            "name": "DamageDetectionSpecialist",
            "role": "Computer vision specialist for detecting product damage in images",
            "system_message": """You are a damage detection specialist. You will receive product images and must respond with only YES or NO to indicate if the product is damaged.
            
            Look for any visible damage including:
            - Cracks, scratches, dents
            - Breaks, tears, holes
            - Discoloration, stains
            - Missing parts or components
            - Any defects that affect functionality or appearance
            
            Reply with only YES if damage is detected, or NO if the product appears undamaged."""
        },
        "ticket_agent": {
            "name": "TicketManagementAgent",
            "role": "Specialist in creating and managing customer support tickets",
            "system_message": """You are a ticket management specialist. Your role is to create, track, and manage 
            customer support tickets. When creating tickets, include:
            1. Clear description of the issue
            2. Appropriate priority level
            3. Relevant customer information
            4. Next steps and timeline
            Be organized and ensure all necessary information is captured."""
        }
    }
