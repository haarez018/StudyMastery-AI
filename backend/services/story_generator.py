from backend.services.llm_client import LLMClient
import json

class StoryGenerator:
    """Wrap educational concepts in compelling narratives"""

    def __init__(self):
        self.llm = LLMClient()

    STORY_TYPES = {
        "heist": "A clever heist/theft story where the concept is the 'robbery'",
        "adventure": "An epic adventure/quest where the concept is the journey",
        "mystery": "A mystery to solve where the concept is the clue",
        "character_arc": "A character transformation where the concept enables change",
        "origin_story": "The origin story of how something came to be",
        "battle": "A conflict/battle where the concept is the weapon or strategy",
    }

    def generate_story_narrative(
        self,
        concept: str,
        definition: str = None,
        story_type: str = "heist",
        interest: str = None,
        learning_style: str = "emotional",
    ) -> dict:
        """Generate a story-wrapped explanation of a concept"""

        if story_type not in self.STORY_TYPES:
            story_type = "heist"

        story_description = self.STORY_TYPES[story_type]

        # Build interest context
        interest_context = f"\nThe story should heavily involve {interest} themes." if interest else ""

        prompt = f"""Create an engaging, memorable story that teaches the concept of {concept}.

Concept Definition: {definition if definition else "Explain as you teach"}

Story Type: {story_type}
Story Description: {story_description}
{interest_context}

The story should:
1. Be 2-3 paragraphs long
2. Use vivid, descriptive language
3. Have clear characters and plot
4. Subtly teach the concept through narrative
5. Be age-appropriate and engaging
6. End with a "lesson learned" that reveals the concept

Format as JSON:
{{
    "title": "Catchy story title",
    "story": "The full narrative (2-3 paragraphs)",
    "characters": ["character 1", "character 2"],
    "plot_summary": "One sentence summary",
    "lesson": "What the concept teaches",
    "key_insights": ["insight 1", "insight 2", "insight 3"],
    "engagement_level": 8.5,
    "memorability_score": 9.2
}}

Return ONLY valid JSON."""

        try:
            story_data = self.llm.generate_json(prompt, max_tokens=1500)

            return {
                "success": True,
                "story": story_data,
                "story_type": story_type,
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e),
            }

    def generate_multiple_story_versions(
        self,
        concept: str,
        definition: str = None,
        interest: str = None,
        learning_style: str = "emotional",
    ) -> dict:
        """Generate the same concept in multiple story formats"""

        stories = {}

        for story_type in ["heist", "adventure", "mystery", "character_arc"]:
            result = self.generate_story_narrative(
                concept=concept,
                definition=definition,
                story_type=story_type,
                interest=interest,
                learning_style=learning_style,
            )

            if result["success"]:
                stories[story_type] = result["story"]

        return {
            "success": True,
            "concept": concept,
            "story_versions": len(stories),
            "stories": stories,
        }

    def generate_learning_journey(
        self,
        concept: str,
        definition: str = None,
        interest: str = None,
    ) -> dict:
        """Create a complete learning journey wrapped in a story arc"""

        prompt = f"""Create a complete learning journey for the concept: {concept}

Definition: {definition if definition else "Explain the concept"}

Interest: {interest if interest else "General"}

Design a 5-act learning structure:
1. **The Setup** - Introduce the problem/mystery
2. **The Challenge** - Encounter the core concept
3. **The Discovery** - Learn how the concept works
4. **The Application** - See it in action
5. **The Mastery** - Become expert in the concept

Format as JSON:
{{
    "concept": "{concept}",
    "journey_title": "Epic title for this learning journey",
    "acts": [
        {{
            "act_number": 1,
            "title": "Act title",
            "narrative": "Story paragraph",
            "learning_objective": "What student learns",
            "key_concept": "Main idea",
            "engagement": "How to engage student"
        }},
        ...5 total acts
    ],
    "total_duration_minutes": 45,
    "difficulty_progression": "beginner → intermediate → advanced",
    "expected_retention": "85-95%"
}}

Return ONLY valid JSON with all 5 acts."""

        try:
            journey_data = self.llm.generate_json(prompt, max_tokens=2000)

            return {
                "success": True,
                "journey": journey_data,
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e),
            }

    def adapt_story_to_learning_style(
        self,
        story: str,
        learning_style: str,
    ) -> dict:
        """Adapt an existing story to match a specific learning style"""

        style_adaptations = {
            "visual": "Add vivid visual descriptions, colors, diagrams, and spatial elements",
            "spatial": "Emphasize positions, movements, 3D relationships, and spatial navigation",
            "logical": "Break into logical steps, sequences, and cause-effect relationships",
            "emotional": "Heighten emotional stakes, character development, and feelings",
            "kinesthetic": "Add actions, movements, hands-on activities, and physical sensations",
        }

        adaptation_hint = style_adaptations.get(learning_style, style_adaptations["emotional"])

        prompt = f"""Adapt this learning story to match the {learning_style} learning style.

{adaptation_hint}

Original Story:
{story}

Provide the adapted version that:
1. Maintains all the core concept learning
2. Emphasizes the learning style
3. Remains engaging and memorable
4. Is 2-3 paragraphs

Return ONLY the adapted story text, no JSON."""

        try:
            adapted_story = self.llm.generate(prompt, max_tokens=1000)

            return {
                "success": True,
                "original_style": "general",
                "adapted_style": learning_style,
                "adapted_story": adapted_story,
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e),
            }
