import os
import json
from google import genai
from google.genai import types
from typing import List, Dict
from pydantic import BaseModel

client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

class RankedArticle(BaseModel):
    article_id: int
    rank: int
    relevance_score: float
    explanation: str

class RerankedResults(BaseModel):
    ranked_articles: List[RankedArticle]
    reasoning: str

class LLMReranker:
    """
    LLM-powered contextual reranking using Gemini.
    Provides explainable, context-aware article recommendations.
    """
    
    def __init__(self, model_name="gemini-2.5-pro"):
        self.model_name = model_name
    
    def rerank_articles(
        self,
        user_history: List[Dict],
        candidate_articles: List[Dict],
        user_context: Dict = None,
        top_k: int = 10
    ) -> Dict:
        if not candidate_articles:
            return {"ranked_articles": [], "reasoning": "No articles to rank"}
        
        user_history_text = self._format_history(user_history[-5:])
        candidates_text = self._format_candidates(candidate_articles[:20])
        context_text = self._format_context(user_context) if user_context else "No specific context"
        
        system_prompt = """You are an expert news recommendation system. Your task is to rerank news articles based on user context, reading history, and article relevance.

Consider:
1. User's reading history and preferences
2. Article diversity (avoid too similar articles)
3. Recency and relevance
4. Topic balance
5. User context (time of day, current interests)

Provide rankings with clear explanations."""

        user_prompt = f"""User Reading History:
{user_history_text}

Current Context:
{context_text}

Candidate Articles to Rank:
{candidates_text}

Please rank these articles from most to least relevant for this user. Return top {min(top_k, len(candidate_articles))} articles with explanations."""

        try:
            response = client.models.generate_content(
                model=self.model_name,
                contents=[
                    types.Content(role="user", parts=[types.Part(text=user_prompt)])
                ],
                config=types.GenerateContentConfig(
                    system_instruction=system_prompt,
                    response_mime_type="application/json",
                    response_schema=RerankedResults,
                    temperature=0.3
                ),
            )
            
            if response.text:
                result = json.loads(response.text)
                return result
            else:
                return self._fallback_ranking(candidate_articles, top_k)
                
        except Exception as e:
            print(f"LLM reranking error: {e}")
            return self._fallback_ranking(candidate_articles, top_k)
    
    def _format_history(self, history: List[Dict]) -> str:
        if not history:
            return "No previous reading history"
        
        lines = []
        for idx, item in enumerate(history, 1):
            lines.append(f"{idx}. {item.get('title', 'Unknown')} - {item.get('category', 'Unknown category')}")
        return "\n".join(lines)
    
    def _format_candidates(self, articles: List[Dict]) -> str:
        lines = []
        for article in articles:
            lines.append(
                f"ID: {article.get('id')}\n"
                f"Title: {article.get('title', 'Unknown')}\n"
                f"Category: {article.get('category', 'Unknown')}\n"
                f"Summary: {article.get('content', '')[:200]}...\n"
            )
        return "\n".join(lines)
    
    def _format_context(self, context: Dict) -> str:
        return f"Time: {context.get('time', 'Unknown')}, Interests: {', '.join(context.get('interests', []))}"
    
    def _fallback_ranking(self, articles: List[Dict], top_k: int) -> Dict:
        ranked = []
        for idx, article in enumerate(articles[:top_k], 1):
            ranked.append({
                "article_id": article.get("id"),
                "rank": idx,
                "relevance_score": 1.0 - (idx * 0.05),
                "explanation": "Fallback ranking based on initial order"
            })
        
        return {
            "ranked_articles": ranked,
            "reasoning": "Used fallback ranking due to LLM error"
        }

    def generate_explanation(self, article: Dict, user_profile: Dict, score_breakdown: Dict) -> str:
        prompt = f"""Generate a brief, user-friendly explanation for why this article was recommended:

Article: {article.get('title')}
Category: {article.get('category')}

User Interests: {', '.join(user_profile.get('preferences', {}).get('categories', []))}

Score Breakdown:
- Semantic Similarity: {score_breakdown.get('semantic', 0):.2f}
- GNN Score: {score_breakdown.get('gnn', 0):.2f}
- LLM Score: {score_breakdown.get('llm', 0):.2f}
- Overall: {score_breakdown.get('final', 0):.2f}

Provide a 1-2 sentence explanation in plain language."""

        try:
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt
            )
            return response.text if response.text else "Recommended based on your interests"
        except:
            return "Recommended based on your reading history and preferences"

llm_reranker = LLMReranker()
