# E-Commerce Smart Support - Multi-Modal Multi-Agent Chatbot

A sophisticated AI-powered chatbot system built with **autogen-agentchat 0.7.4** and **Streamlit** that provides intelligent customer service with multi-modal capabilities including image analysis for product damage detection and automated ticket management. Features a clean, containerized architecture for easy deployment and scaling.

## 🚀 Features

- **Multi-Agent Architecture**: Specialized agents for different tasks using autogen-agentchat 0.7.4
- **Multi-Modal Processing**: Text and image analysis capabilities
- **Damage Detection**: AI-powered product damage detection from uploaded images
- **Automated Ticket Management**: Smart ticket creation and tracking system
- **Interactive UI**: Modern Streamlit-based web interface
- **Real-time Chat**: Seamless conversation flow with multiple agents
- **Containerized Deployment**: Docker and Docker Compose support
- **Modular Architecture**: Clean separation of concerns with organized folder structure

## 🤖 Agent System

### Main Orchestrator Agent
- Coordinates all customer interactions and agent workflows
- Routes requests to appropriate specialized agents
- Makes decisions on ticket creation based on damage verification
- Provides final responses to customers

### Query Assistant Agent
- Handles general customer inquiries and product questions
- Provides information about orders, shipping, and returns
- Manages routine customer service interactions

### Damage Detection Specialist Agent
- Analyzes product images using AI vision capabilities
- Responds with YES/NO damage detection results
- Identifies cracks, scratches, defects, and quality issues
- Provides detailed damage assessment reports

### Ticket Management Agent
- Creates and manages support tickets automatically
- Assigns priority levels based on issue severity (High for verified damage)
- Tracks resolution progress and estimated timelines
- Integrates with customer information system

## 📋 Requirements

- Python 3.12+
- OpenAI API key
- Required packages (automatically installed)

## 🛠️ Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd multiagent-multimodal-ecom-chatbot
   ```

2. **Set up environment**:
   ```bash
   cp .env.example .env
   ```

3. **Configure your OpenAI API key** in `.env`:
   ```env
   OPENAI_API_KEY=your_openai_api_key_here
   ```

4. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## 🚀 Quick Start

### Local Development

1. **Start the application**:
   ```bash
   python run.py
   ```

2. **Access the web interface**:
   Open your browser to `http://localhost:8501`

### Docker Deployment

1. **Using Docker Compose** (Recommended):
   ```bash
   docker-compose up --build
   ```

2. **Using Docker directly**:
   ```bash
   docker build -t ecommerce-chatbot .
   docker run -p 8501:8501 --env-file .env ecommerce-chatbot
   ```

3. **Start chatting**:
   - Type questions in the chat interface
   - Upload product images for damage analysis
   - View and manage support tickets

## 💡 Usage Examples

### Text Queries
- "What's your return policy?"
- "How can I track my order?"
- "I need help with product selection"

### Image Analysis
- Upload product images to check for damage
- Get detailed damage assessment reports
- Automatic ticket creation for damaged products

### Ticket Management
- View all support tickets
- Filter by status and priority
- Update ticket status and resolution

## 🏗️ Architecture

```
multiagent-multimodal-ecom-chatbot/
├── app/
│   ├── src/                    # Core application logic
│   │   ├── config.py          # Configuration management
│   │   ├── image_utils.py     # Image processing utilities
│   │   └── ticket_system.py   # Ticket management system
│   ├── agents/                # Agent system
│   │   └── agents.py          # Multi-agent implementation
│   └── ui/                    # User interface
│       ├── streamlit_app.py   # Streamlit web interface
│       └── main.py            # UI entry point
├── run.py                     # Main application entry point
├── Dockerfile                 # Container configuration
├── docker-compose.yml         # Docker Compose setup
├── .dockerignore             # Docker ignore patterns
├── .env.example              # Environment variables template
├── requirements.txt          # Python dependencies
└── tickets.json              # Ticket storage (auto-generated)
```

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | OpenAI API key | Required |
| `OPENAI_MODEL` | GPT model to use | `gpt-4o-mini` |
| `OPENAI_TEMPERATURE` | Model temperature | `0.7` |
| `TICKET_SYSTEM_ENABLED` | Enable ticket creation | `true` |

### Agent Configuration

