# Weather Agent 🌤️

A lightweight LangGraph-powered agent that fetches real-time weather data for any city. Built with FastAPI and deployable to free hosting platforms like Render.com.

## Features

- 🤖 **LangGraph Agent**: Intelligent agent that decides when to fetch weather data
- 🌡️ **Real-time Weather**: Uses Open-Meteo API (free, no API key required)
- 🚀 **Fast LLM**: Powered by Groq's Llama 3.3 70B (free tier)
- 🐳 **Docker Ready**: Easy deployment to any container platform
- 📚 **OpenAPI Docs**: Auto-generated API documentation

## Quick Start

### 1. Get a Groq API Key (Free)

1. Go to [console.groq.com](https://console.groq.com)
2. Sign up for a free account
3. Create an API key

### 2. Local Development

```bash
# Clone and navigate to the project
cd weather-agent

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set environment variable
export GROQ_API_KEY=your_api_key_here  # On Windows: set GROQ_API_KEY=your_api_key_here

# Run the server
python -m app.main
```

The API will be available at `http://localhost:8000`

### 3. Test the Agent

```bash
# Using curl
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What is the weather in Tokyo?"}'

# Or visit the docs
open http://localhost:8000/docs
```

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | API information and example queries |
| `/health` | GET | Health check for monitoring |
| `/chat` | POST | Send a message to the agent |
| `/docs` | GET | OpenAPI documentation |

### Chat Request Example

```json
POST /chat
{
  "message": "What's the weather in London?",
  "conversation_id": "optional-session-id"
}
```

### Chat Response Example

```json
{
  "response": "**Weather for London, United Kingdom**\n\n🌡️ Temperature: 15°C\n🤔 Feels like: 14°C\n💧 Humidity: 72%\n🌬️ Wind: 12 km/h from SW\n☁️ Conditions: Partly cloudy ⛅",
  "conversation_id": "optional-session-id"
}
```

## Deploy to Render.com (Free)

### Option 1: Deploy with GitHub

1. **Push to GitHub**
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   gh repo create weather-agent --public --push
   ```

2. **Create Render Account**
   - Go to [render.com](https://render.com)
   - Sign up with GitHub

3. **Create New Web Service**
   - Click "New" → "Web Service"
   - Connect your GitHub repository
   - Configure:
     - **Name**: `weather-agent`
     - **Runtime**: Docker
     - **Instance Type**: Free
   - Add Environment Variable:
     - `GROQ_API_KEY`: Your Groq API key
   - Click "Create Web Service"

4. **Access Your Agent**
   - Wait for deployment (2-3 minutes)
   - Your agent will be at: `https://weather-agent-xxxx.onrender.com`

### Option 2: Deploy with Docker (Any Platform)

```bash
# Build the image
docker build -t weather-agent .

# Run locally
docker run -p 8000:8000 -e GROQ_API_KEY=your_key weather-agent

# Push to container registry
docker tag weather-agent your-registry/weather-agent
docker push your-registry/weather-agent
```

## Alternative Hosting Options

### Railway.app
1. Install Railway CLI: `npm install -g @railway/cli`
2. Login: `railway login`
3. Deploy: `railway up`
4. Add env var: `railway variables set GROQ_API_KEY=your_key`

### Fly.io
1. Install Fly CLI: `brew install flyctl`
2. Login: `fly auth login`
3. Launch: `fly launch`
4. Set secret: `fly secrets set GROQ_API_KEY=your_key`

### Hugging Face Spaces
1. Create a new Space with Docker SDK
2. Add `GROQ_API_KEY` as a secret
3. Push the repository

## Project Structure

```
weather-agent/
├── app/
│   ├── __init__.py      # Package init
│   ├── main.py          # FastAPI application
│   ├── agent.py         # LangGraph agent
│   └── tools.py         # Weather tool
├── Dockerfile           # Container configuration
├── requirements.txt     # Python dependencies
├── .env.example         # Environment template
├── .gitignore          # Git ignore rules
└── README.md           # This file
```

## How It Works

1. **User sends a message** via the `/chat` endpoint
2. **LangGraph agent receives the message** and decides if it needs weather data
3. **If weather is requested**, the agent calls the `get_weather` tool
4. **Tool fetches data** from Open-Meteo API (geocoding + weather)
5. **Agent formats the response** and returns it to the user

```
User: "What's the weather in Paris?"
  │
  ▼
┌─────────────┐
│ LangGraph   │──▶ Tool Call: get_weather("Paris")
│   Agent     │         │
└─────────────┘         ▼
       ▲          ┌─────────────┐
       │          │ Open-Meteo  │
       │          │    API      │
       │          └─────────────┘
       │                │
       └────────────────┘
              │
              ▼
     Formatted weather response
```

## Customization

### Add More Tools

Edit `app/tools.py` to add more tools:

```python
@tool
def get_news(topic: str) -> str:
    """Fetch latest news for a topic."""
    # Your implementation
    pass

# Add to available tools
available_tools = [get_weather, get_news]
```

### Change LLM Provider

Edit `app/agent.py` to use a different LLM:

```python
# For OpenAI
from langchain_openai import ChatOpenAI
llm = ChatOpenAI(model="gpt-4o-mini", api_key=os.getenv("OPENAI_API_KEY"))

# For Google
from langchain_google_genai import ChatGoogleGenerativeAI
llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash", api_key=os.getenv("GOOGLE_API_KEY"))
```

## Troubleshooting

### "GROQ_API_KEY not configured"
- Make sure you've set the `GROQ_API_KEY` environment variable
- Check if the key is valid at [console.groq.com](https://console.groq.com)

### "Could not find city"
- Check the spelling of the city name
- Try using the full city name (e.g., "New York City" instead of "NYC")

### Slow responses on Render free tier
- Free tier instances sleep after 15 minutes of inactivity
- First request after sleep takes ~30 seconds to wake up
- Consider upgrading to paid tier for always-on service

## License

MIT License - feel free to use and modify!