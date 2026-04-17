from backend.services.llm_client import LLMClient

class ContentGenerator:
    def __init__(self):
        self.llm = LLMClient()

    def extract_concepts(self, text: str) -> dict:
        """Extract key concepts from text using LLM"""
        try:
            prompt = f"""Extract the 5-10 most important concepts from this text.
For each concept, provide a brief definition.

Format your response as JSON with this structure:
{{"concepts": [{{"name": "concept_name", "definition": "short definition"}}]}}

Text:
{text[:2000]}"""

            concepts_data = self.llm.generate_json(prompt, max_tokens=1000)
            return {"success": True, "concepts": concepts_data.get("concepts", [])}

        except Exception as e:
            return {"success": False, "error": str(e)}

    def generate_explanation(self, concept: str, learning_style: str = "logical") -> str:
        """Generate explanation for a concept in specific learning style"""
        try:
            style_descriptions = {
                "visual": "Use visual descriptions, diagrams, and color references",
                "spatial": "Use 3D spatial descriptions, positions, and movements",
                "logical": "Use step-by-step logical explanations",
                "emotional": "Use story-based narrative approach",
                "kinesthetic": "Use hands-on, physical demonstration descriptions",
            }

            style_hint = style_descriptions.get(learning_style.lower(), style_descriptions["logical"])

            prompt = f"""Explain this concept in a way that suits {learning_style} learners.
{style_hint}

Concept: {concept}

Keep explanation concise (2-3 paragraphs max)."""

            return self.llm.generate(prompt, max_tokens=500)

        except Exception as e:
            return f"Error generating explanation: {str(e)}"