Agents can be customized in `app/src/config.py`:
- **Main Orchestrator**: Coordinates multi-agent workflows and customer interactions
- **Query Assistant**: Handles general customer service inquiries
- **Damage Detection Specialist**: AI-powered image analysis for product damage
- **Ticket Management Agent**: Automated support ticket creation and management

Each agent has configurable:
- System messages and behavioral instructions
- Model parameters and temperature settings
- Priority levels and escalation rules

## 📊 Features Overview

### Multi-Modal Chat Interface
- **Text Input**: Natural language queries
- **Image Upload**: Product image analysis
- **Chat History**: Persistent conversation tracking
- **Quick Actions**: Pre-defined common actions

### Damage Detection
- **AI Analysis**: Computer vision-powered damage detection using autogen_core.Image
- **YES/NO Detection**: Clear binary damage assessment results
- **Detailed Reports**: Comprehensive damage analysis with explanations
- **Smart Recommendations**: Automated ticket creation for verified damage

### Ticket System
- **Auto-Creation**: Tickets automatically created when damage is verified
- **Priority Management**: High priority for damaged products, configurable levels
- **Status Tracking**: Real-time ticket status updates in sidebar
- **Customer Integration**: Linked to customer information and conversation history

### Customer Management
- **Profile Information**: Customer details storage (Name, Email, Phone)
- **Interaction History**: Complete conversation logs with multi-turn support
- **Ticket Association**: Customer-linked support tickets with visual status indicators
- **Session Management**: Clear chat functionality with new customer greeting

### Containerized Deployment
- **Docker Support**: Full containerization with health checks
- **Docker Compose**: Easy multi-service orchestration
- **Environment Management**: Secure API key and configuration handling
- **Volume Persistence**: Ticket data persistence across container restarts

## 🔄 Customer Interaction Flow

The following sequence diagram illustrates how customers interact with the multi-agent system:

```mermaid
sequenceDiagram
    participant C as Customer
    participant UI as Streamlit UI
    participant MO as Main Orchestrator
    participant QA as Query Assistant
    participant DD as Damage Detection Specialist
    participant TM as Ticket Management Agent
    participant TS as Ticket System

    Note over C,TS: Text-Only Query Flow
    C->>UI: Types question
    UI->>MO: Routes customer request
    MO->>QA: Forwards text query
    QA->>QA: Processes customer inquiry
    QA->>MO: Returns response
    MO->>UI: Delivers final response
    UI->>C: Displays answer

    Note over C,TS: Image + Damage Claim Flow
    C->>UI: Uploads image + describes issue
    UI->>MO: Routes multimodal request
    MO->>DD: Sends image for analysis
    DD->>DD: Analyzes image using AI vision
    DD->>MO: Returns YES/NO + explanation
    
    alt Damage Detected = YES
        MO->>MO: Tallies customer claim with detection
        MO->>TM: Routes to ticket creation
        TM->>TS: Creates high-priority ticket
        TS->>TM: Returns ticket details
        TM->>MO: Confirms ticket creation
        MO->>UI: Delivers confirmation + ticket info
        UI->>C: Shows ticket created successfully
    else Damage Detected = NO
        MO->>MO: Customer claim doesn't match detection
        MO->>UI: Explains no ticket can be raised
        UI->>C: Shows denial with specialist assessment
    end

    Note over C,TS: Real-time Updates
    UI->>UI: Updates ticket statistics in sidebar
    UI->>C: Shows visual status indicators
```

## 🔍 Troubleshooting

### Common Issues

1. **Missing OpenAI API Key**:
   ```
   Error: Missing required environment variables: OPENAI_API_KEY
   ```
   **Solution**: Set your OpenAI API key in the `.env` file

2. **Dependencies Not Installed**:
   ```
   ModuleNotFoundError: No module named 'autogen_agentchat'
   ```
   **Solution**: Run `pip install -r requirements.txt`

3. **Image Upload Issues**:
   - Ensure image is in supported format (JPG, PNG, BMP, TIFF)
   - Check image size (max 10MB)
   - Verify image dimensions (max 4096x4096)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License.

## 🙏 Acknowledgments

- **autogen-agentchat**: Multi-agent framework
- **Streamlit**: Web application framework
- **OpenAI**: AI model provider
- **PIL/Pillow**: Image processing library