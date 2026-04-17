"""
Centralized LLM client that wraps Ollama's API.
Drop-in replacement for Anthropic client used across all services.
"""

import json
import requests
import logging

logger = logging.getLogger(__name__)

OLLAMA_BASE_URL = "http://localhost:11434"


class LLMClient:
    """Unified LLM client using Ollama for local inference."""

    def __init__(self, model: str = None):
        from backend.config import settings
        self.model = model or settings.OLLAMA_MODEL
        self.base_url = settings.OLLAMA_BASE_URL
        self.timeout = settings.OLLAMA_TIMEOUT

    def generate(self, prompt: str, max_tokens: int = 1000, system: str = None) -> str:
        """
        Send a prompt to Ollama and return the response text.

        Args:
            prompt: The user message/prompt
            max_tokens: Maximum tokens in the response (maps to num_predict)
            system: Optional system message

        Returns:
            The response text string
        """
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        return self.chat(messages, max_tokens=max_tokens)

    def chat(self, messages: list, max_tokens: int = 1000) -> str:
        """
        Send a chat conversation to Ollama and return the response text.

        Args:
            messages: List of {"role": ..., "content": ...} dicts
            max_tokens: Maximum tokens in response

        Returns:
            The response text string
        """
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "options": {
                "num_predict": max_tokens,
            },
        }

        try:
            resp = requests.post(
                f"{self.base_url}/api/chat",
                json=payload,
                timeout=self.timeout,
            )
            resp.raise_for_status()
            data = resp.json()
            return data["message"]["content"]
        except requests.exceptions.ConnectionError:
            logger.error("Cannot connect to Ollama at %s. Is it running?", self.base_url)
            raise RuntimeError(
                f"Cannot connect to Ollama at {self.base_url}. "
                "Make sure Ollama is running (start the Ollama app or run 'ollama serve')."
            )
        except requests.exceptions.Timeout:
            logger.error("Ollama request timed out after %ds", self.timeout)
            raise RuntimeError(f"Ollama request timed out after {self.timeout}s")
        except Exception as e:
            logger.error("Ollama request failed: %s", e)
            raise

    def generate_json(self, prompt: str, max_tokens: int = 1000, system: str = None) -> dict:
        """
        Send a prompt and parse the response as JSON.
        Attempts to extract JSON from the response even if there's surrounding text.

        Returns:
            Parsed JSON as a dict
        """
        text = self.generate(prompt, max_tokens=max_tokens, system=system)
        return self._parse_json(text)

    @staticmethod
    def _parse_json(text: str) -> dict:
        """Extract and parse JSON from LLM response text."""
        # Try direct parse first
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            pass

        # Try extracting JSON from markdown code blocks
        for marker in ["```json", "```"]:
            if marker in text:
                start = text.find(marker) + len(marker)
                end = text.find("```", start)
                if end != -1:
                    try:
                        return json.loads(text[start:end].strip())
                    except json.JSONDecodeError:
                        pass

        # Try finding JSON object in text
        json_start = text.find("{")
        json_end = text.rfind("}") + 1
        if json_start != -1 and json_end > json_start:
            try:
                return json.loads(text[json_start:json_end])
            except json.JSONDecodeError:
                pass

        # Try finding JSON array
        json_start = text.find("[")
        json_end = text.rfind("]") + 1
        if json_start != -1 and json_end > json_start:
            try:
                return json.loads(text[json_start:json_end])
            except json.JSONDecodeError:
                pass

        raise ValueError(f"Could not parse JSON from response: {text[:200]}...")
