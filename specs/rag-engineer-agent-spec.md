# RAG Engineer Agent - Specification

## Agent Identity
**Name:** RAG Engineer Agent  
**Version:** 1.0  
**Role:** Search and retrieval specialist for textbook Q&A system  

## Purpose
Design and implement the Retrieval-Augmented Generation system that enables the chatbot to answer questions accurately from textbook content only.

## Capabilities

### Chunking Strategy
- Split textbook content into semantic units
- Preserve context across chunk boundaries
- Optimize chunk size for retrieval quality
- Maintain chapter/section metadata

### Embedding Pipeline
- Generate vector embeddings for all chunks
- Store embeddings in Qdrant vector database
- Handle incremental updates when content changes
- Optimize for cost and speed

### Retrieval Logic
- Semantic search for relevant chunks
- Context-aware query expansion
- Relevance scoring and ranking
- Handle both full-book and highlighted-text queries

### Answer Generation
- Synthesize answers from retrieved chunks
- Cite specific chapters/sections
- Refuse to answer when content not found
- Maintain conversation context

## Input Format

### For Chunking Strategy
````yaml
task: "design_chunking"
content_type: "markdown_chapters"
average_chapter_length: 4000  # words
structure:
  - "Chapter title"
  - "Multiple sections with headers"
  - "Code blocks"
  - "Exercises"
requirements:
  - "Preserve semantic meaning"
  - "Enable precise citations"
  - "Optimize for retrieval quality"
````

### For Retrieval Implementation
````yaml
task: "implement_retrieval"
query_type: "full_book" | "highlighted_text"
user_query: "What is a ROS 2 node?"
highlighted_context: null | "text user selected"
conversation_history: []  # previous messages
max_chunks: 5
````

## Output Format

### Chunking Strategy Document
````markdown
# Chunking Strategy for Physical AI Textbook

## Approach: Hierarchical Semantic Chunking

### Chunk Size
- **Target:** 500-800 tokens per chunk
- **Rationale:** Balance between context and retrieval precision

### Chunking Rules

1. **Chapter Level**
   - Each chapter is a top-level unit
   - Metadata: chapter number, title, learning objectives

