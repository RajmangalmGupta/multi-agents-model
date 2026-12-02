# 🔬 ResearchMind

**ResearchMind** is a Multi-Agent AI System built with Streamlit and LangChain. It uses a collaborative approach where four specialized AI agents (Search, Reader, Writer, and Critic) work together to generate deep, polished, and highly accurate research reports on any topic.

## ✨ Features

- **Search Agent**: Scours the web using Tavily for the most recent and reliable information.
- **Reader Agent**: Scrapes and extracts deep content from the top identified resources.
- **Writer Chain**: Synthesizes the gathered information into a comprehensive draft report.
- **Critic Chain**: Reviews, scores, and provides critical feedback on the drafted report.
- **Real-Time UI**: Watch the agents execute their tasks in real-time through a beautiful, custom-styled Streamlit interface.

## 🚀 Quick Start

### 1. Clone the repository
```bash
git clone https://github.com/RajmangalmGupta/multi-agents-model.git
cd multi-agents-model
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Environment Variables
Create a `.env` file in the root directory and add your API keys. The system requires the following keys:
```env
NEXUS_API_KEY="your_nexus_api_key_here"
NEXUS_BASE_URL="https://nexusapi.navigatelabs.ai"
NEXUS_MODEL="nova-micro"
TAVILY_API_KEY="your_tavily_api_key_here"
OPENWEATHER_API_KEY="your_openweather_api_key_here"
```

### 4. Run the App
```bash
streamlit run app.py
```

## ☁️ Deploying to Streamlit Community Cloud

1. Push your code to a public GitHub repository.
2. Go to [share.streamlit.io](https://share.streamlit.io/) and click **New App**.
3. Select your repository, branch, and set the main file path to `app.py`.
4. Go to **Advanced settings** and paste the contents of your `.env` file into the **Secrets** box.
5. Click **Deploy!**

---
*Built with [Streamlit](https://streamlit.io/) and LangChain.*
