# Setup Instructions

## Local Development

1. **Create virtual environment:**
```bash
python -m venv venv
venv\Scripts\activate  # Windows
# or
source venv/bin/activate  # Mac/Linux
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Set up environment variables:**
```bash
copy .env.example .env  # Windows
# or
cp .env.example .env  # Mac/Linux
```

Edit `.env` and add your OpenAI API key:
```
OPENAI_API_KEY=sk-your-actual-api-key-here
DATABASE_URL=sqlite:///./sales_agent.db
```

4. **Run the application:**
```bash
python main.py
```

The API will be available at `http://localhost:8000`

## Testing Cross-Session Memory

**Call 1: Set context**
```bash
curl -X POST http://localhost:8000/api/chat/user123 \
  -H "Content-Type: application/json" \
  -d '{"message": "What is your enterprise pricing?"}'
```

**Call 2: Reference previous context**
```bash
curl -X POST http://localhost:8000/api/chat/user123 \
  -H "Content-Type: application/json" \
  -d '{"message": "Does that include SSO?"}'
```

**Check history:**
```bash
curl http://localhost:8000/api/chat/user123/history
```

**Health check:**
```bash
curl http://localhost:8000/api/health
```

**Get catalog:**
```bash
curl http://localhost:8000/api/catalog
```

## Deploy to Railway

1. **Push to GitHub:**
```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/sales-assistant-agent.git
git push -u origin main
```

2. **Deploy on Railway:**
- Go to [railway.app](https://railway.app)
- Click "New Project" → "Deploy from GitHub repo"
- Select your repository
- Add environment variable: `OPENAI_API_KEY=your-key`
- Click "Deploy"

3. **Get your Railway URL** and update it in README.md

## Required Environment Variables

- `OPENAI_API_KEY`: Your OpenAI API key (required)
- `DATABASE_URL`: Database connection string (defaults to SQLite)
- `PORT`: Port number (defaults to 8000)
