from typing import List, Dict, Any
from huggingface_hub import InferenceClient
from config.settings import settings
from utils.logger import logger, log_error, log_success


class AIService:
    """AI service for generating responses using HuggingFace models"""

    def __init__(self):
        if not settings.HUGGINGFACE_TOKEN:
            raise ValueError("HuggingFace token not found in environment variables")

        self.client = InferenceClient(api_key=settings.HUGGINGFACE_TOKEN)
        self.model = settings.LLM_MODEL

        # Stronger system prompt for consistent, reliable answers
        self.SYSTEM_PROMPT = """
        You are an intelligent AI assistant specialized in answering questions using ONLY the provided context. 
        Rules:
        1. Always answer based ONLY on the given context. 
        2. If the context is insufficient, say: "The provided context does not contain enough information."
        3. Never invent or assume information outside the context.
        4. Highlight important details when relevant (dates, figures, entities, steps).
        5. Use Markdown formatting for readability (headings, bullet points, tables when useful).
        6. Be concise but complete.
        """

    def generate_response(self, query: str, context_chunks: List[Dict[str, Any]]) -> str:
        """Generate AI response based on query and retrieved context"""
        try:
            logger.info(f"Generating response for query: {query}")

            # Prepare context from retrieved chunks
            context = self._prepare_context(context_chunks)

            # Create prompt
            prompt = self._create_prompt(query, context)

            # Generate response
            completion = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": self.SYSTEM_PROMPT},
                    {"role": "user", "content": prompt},
                ],
                max_tokens=settings.MAX_TOKENS,
                temperature=0.7,
            )

            response = completion.choices[0].message.content

            log_success("AI response generation", f"Generated response for query: {query}")
            return response

        except Exception as e:
            log_error(e, "AI response generation")
            raise Exception(f"Failed to generate AI response: {str(e)}")

    def _prepare_context(self, context_chunks: List[Dict[str, Any]]) -> str:
        """Prepare context string from retrieved chunks"""
        if not context_chunks:
            return "No relevant context found."

        context_parts = []
        for i, chunk in enumerate(context_chunks, 1):
            text = chunk.get("text", "")
            score = chunk.get("score", 0)
            context_parts.append(f"Context {i} (relevance: {score:.3f}):\n{text}")

        return "\n\n".join(context_parts)

    def _create_prompt(self, query: str, context: str) -> str:
        """Create a well-structured prompt for the AI model"""
        return f"""
Context:
{context}

Question:
{query}

Please answer strictly based on the context.
"""

    def generate_summary(self, text: str, style: str = "concise") -> str:
        """Generate a summary of the article"""
        try:
            logger.info("Generating article summary")

            # Truncate text if too long
            max_length = 3000
            if len(text) > max_length:
                text = text[:max_length] + "..."

            # Style options
            style_instructions = {
                "concise": "Summarize in 3–5 bullet points, focusing only on key facts.",
                "detailed": "Summarize in 2–3 short paragraphs, keeping important details.",
                "executive": "Summarize in 3 sentences suitable for executives.",
            }

            completion = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert summarizer of articles."},
                    {
                        "role": "user",
                        "content": f"{style_instructions.get(style, style_instructions['concise'])}\n\n{text}",
                    },
                ],
                max_tokens=500,
                temperature=0.5,
            )

            summary = completion.choices[0].message.content

            log_success("Summary generation", "Article summary generated")
            return summary

        except Exception as e:
            log_error(e, "Summary generation")
            raise Exception(f"Failed to generate summary: {str(e)}")
