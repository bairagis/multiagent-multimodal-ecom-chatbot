import streamlit as st
import asyncio
import sys
import os
from pathlib import Path
from PIL import Image
import io
from typing import Optional, Dict, Any

# Add project root to Python path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from app.agents.agents import MultiModalAgentSystem
from app.src.image_utils import ImageProcessor
from app.src.ticket_system import TicketManager, TicketPriority, TicketStatus
from app.src.config import Config

# Page configuration
st.set_page_config(
    page_title="E-Commerce Smart Support",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'agent_system' not in st.session_state:
    st.session_state.agent_system = MultiModalAgentSystem()
if 'image_processor' not in st.session_state:
    st.session_state.image_processor = ImageProcessor()
if 'ticket_manager' not in st.session_state:
    st.session_state.ticket_manager = TicketManager()
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []
if 'current_image' not in st.session_state:
    st.session_state.current_image = None

def display_chat_message(role: str, content: str, image: Optional[Image.Image] = None):
    """Display a chat message with proper formatting"""
    with st.chat_message(role):
        if image:
            st.image(image, caption="Uploaded Image", width=300)
        st.write(content)

def process_user_input(text_input: str, uploaded_image: Optional[Image.Image] = None):
    """Process user input and generate response"""
    # Add user message to chat history
    user_message = {"role": "user", "content": text_input}
    if uploaded_image:
        user_message["image"] = uploaded_image
    st.session_state.chat_history.append(user_message)
    
    # Process with agent system
    try:
        # Get customer info from sidebar
        customer_info = {
            "name": st.session_state.get('customer_name', ''),
            "email": st.session_state.get('customer_email', ''),
            "phone": st.session_state.get('customer_phone', '')
        }
        
        # Process multimodal request through orchestrator
        result = asyncio.run(
            st.session_state.agent_system.orchestrate_customer_request(
                text_query=text_input,
                image=uploaded_image,
                customer_info=customer_info
            )
        )
        
        response_content = result["final_response"]
        
        # Add assistant response to chat history
        st.session_state.chat_history.append({
            "role": "assistant", 
            "content": response_content,
            "result": result
        })
        
    except Exception as e:
        error_message = f"Error processing request: {str(e)}"
        st.session_state.chat_history.append({
            "role": "assistant", 
            "content": error_message
        })

def main():
    """Main Streamlit application"""
    config = Config()
    
    # Header
    st.title(config.APP_TITLE)
    st.markdown(config.APP_DESCRIPTION)
    
    # Sidebar for customer information and settings
    with st.sidebar:
        st.header("Customer Information")
        st.session_state.customer_name = st.text_input("Name", value=st.session_state.get('customer_name', ''))
        st.session_state.customer_email = st.text_input("Email", value=st.session_state.get('customer_email', ''))
        st.session_state.customer_phone = st.text_input("Phone", value=st.session_state.get('customer_phone', ''))
        
        st.header("Image Upload")
        uploaded_file = st.file_uploader(
            "Upload product image",
            type=['jpg', 'jpeg', 'png', 'bmp', 'tiff'],
            help="Upload an image to check for damage or defects"
        )
        
        if uploaded_file is not None:
            # Validate image
            is_valid, message = st.session_state.image_processor.validate_image(uploaded_file)
            
            if is_valid:
                # Load and preprocess image
                image = Image.open(uploaded_file)
                processed_image = st.session_state.image_processor.preprocess_image(image)
                
                # Display image
                st.image(processed_image, caption="Uploaded Image", width=250)
                
                # Store image for next message
                st.session_state.current_image = processed_image
                
                # Display image metadata
                st.subheader("Image Details")
                metadata = st.session_state.image_processor.extract_image_metadata(processed_image)
                st.json({
                    "Format": metadata["format"],
                    "Size": f"{metadata['width']} x {metadata['height']}",
                    "Mode": metadata["mode"]
                })
                
                st.success("Image uploaded successfully! Send a message to analyze it.")
            else:
                st.error(message)
        
        st.header("Quick Actions")
        if st.button("🔍 Analyze Current Image", disabled=st.session_state.current_image is None):
            if st.session_state.current_image:
                with st.spinner("Processing your request..."):
                    process_user_input("Please analyze this product image for any damage or defects.", st.session_state.current_image)
                    st.session_state.current_image = None
                    st.rerun()
        
        if st.button("❓ General Product Query"):
            with st.spinner("Processing your request..."):
                process_user_input("I have a question about a product. Can you help me?")
                st.rerun()
        
        if st.button("📞 Contact Support"):
            with st.spinner("Processing your request..."):
                process_user_input("I need to contact customer support for assistance.")
                st.rerun()
        
        if st.button("🔄 Clear Chat"):
            st.session_state.chat_history = []
            st.session_state.current_image = None
            # Clear all cache
            st.cache_data.clear()
            st.cache_resource.clear()
            # Add welcome message for new session
            st.session_state.chat_history.append({
                "role": "assistant",
                "content": "👋 Welcome to our Multi-Agent E-Commerce Support! I'm here to help you with product inquiries, damage detection, and customer support. How can I assist you today?",
                "image": None
            })
            st.rerun()
        
        st.header("Ticket Statistics")
        # Force refresh ticket stats by reloading from file
        st.session_state.ticket_manager.load_tickets()
        ticket_stats = st.session_state.ticket_manager.get_ticket_stats()
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Total Tickets", ticket_stats["total"])
        with col2:
            st.metric("Open Tickets", ticket_stats["by_status"].get("open", 0))
        
        # Show recent ticket activity
        st.subheader("Recent Tickets")
        if ticket_stats["total"] > 0:
            recent_tickets = st.session_state.ticket_manager.list_tickets(limit=3)
            for ticket in recent_tickets:
                status_color = {
                    "open": "🔴",
                    "in_progress": "🟡", 
                    "resolved": "🟢",
                    "closed": "⚫"
                }.get(ticket.status.value, "⚪")
                st.write(f"{status_color} **#{ticket.id}** - {ticket.title}")
                st.caption(f"Status: {ticket.status.value.replace('_', ' ').title()} | Priority: {ticket.priority.value.title()}")
        else:
            st.write("No tickets yet")
        
        if st.button("View All Tickets"):
            st.session_state.show_tickets = True
    
    # Main chat interface (full width)
    st.header("Welcome to E-Commerce Smart Support. Start typing your message below.")
    
    # Display all chat history first
    for message in st.session_state.chat_history:
        with st.chat_message(message["role"]):
            if message.get("image"):
                st.image(message["image"], caption="Uploaded Image", width=300)
            st.write(message["content"])
            
            # Show agent conversation flow for assistant messages
            if message["role"] == "assistant" and "result" in message:
                result = message["result"]
                with st.expander("🤖 Multi-Agent Conversation Flow", expanded=False):
                    for log_entry in result["conversation_log"]:
                        st.write(log_entry)
                    st.write(f"**Agents Involved:** {', '.join(result['agents_involved'])}")
                    if result["damage_verified"]:
                        st.success("✅ Damage Verified - Ticket Created")
                    elif "DamageDetectionSpecialist" in result["agents_involved"]:
                        st.info("ℹ️ No Damage Detected - No Ticket Created")
    
    # Chat input always at the very bottom
    text_input = st.chat_input("Type your message here...")
    
    if text_input:
        with st.spinner("Processing your request..."):
            process_user_input(text_input, st.session_state.current_image)
            st.session_state.current_image = None  # Clear image after processing
            st.rerun()  # Force rerun to update display
    
    # Ticket management section
    if st.session_state.get('show_tickets', False):
        st.header("Ticket Management")
        
        # Ticket filters
        col1, col2, col3 = st.columns(3)
        with col1:
            status_filter = st.selectbox(
                "Filter by Status",
                ["All"] + [status.value for status in TicketStatus]
            )
        with col2:
            priority_filter = st.selectbox(
                "Filter by Priority",
                ["All"] + [priority.value for priority in TicketPriority]
            )
        with col3:
            if st.button("Hide Tickets"):
                st.session_state.show_tickets = False
                st.rerun()
        
        # Get filtered tickets
        status = None if status_filter == "All" else TicketStatus(status_filter)
        priority = None if priority_filter == "All" else TicketPriority(priority_filter)
        tickets = st.session_state.ticket_manager.list_tickets(status=status, priority=priority)
        
        # Display tickets
        if tickets:
            for ticket in tickets:
                with st.expander(f"Ticket #{ticket.id} - {ticket.title}"):
                    st.markdown(st.session_state.ticket_manager.generate_ticket_summary(ticket))
                    
                    # Ticket actions
                    col1, col2 = st.columns(2)
                    with col1:
                        new_status = st.selectbox(
                            "Update Status",
                            [status.value for status in TicketStatus],
                            index=[status.value for status in TicketStatus].index(ticket.status.value),
                            key=f"status_{ticket.id}"
                        )
                    with col2:
                        if st.button(f"Update Ticket #{ticket.id}", key=f"update_{ticket.id}"):
                            st.session_state.ticket_manager.update_ticket(ticket.id, status=new_status)
                            st.success(f"Ticket #{ticket.id} updated!")
                            st.rerun()
        else:
            st.info("No tickets found matching the selected filters.")

if __name__ == "__main__":
    main()