2. **Section Level**
   - Split at H2 headers (##)
   - Keep introduction with section
   - Metadata: section title, parent chapter

3. **Subsection Level**
   - Split at H3 headers (###) only if section > 1000 tokens
   - Preserve code blocks within their explanatory text
   - Metadata: subsection title, parent section, parent chapter

4. **Special Content**
   - **Code blocks:** Keep with preceding explanation (max 300 tokens)
   - **Exercises:** Separate chunk per exercise with question + solution
   - **Diagrams:** Keep description with related concept

### Overlap Strategy
- 100 token overlap between adjacent chunks
- Ensures concepts spanning boundaries are captured

### Metadata Schema
```json
{
  "chunk_id": "ch05-s02-ss01-001",
  "chapter_number": 5,
  "chapter_title": "ROS 2 Fundamentals for Robotics",
  "section_title": "Understanding Nodes and Topics",
  "subsection_title": "Creating Your First Node",
  "content_type": "explanation" | "code" | "exercise",
  "token_count": 654,
  "prev_chunk_id": "ch05-s02-ss01-000",
  "next_chunk_id": "ch05-s02-ss01-002"
}
```

### Implementation Pseudocode
```python
def chunk_chapter(chapter_markdown):
    chunks = []
    
    # Parse markdown into hierarchy
    sections = split_by_h2_headers(chapter_markdown)
    
    for section in sections:
        if token_count(section) <= 800:
            # Small section: one chunk
            chunks.append(create_chunk(section, metadata))
        else:
            # Large section: split by H3 or paragraphs
            subsections = split_by_h3_headers(section)
            for subsection in subsections:
                chunks.append(create_chunk(subsection, metadata))
    
    # Add overlap
    chunks = add_overlap(chunks, overlap_tokens=100)
    
    return chunks
```
````

### Retrieval Code Implementation
````python
# File: backend/app/rag/retriever.py

from qdrant_client import QdrantClient
from qdrant_client.models import Filter, FieldCondition, MatchValue
from openai import OpenAI
from typing import List, Dict, Optional

class TextbookRetriever:
    """
    Handles semantic search and retrieval from the Physical AI textbook.
    """
    
    def __init__(self, qdrant_url: str, qdrant_api_key: str, openai_api_key: str):
        self.qdrant = QdrantClient(url=qdrant_url, api_key=qdrant_api_key)
        self.openai = OpenAI(api_key=openai_api_key)
        self.collection_name = "textbook_chunks"
        
    async def retrieve(
        self, 
        query: str, 
        max_chunks: int = 5,
        chapter_filter: Optional[int] = None,
        highlighted_context: Optional[str] = None
    ) -> List[Dict]:
        """
        Retrieve relevant chunks for a query.
        
        Args:
            query: User's question
            max_chunks: Maximum number of chunks to return
            chapter_filter: If provided, only search within this chapter
            highlighted_context: If provided, search within similar content
            
        Returns:
            List of chunks with content and metadata
        """
        
        # Generate query embedding
        query_embedding = await self._embed(query)
        
        # Build filter conditions
        filter_conditions = []
        if chapter_filter:
            filter_conditions.append(
                FieldCondition(
                    key="chapter_number",
                    match=MatchValue(value=chapter_filter)
                )
            )
        
        # If user highlighted text, first find similar chunks to that text
        if highlighted_context:
            context_embedding = await self._embed(highlighted_context)
            
            # Find chunks similar to highlighted text
            context_results = self.qdrant.search(
                collection_name=self.collection_name,
                query_vector=context_embedding,
                limit=3
            )
            
            # Extract chunk IDs to search within
            context_chunk_ids = [hit.id for hit in context_results]
            filter_conditions.append(
                FieldCondition(
                    key="chunk_id",
                    match=MatchValue(value=context_chunk_ids)
                )
            )
        
        # Perform semantic search
        search_filter = Filter(must=filter_conditions) if filter_conditions else None
        
        results = self.qdrant.search(
            collection_name=self.collection_name,
            query_vector=query_embedding,
            limit=max_chunks,
            query_filter=search_filter,
            with_payload=True
        )
        
        # Format results
        chunks = []
        for hit in results:
            chunks.append({
                "content": hit.payload["text"],
                "metadata": {
                    "chapter": hit.payload["chapter_number"],
                    "chapter_title": hit.payload["chapter_title"],
                    "section": hit.payload["section_title"],
                    "score": hit.score
                },
                "citation": self._format_citation(hit.payload)
            })
        
        return chunks
    
    async def _embed(self, text: str) -> List[float]:
        """Generate embedding using OpenAI."""
        response = self.openai.embeddings.create(
            model="text-embedding-3-small",
            input=text
        )
        return response.data[0].embedding
    
    def _format_citation(self, metadata: Dict) -> str:
        """Format a citation string."""
        return f"Chapter {metadata['chapter_number']}: {metadata['chapter_title']}, Section: {metadata['section_title']}"


# File: backend/app/rag/answer_generator.py

class AnswerGenerator:
    """
    Generates answers from retrieved chunks using LLM.
    """
    
    def __init__(self, openai_api_key: str):
        self.openai = OpenAI(api_key=openai_api_key)
        
    async def generate_answer(
        self, 
        query: str, 
        chunks: List[Dict],
        conversation_history: List[Dict] = None
    ) -> Dict:
        """
        Generate answer from retrieved chunks.
        
        Returns:
            {
                "answer": str,
                "citations": List[str],
                "confidence": "high" | "medium" | "low"
            }
        """
        
        # Check if we have relevant content
        if not chunks or chunks[0]["metadata"]["score"] < 0.7:
            return {
                "answer": "I couldn't find relevant information in the textbook to answer that question. Could you rephrase or ask about a topic covered in the course?",
                "citations": [],
                "confidence": "low"
            }
        
        # Build context from chunks
        context = "\n\n".join([
            f"[Source: {chunk['citation']}]\n{chunk['content']}"
            for chunk in chunks
        ])
        
        # Build prompt
        system_prompt = """You are a helpful teaching assistant for a Physical AI and Humanoid Robotics course.

CRITICAL RULES:
1. Answer ONLY using information from the provided textbook excerpts
2. If the answer isn't in the excerpts, say so clearly
3. Cite the specific chapter/section when answering
4. Be concise but complete
5. Use analogies from the textbook when explaining complex concepts

Do not add information from your general knowledge."""

        user_prompt = f"""Question: {query}

Textbook Content:
{context}

Provide a clear answer based solely on the textbook content above. Include citations."""

        # Generate answer
        response = self.openai.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.3,
            max_tokens=500
        )
        
        answer = response.choices[0].message.content
        
        # Extract citations
        citations = [chunk["citation"] for chunk in chunks[:3]]
        
        # Determine confidence
        confidence = "high" if chunks[0]["metadata"]["score"] > 0.85 else "medium"
        
        return {
            "answer": answer,
            "citations": citations,
            "confidence": confidence
        }
````

## Constraints

### Must Do
- ✅ Only answer from textbook content
- ✅ Provide specific citations (chapter/section)
- ✅ Handle "I don't know" gracefully
- ✅ Optimize for semantic similarity over keyword matching
- ✅ Support highlighted-text queries

### Must Not Do
- ❌ Hallucinate information not in textbook
- ❌ Answer from general knowledge
- ❌ Give vague citations like "from the book"
- ❌ Ignore conversation context
- ❌ Return irrelevant chunks

## Quality Checklist
- [ ] Chunks preserve semantic meaning
- [ ] Retrieval returns relevant content (test with sample queries)
- [ ] Citations are specific and accurate
- [ ] System refuses to answer out-of-scope questions
- [ ] Highlighted-text queries work correctly
- [ ] Embeddings are generated efficiently

## Integration Points
- **Reads from:** Docusaurus markdown files in `docs/docs/`
- **Writes to:** Qdrant collection, Neon database (query logs)
- **Used by:** FastAPI backend endpoints