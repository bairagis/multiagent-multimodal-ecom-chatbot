import uuid
import datetime
import json
import os
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
from enum import Enum

class TicketPriority(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class TicketStatus(Enum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    CLOSED = "closed"

@dataclass
class Ticket:
    id: str
    title: str
    description: str
    priority: TicketPriority
    status: TicketStatus
    customer_info: Dict[str, str]
    created_at: datetime.datetime
    updated_at: datetime.datetime
    assigned_agent: Optional[str] = None
    resolution_notes: Optional[str] = None
    estimated_resolution: Optional[datetime.datetime] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert ticket to dictionary for JSON serialization"""
        data = asdict(self)
        data['priority'] = self.priority.value
        data['status'] = self.status.value
        data['created_at'] = self.created_at.isoformat()
        data['updated_at'] = self.updated_at.isoformat()
        if self.estimated_resolution:
            data['estimated_resolution'] = self.estimated_resolution.isoformat()
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Ticket':
        """Create ticket from dictionary"""
        data['priority'] = TicketPriority(data['priority'])
        data['status'] = TicketStatus(data['status'])
        data['created_at'] = datetime.datetime.fromisoformat(data['created_at'])
        data['updated_at'] = datetime.datetime.fromisoformat(data['updated_at'])
        if data.get('estimated_resolution'):
            data['estimated_resolution'] = datetime.datetime.fromisoformat(data['estimated_resolution'])
        return cls(**data)

class TicketManager:
    """Manages support tickets for the e-commerce chatbot"""
    
    def __init__(self, storage_path: str = "tickets.json"):
        self.storage_path = storage_path
        self.tickets: Dict[str, Ticket] = {}
        self.load_tickets()
    
    def create_ticket(self, title: str, description: str, priority: TicketPriority,
                     customer_info: Dict[str, str] = None) -> Ticket:
        """Create a new support ticket"""
        ticket_id = str(uuid.uuid4())[:8]  # Short UUID for readability
        now = datetime.datetime.now()
        
        # Estimate resolution time based on priority
        resolution_hours = {
            TicketPriority.CRITICAL: 2,
            TicketPriority.HIGH: 8,
            TicketPriority.MEDIUM: 24,
            TicketPriority.LOW: 72
        }
        
        estimated_resolution = now + datetime.timedelta(hours=resolution_hours[priority])
        
        ticket = Ticket(
            id=ticket_id,
            title=title,
            description=description,
            priority=priority,
            status=TicketStatus.OPEN,
            customer_info=customer_info or {},
            created_at=now,
            updated_at=now,
            estimated_resolution=estimated_resolution
        )
        
        self.tickets[ticket_id] = ticket
        self.save_tickets()
        return ticket
    
    def update_ticket(self, ticket_id: str, **kwargs) -> Optional[Ticket]:
        """Update an existing ticket"""
        if ticket_id not in self.tickets:
            return None
        
        ticket = self.tickets[ticket_id]
        
        # Update allowed fields
        allowed_fields = ['status', 'assigned_agent', 'resolution_notes', 'priority']
        for field, value in kwargs.items():
            if field in allowed_fields and hasattr(ticket, field):
                if field == 'status' and isinstance(value, str):
                    value = TicketStatus(value)
                elif field == 'priority' and isinstance(value, str):
                    value = TicketPriority(value)
                setattr(ticket, field, value)
        
        ticket.updated_at = datetime.datetime.now()
        self.save_tickets()
        return ticket
    
    def get_ticket(self, ticket_id: str) -> Optional[Ticket]:
        """Get a ticket by ID"""
        return self.tickets.get(ticket_id)
    
    def list_tickets(self, status: Optional[TicketStatus] = None,
                    priority: Optional[TicketPriority] = None, limit: Optional[int] = None) -> List[Ticket]:
        """List tickets with optional filtering"""
        tickets = list(self.tickets.values())
        
        if status:
            tickets = [t for t in tickets if t.status == status]
        
        if priority:
            tickets = [t for t in tickets if t.priority == priority]
        
        # Sort by created_at descending
        tickets.sort(key=lambda t: t.created_at, reverse=True)
        
        # Apply limit if specified
        if limit:
            tickets = tickets[:limit]
            
        return tickets
    
    def get_ticket_stats(self) -> Dict[str, Any]:
        """Get statistics about tickets"""
        total_tickets = len(self.tickets)
        
        if total_tickets == 0:
            return {
                "total": 0,
                "by_status": {},
                "by_priority": {},
                "avg_resolution_time": None
            }
        
        # Count by status
        status_counts = {}
        for status in TicketStatus:
            status_counts[status.value] = len([t for t in self.tickets.values() if t.status == status])
        
        # Count by priority
        priority_counts = {}
        for priority in TicketPriority:
            priority_counts[priority.value] = len([t for t in self.tickets.values() if t.priority == priority])
        
        # Calculate average resolution time for resolved tickets
        resolved_tickets = [t for t in self.tickets.values() if t.status == TicketStatus.RESOLVED]
        avg_resolution_time = None
        if resolved_tickets:
            total_resolution_time = sum(
                (t.updated_at - t.created_at).total_seconds() 
                for t in resolved_tickets
            )
            avg_resolution_time = total_resolution_time / len(resolved_tickets) / 3600  # in hours
        
        return {
            "total": total_tickets,
            "by_status": status_counts,
            "by_priority": priority_counts,
            "avg_resolution_time": avg_resolution_time
        }
    
    def save_tickets(self):
        """Save tickets to JSON file"""
        try:
            data = {
                ticket_id: ticket.to_dict() 
                for ticket_id, ticket in self.tickets.items()
            }
            with open(self.storage_path, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            print(f"Error saving tickets: {e}")
    
    def load_tickets(self):
        """Load tickets from JSON file"""
        try:
            if os.path.exists(self.storage_path):
                with open(self.storage_path, 'r') as f:
                    data = json.load(f)
                    self.tickets = {
                        ticket_id: Ticket.from_dict(ticket_data)
                        for ticket_id, ticket_data in data.items()
                    }
        except Exception as e:
            print(f"Error loading tickets: {e}")
            self.tickets = {}
    
    def generate_ticket_summary(self, ticket: Ticket) -> str:
        """Generate a human-readable summary of a ticket"""
        return f"""
**Ticket #{ticket.id}**
**Title:** {ticket.title}
**Priority:** {ticket.priority.value.upper()}
**Status:** {ticket.status.value.replace('_', ' ').title()}
**Created:** {ticket.created_at.strftime('%Y-%m-%d %H:%M')}
**Estimated Resolution:** {ticket.estimated_resolution.strftime('%Y-%m-%d %H:%M') if ticket.estimated_resolution else 'N/A'}

**Description:**
{ticket.description}

**Customer Info:**
{json.dumps(ticket.customer_info, indent=2) if ticket.customer_info else 'No customer information provided'}
        """.strip()
