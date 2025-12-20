# Physical AI & Humanoid Robotics Textbook - Master Specification

## Project Overview
**Name:** Physical AI & Humanoid Robotics Technical Textbook  
**Type:** AI-Native Educational Platform  
**Timeline:** Overnight Hackathon Build  
**Deployment:** GitHub Pages  

## Core Requirements

### 1. Docusaurus-Based Textbook
- Modern documentation site
- Markdown-based chapters
- Searchable content
- Mobile responsive
- Fast static site generation

### 2. Content Structure
**Target Audience:** University students (junior/senior level)  
**Course Length:** 10-week quarter system  
**Prerequisites:** Basic programming, calculus, linear algebra  

**Chapters:**
1. Introduction to Physical AI
2. Humanoid Robot Hardware Architecture
3. Sensors and Perception Systems
4. Actuators and Motion Control
5. ROS 2 Fundamentals for Robotics
6. Kinematics and Dynamics
7. Path Planning and Navigation
8. Vision and Object Recognition
9. Human-Robot Interaction
10. Advanced Topics and Future Directions

### 3. RAG Chatbot System
**Purpose:** Answer questions from textbook content  
**Features:**
- Full-book context search
- Highlighted-text context mode
- Refuse to hallucinate (only answer from book)
- Conversation history per user
- Cite specific chapters/sections

**Tech Stack:**
- FastAPI backend
- Qdrant Cloud (vector embeddings)
- OpenAI embeddings + GPT-4
- Neon Serverless Postgres (user data)

### 4. Bonus Features
- [ ] Better-Auth authentication
- [ ] User personalization (adapt to background: CS vs ME vs EE)
- [ ] Urdu translation toggle
- [ ] Progress tracking
- [ ] Bookmarking

## Technical Architecture

### Frontend
- **Framework:** Docusaurus v3
- **Styling:** Default theme + custom CSS
- **Chatbot Widget:** Custom React component
- **Deployment:** GitHub Pages

### Backend
- **Framework:** FastAPI (Python)
- **Hosting:** Render.com or Railway (free tier)
- **Endpoints:**
  - `POST /api/chat` - Main chat interface
  - `POST /api/chat/context` - Highlighted text queries
  - `GET /api/health` - Health check

### Data Layer
- **Vector DB:** Qdrant Cloud (free tier, 1GB)
- **SQL DB:** Neon Serverless Postgres
- **Embeddings:** OpenAI text-embedding-3-small
- **LLM:** OpenAI GPT-4o-mini

## Agent Definitions

### Agent 1: Book Author Agent
**Role:** Content generation specialist  
**Responsibilities:**
- Generate chapter content following academic structure
- Include learning objectives, key concepts, examples
- Create exercises and review questions
- Ensure consistent tone and difficulty progression

**Input:** Chapter outline, target audience, prerequisites  
**Output:** Complete markdown chapter with sections, examples, exercises

### Agent 2: Robotics Explainer Agent
**Role:** Technical examples and code specialist  
**Responsibilities:**
- Generate ROS 2 code examples
- Create hardware intuition explanations
- Develop pseudocode for algorithms
- Provide real-world application context

**Input:** Concept name, complexity level, context  
**Output:** Code snippets, diagrams (text description), practical examples

### Agent 3: RAG Engineer Agent
**Role:** Search and retrieval specialist  
**Responsibilities:**
- Design chunking strategy for textbook content
- Implement embedding pipeline
- Optimize retrieval logic
- Handle context-aware queries

**Input:** Book content, query patterns  
**Output:** Chunking spec, retrieval code, relevance scoring logic

## Content Guidelines

### Writing Style
- Academic but accessible
- Avoid unnecessary jargon (or define when used)
- Use analogies for complex concepts
- Include visual descriptions (for diagrams)
- Progressive complexity within chapters

### Code Examples
- ROS 2 Python preferred
- Include comments explaining each section
- Show both simple and realistic versions
- Provide expected output

### Exercises
- 3-5 per chapter
- Range: conceptual questions to coding challenges
- Include hints
- Solutions in separate section

## Deployment Requirements

### GitHub Pages
- Build Docusaurus static site
- Deploy to `gh-pages` branch
- Custom domain optional

### Backend Deployment
- Deploy FastAPI to Render/Railway
- Set environment variables
- Configure CORS for frontend origin

### Demo Video (90 seconds)
Must show:
1. Textbook navigation (10s)
2. Chatbot answering from content (30s)
3. Highlighted text query (20s)
4. Bonus feature (if implemented) (20s)
5. Call to action (10s)

## Success Criteria (Judging Rubric Alignment)

### Innovation (30 points)
- Spec-Kit Plus methodology with 3 agents
- RAG system with context-aware retrieval
- Highlighted-text query feature

### Technical Execution (25 points)
- Clean architecture (frontend/backend separation)
- Proper error handling
- Responsive design
- Working deployment

### User Experience (20 points)
- Intuitive navigation
- Fast load times
- Clear chatbot interface
- Helpful error messages

### Content Quality (15 points)
- Accurate technical information
- Well-structured chapters
- Useful code examples
- Clear explanations

### Presentation (10 points)
- Professional demo video
- Clear value proposition
- Working live demo

## File Structure
```
textbook-hackathon/
├── specs/
│   ├── main-spec.md (this file)
│   ├── book-author-agent-spec.md
│   ├── robotics-explainer-agent-spec.md
│   └── rag-engineer-agent-spec.md
├── agents/
│   ├── book-author-agent.md
│   ├── robotics-explainer-agent.md
│   └── rag-engineer-agent.md
├── docs/ (Docusaurus site)
│   ├── docs/
│   │   ├── chapter-01/
│   │   ├── chapter-02/
│   │   └── ...
│   ├── src/
│   │   └── components/
│   │       └── ChatWidget/
│   └── docusaurus.config.js
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── rag/
│   │   └── auth/
│   ├── requirements.txt
│   └── README.md
└── README.md
```

## Next Steps
1. Initialize Docusaurus in `docs/` folder
2. Create agent specification files
3. Generate Chapter 5 (ROS 2) as template
4. Set up backend with basic RAG
5. Embed chatbot widget
6. Deploy both frontend and backend
7. Create demo video