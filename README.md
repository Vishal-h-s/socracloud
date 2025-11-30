# SocraCode

A Socratic learning platform for coding that helps students learn by guiding them to discover solutions themselves rather than providing direct answers.

## Features

- Interactive code editor with syntax highlighting
- AI-powered Socratic teaching method
- Real-time code analysis and feedback
- Guided hints and questions instead of direct solutions
- Chat interface for student-teacher interaction
- Line-by-line code highlighting for focused learning

## Tech Stack

### Frontend
- Next.js 14+ (React)
- TypeScript
- Tailwind CSS
- CodeMirror 6 (code editor)

### Backend
- FastAPI (Python)
- Pydantic v2 (data validation)
- OpenAI SDK (Gemini integration)
- Google Gemini 2.0 Flash (AI model)

## Getting Started

### Prerequisites
- Node.js 18+ and npm
- Python 3.9+
- Gemini API key

### Backend Setup

1. Navigate to backend directory:
```bash
cd backend
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create `.env` file:
```bash
cp .env.example .env
```

5. Add your Gemini API key to `.env`:
```
GEMINI_API_KEY=your_actual_api_key_here
```

6. Run the backend server:
```bash
python main.py
```

The API will be available at `http://localhost:8000`

### Frontend Setup

1. Navigate to frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Install CodeMirror dependencies:
```bash
npm install @codemirror/state @codemirror/view @codemirror/lang-javascript @codemirror/lang-python @codemirror/theme-one-dark @codemirror/basic-setup
```

4. Run the development server:
```bash
npm run dev
```

The app will be available at `http://localhost:3000`

## Usage

1. Enter a coding question or problem statement
2. Write your solution in the code editor
3. Click "Analyze" to get Socratic feedback
4. The AI will highlight specific lines and ask guiding questions
5. Use the chat sidebar to interact with the AI
6. Modify your code based on the hints
7. Re-analyze until your solution is correct

## API Documentation

Once the backend is running, visit `http://localhost:8000/docs` for interactive API documentation.

## Project Structure

```
socracode/
├── frontend/          # Next.js frontend application
│   ├── app/          # Next.js app directory
│   ├── components/   # React components
│   └── public/       # Static assets
├── backend/          # FastAPI backend application
│   ├── main.py      # FastAPI app entry point
│   ├── models.py    # Pydantic models
│   ├── routes.py    # API routes
│   └── service.py   # Gemini integration
└── README.md        # This file
```

## License

MIT
# socracloud
# socracloud
