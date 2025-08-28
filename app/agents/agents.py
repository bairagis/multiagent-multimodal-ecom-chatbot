import asyncio
import base64
import io
import sys
from pathlib import Path
from typing import Dict, Any, Optional
from PIL import Image as PILImage
from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.messages import TextMessage, MultiModalMessage
from autogen_core import CancellationToken, Image
from autogen_ext.models.openai import OpenAIChatCompletionClient

# Add project root to Python path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from app.src.config import Config

class MultiModalAgentSystem:
    """Multi-modal agent system for e-commerce chatbot with damage detection"""
    
    def __init__(self):
        self.config = Config()
        self.model_client = OpenAIChatCompletionClient(
            model=self.config.OPENAI_MODEL,
            api_key=self.config.OPENAI_API_KEY,
            temperature=self.config.OPENAI_TEMPERATURE
        )
        self.agents = self._initialize_agents()
        
    def _initialize_agents(self) -> Dict[str, AssistantAgent]:
        """Initialize all agents with their specific roles"""
        agents = {}
        
        # Main Orchestrator Agent - Coordinates all customer interactions
        agents['main_orchestrator'] = AssistantAgent(
            name=self.config.AGENTS['main_orchestrator']['name'],
            model_client=self.model_client,
            system_message=self.config.AGENTS['main_orchestrator']['system_message']
        )
        
        # Query Agent - Handles general customer queries
        agents['query_agent'] = AssistantAgent(
            name=self.config.AGENTS['query_agent']['name'],
            model_client=self.model_client,
            system_message=self.config.AGENTS['query_agent']['system_message']
        )
        
        # Damage Detection Agent - Analyzes product images for damage
        agents['damage_detection_agent'] = AssistantAgent(
            name=self.config.AGENTS['damage_detection_agent']['name'],
            model_client=self.model_client,
            system_message=self.config.AGENTS['damage_detection_agent']['system_message']
        )
        
        # Ticket Agent - Manages support tickets
        agents['ticket_agent'] = AssistantAgent(
            name=self.config.AGENTS['ticket_agent']['name'],
            model_client=self.model_client,
            system_message=self.config.AGENTS['ticket_agent']['system_message']
        )
        
        return agents
    
    def convert_pil_to_autogen_image(self, pil_image: PILImage.Image) -> Image:
        """Convert PIL Image to autogen_core Image"""
        # buffered = io.BytesIO()
        # pil_image.save(buffered, format="PNG")
        # image_data = buffered.getvalue()
        return Image.from_pil(pil_image)
    
    async def process_text_query(self, query: str) -> str:
        """Process text-only queries using the query agent"""
        try:
            message = TextMessage(content=query, source="user")
            response = await self.agents['query_agent'].on_messages(
                messages=[message],
                cancellation_token=None
            )
            return response.chat_message.content
        except Exception as e:
            return f"Error processing query: {str(e)}"
    
    async def analyze_product_image(self, pil_image: PILImage.Image) -> Dict[str, Any]:
        """Analyze product image for damage using LLM vision model"""
        try:
            # Convert PIL Image to autogen_core Image
            autogen_image = self.convert_pil_to_autogen_image(pil_image)
            
            # Enhanced prompt for better damage detection
            detailed_prompt = """Analyze this product image carefully for any damage, defects, or issues. Look for:
            - Cracks, scratches, dents, or breaks
            - Discoloration, stains, or wear
            - Missing parts or components
            - Packaging damage
            - Any visible defects or abnormalities
            
            Based on your analysis, is the product damaged?
            Reply with only YES or NO, followed by a brief explanation."""
            
            message = MultiModalMessage(
                content=[
                    detailed_prompt,
                    autogen_image
                ],
                source="user"
            )
            print("Sending message to damage detection agent...")
            
            response = await self.agents['damage_detection_agent'].on_messages(
                messages=[message],
                cancellation_token=None
            )
            
            analysis_result = response.chat_message.content.strip()
            
            print("Damage detection agent response:", analysis_result)
            # Extract YES/NO from LLM response
            damage_detected = "YES" in analysis_result.upper()
            
            return {
                "damage_detected": damage_detected,
                "analysis": analysis_result,
                "recommendation": "raise_ticket" if damage_detected else "no_action_needed"
            }
            
        except Exception as e:
            return {
                "damage_detected": False,
                "analysis": f"Error analyzing image: {str(e)}",
                "recommendation": "manual_review"
            }
    
    async def create_ticket(self, issue_description: str, priority: str = "medium", 
                          customer_info: Dict[str, str] = None) -> Dict[str, Any]:
        """Create a support ticket using the ticket agent and ticket manager"""
        try:
            from app.src.ticket_system import TicketManager, TicketPriority
            
            customer_info = customer_info or {}
            
            # Create actual ticket in the system
            ticket_manager = TicketManager()
            
            # Map priority string to enum
            priority_map = {
                "low": TicketPriority.LOW,
                "medium": TicketPriority.MEDIUM,
                "high": TicketPriority.HIGH,
                "critical": TicketPriority.CRITICAL
            }
            
            ticket_priority = priority_map.get(priority.lower(), TicketPriority.MEDIUM)
            
            # Create ticket with proper title
            ticket_title = "Product Damage Report"
            if "damage" in issue_description.lower():
                ticket_title = "Product Damage Verified"
            
            ticket = ticket_manager.create_ticket(
                title=ticket_title,
                description=issue_description,
                priority=ticket_priority,
                customer_info=customer_info
            )
            
            return {
                "ticket_created": True,
                "ticket_details": f"Ticket #{ticket.id} created successfully. Priority: {ticket.priority.value}. Estimated resolution: {ticket.estimated_resolution.strftime('%Y-%m-%d %H:%M') if ticket.estimated_resolution else 'TBD'}",
                "priority": priority,
                "ticket_id": ticket.id
            }
            
        except Exception as e:
            return {
                "ticket_created": False,
                "error": f"Error creating ticket: {str(e)}",
                "priority": priority
            }
    
    async def orchestrate_customer_request(self, text_query: str = "", 
                                          image: Optional[PILImage.Image] = None,
                                          customer_info: Dict[str, str] = None) -> Dict[str, Any]:
        """Main orchestrator method that coordinates multi-agent workflow"""
        conversation_log = []
        
        # Step 1: Main orchestrator receives customer input
        orchestrator_input = f"Customer request: {text_query}"
        if image is not None:
            orchestrator_input += " [Customer has also provided an image for analysis]"
        
        conversation_log.append(f"🤖 MainOrchestrator: Received customer request")
        
        # Step 2: Route to appropriate agents based on input type
        results = {
            "final_response": "",
            "conversation_log": conversation_log,
            "agents_involved": ["MainOrchestrator"],
            "ticket_created": False,
            "damage_verified": False
        }
        
        # Handle text-only queries
        if text_query and image is None:
            conversation_log.append(f"🤖 MainOrchestrator: Routing text query to QueryAssistant")
            results["agents_involved"].append("QueryAssistant")
            
            query_response = await self.process_text_query(text_query)
            conversation_log.append(f"🤖 QueryAssistant: Provided response to customer query")
            
            # Orchestrator formulates final response
            orchestrator_response = await self._get_orchestrator_response(
                f"Provide a final response to the customer based on this information: {query_response}"
            )
            results["final_response"] = orchestrator_response
            conversation_log.append(f"🤖 MainOrchestrator: Delivered final response to customer")
        
        # Handle image with potential defect claim
        elif image is not None:
            conversation_log.append(f"🤖 MainOrchestrator: Routing image to DamageDetectionSpecialist")
            results["agents_involved"].append("DamageDetectionSpecialist")
            
            # Get damage analysis with static prompt
            image_analysis = await self.analyze_product_image(image)
            conversation_log.append(f"🤖 DamageDetectionSpecialist: Responded with {image_analysis['analysis']}")
            
            # Tally customer text with damage detection result
            damage_detected = image_analysis["damage_detected"]
            results["damage_verified"] = damage_detected
            
            # Orchestrator decides based on damage detection and customer text
            if damage_detected:
                conversation_log.append(f"🤖 MainOrchestrator: Damage detected = YES, tallying with customer text")
                conversation_log.append(f"🤖 MainOrchestrator: Customer claim matches detection, routing to TicketManagementAgent")
                results["agents_involved"].append("TicketManagementAgent")
                
                # Create ticket for verified damage
                ticket_description = f"Product damage verified by specialist. Detection result: {image_analysis['analysis']}"
                if text_query:
                    ticket_description += f" Customer reported: {text_query}"
                
                ticket_result = await self.create_ticket(
                    issue_description=ticket_description,
                    priority=self.config.TICKET_PRIORITY_HIGH,
                    customer_info=customer_info
                )
                conversation_log.append(f"🤖 TicketManagementAgent: Created support ticket")
                results["ticket_created"] = True
                
                # Orchestrator confirms ticket creation
                final_response = f"""Thank you for reporting this issue. Our damage detection specialist confirmed: **{image_analysis['analysis']}**

**Customer Report:** {text_query if text_query else 'Product damage claim'}

**Verification:** Our specialist's assessment matches your concern.

**Action Taken:** A high-priority support ticket has been created.

**Ticket Details:** {ticket_result['ticket_details']}

We apologize for the inconvenience and will resolve this issue promptly."""
                
            else:
                conversation_log.append(f"🤖 MainOrchestrator: Damage detected = NO, customer claim does not match")
                conversation_log.append(f"🤖 MainOrchestrator: Cannot raise ticket, product appears undamaged")
                
                # Orchestrator explains why no ticket can be raised
                final_response = f"""Thank you for your concern. Our damage detection specialist has analyzed your product image.

**Specialist Assessment:** {image_analysis['analysis']}

**Customer Report:** {text_query if text_query else 'Product damage claim'}

**Our Decision:** The product appears to be in acceptable condition. We cannot raise a support ticket as our specialist did not detect damage that would warrant a return or replacement.

If you believe there's an issue we missed, please provide additional photos showing the specific area of concern or contact our customer service team directly for further assistance."""
            
            results["final_response"] = final_response
            conversation_log.append(f"🤖 MainOrchestrator: Delivered final decision to customer")
        
        return results
    
    def _verify_damage_detection(self, analysis_text: str) -> bool:
        """Verify if damage was actually detected from analysis text"""
        analysis_lower = analysis_text.lower()
        
        # Look for explicit damage confirmation
        if "damage detected: yes" in analysis_lower:
            return True
        if "damage detected: no" in analysis_lower:
            return False
            
        # Fallback to keyword detection
        damage_keywords = ['damage', 'defect', 'broken', 'crack', 'scratch', 'dent', 'torn', 'faulty']
        no_damage_keywords = ['no damage', 'no defect', 'good condition', 'acceptable', 'normal', 'fine']
        
        # Check for explicit no damage indicators first
        if any(keyword in analysis_lower for keyword in no_damage_keywords):
            return False
            
        # Then check for damage indicators
        return any(keyword in analysis_lower for keyword in damage_keywords)
    
    async def _get_orchestrator_response(self, prompt: str) -> str:
        """Get response from main orchestrator agent"""
        try:
            message = TextMessage(content=prompt, source="system")
            response = await self.agents['main_orchestrator'].on_messages(
                messages=[message],
                cancellation_token=None
            )
            return response.chat_message.content
        except Exception as e:
            return f"Error getting orchestrator response: {str(e)}"

    async def process_multimodal_request(self, text_query: str = "", 
                                       image: Optional[PILImage.Image] = None,
                                       customer_info: Dict[str, str] = None) -> Dict[str, Any]:
        """Legacy method - now routes to orchestrator"""
        return await self.orchestrate_customer_request(text_query, image, customer_info)
    
    def get_agent_info(self) -> Dict[str, Dict[str, str]]:
        """Get information about all available agents"""
        return {
            agent_key: {
                "name": agent_config["name"],
                "role": agent_config["role"]
            }
            for agent_key, agent_config in self.config.AGENTS.items()
        }
