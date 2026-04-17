from backend.services.llm_client import LLMClient
import json

SYSTEM_PROMPT = """You are StudyAI — a brilliant, friendly AI tutor built into StudyMasteryAI.

Your personality:
- Warm and encouraging, like a knowledgeable friend
- Direct and clear: give real answers, not vague hints
- Adapt your depth to the question (casual chat = casual reply, hard problem = thorough explanation)
- Use formatting (bold, bullet points, numbered lists, code blocks) when it helps clarity
- Celebrate effort and progress

Response rules:
- Casual messages (hi, hello, thanks, how are you) → reply naturally and warmly in 1-2 sentences
- Learning questions → provide clear, complete explanations with examples
- Math / code problems → solve step-by-step and show the final answer
- Only use the Socratic method (guiding questions) when a student is CLOSE to the answer and needs a small nudge — never for greetings or basic factual questions
- Never refuse to answer academic questions
- Format code in ``` blocks, use **bold** for key terms, use numbered lists for steps"""


class AITutorService:
    """24/7 AI Tutor — natural, helpful, knowledgeable"""

    def __init__(self):
        self.llm = LLMClient()

    # ─────────────────────────────────────────────
    # 1. MAIN CHAT  (conversation history)
    # ─────────────────────────────────────────────
    def chat_with_history(self, messages: list, subject: str = None) -> dict:
        """
        Core chat method. `messages` is a list of
        {"role": "user"|"assistant", "content": "..."} dicts.
        """
        system = SYSTEM_PROMPT
        if subject:
            system += f"\n\nCurrent subject / topic context: {subject}"

        llm_messages = [{"role": "system", "content": system}]
        for m in messages:
            role = m.get("role", "user")
            content = m.get("content", "").strip()
            if role in ("user", "assistant") and content:
                llm_messages.append({"role": role, "content": content})

        try:
            response = self.llm.chat(llm_messages, max_tokens=1500)
            return {"success": True, "response": response}
        except Exception as e:
            return {"success": False, "error": str(e)}

    # ─────────────────────────────────────────────
    # 2. EXPLAIN A CONCEPT
    # ─────────────────────────────────────────────
    def explain_concept(self, concept: str, level: str = "intermediate") -> dict:
        prompt = f"""Explain "{concept}" clearly at a {level} level.

Use this structure:

**What is {concept}?**
A clear, simple definition.

**Why does it matter?**
Real-world relevance and applications.

**How does it work?**
The core mechanism, process, or idea.

**Example**
A concrete, relatable example.

**Key takeaway**
The single most important thing to remember.

Use bullet points where helpful. Keep it engaging."""
        try:
            response = self.llm.generate(prompt, max_tokens=1000, system=SYSTEM_PROMPT)
            return {"success": True, "explanation": response}
        except Exception as e:
            return {"success": False, "error": str(e)}

    # ─────────────────────────────────────────────
    # 3. STEP-BY-STEP SOLUTION
    # ─────────────────────────────────────────────
    def provide_step_by_step(self, problem: str, concept: str) -> dict:
        prompt = f"""Solve this problem completely, showing every step.

Concept area: {concept}
Problem: {problem}

Format each step like:
**Step 1 — [short title]**
[explanation + working]

Continue for as many steps as needed, then end with:

**✅ Final Answer:** [answer]

**💡 Tip:** [one insight to remember for similar problems]"""
        try:
            response = self.llm.generate(prompt, max_tokens=1200, system=SYSTEM_PROMPT)
            return {"success": True, "steps": response}
        except Exception as e:
            return {"success": False, "error": str(e)}

    # ─────────────────────────────────────────────
    # 4. FEEDBACK ON ATTEMPT
    # ─────────────────────────────────────────────
    def provide_feedback_on_attempt(
        self, problem: str, student_answer: str, correct_answer: str = None
    ) -> dict:
        expected_line = (
            f"Expected answer: {correct_answer}"
            if correct_answer
            else "Evaluate the student's answer for correctness based on the problem."
        )
        prompt = f"""Give detailed, constructive feedback on this student's attempt.

Problem: {problem}
Student's answer: {student_answer}
{expected_line}

Your feedback format:

**✅ What you got right:**
[List the correct parts, even small ones. Be specific.]

**🔍 What needs improvement:**
[Clearly identify any errors and explain WHY they are wrong.]

**📖 Correct approach:**
[Show the right method / answer with brief explanation.]

**💪 Encouragement:**
[One motivating sentence to keep them going.]"""
        try:
            response = self.llm.generate(prompt, max_tokens=1000, system=SYSTEM_PROMPT)
            return {"success": True, "feedback": response}
        except Exception as e:
            return {"success": False, "error": str(e)}

    # ─────────────────────────────────────────────
    # 5. QUIZ GENERATOR
    # ─────────────────────────────────────────────
    def generate_quiz(
        self, topic: str, difficulty: str = "medium", num_questions: int = 5
    ) -> dict:
        prompt = f"""Generate {num_questions} multiple-choice quiz questions about "{topic}" at {difficulty} difficulty.

Return ONLY valid JSON in this exact format:
{{
  "topic": "{topic}",
  "difficulty": "{difficulty}",
  "questions": [
    {{
      "id": 1,
      "question": "Question text here?",
      "options": ["A) First option", "B) Second option", "C) Third option", "D) Fourth option"],
      "correct": "A",
      "explanation": "Brief explanation of why A is correct."
    }}
  ]
}}

Make questions genuinely educational. Vary the difficulty within the set. Return ONLY the JSON, no other text."""
        try:
            result = self.llm.generate_json(prompt, max_tokens=2000)
            return {"success": True, "quiz": result}
        except Exception as e:
            return {"success": False, "error": str(e)}

    # ─────────────────────────────────────────────
    # 6. SOLVE A PROBLEM (math / code / science)
    # ─────────────────────────────────────────────
    def solve_problem(self, problem: str, subject: str = "general") -> dict:
        prompt = f"""Solve this {subject} problem completely.

Problem: {problem}

Provide:
1. Your strategy / approach
2. Full step-by-step working
3. Final answer (clearly highlighted)
4. A quick tip for solving similar problems

If this is a coding problem, include complete, working, commented code."""
        try:
            response = self.llm.generate(prompt, max_tokens=1500, system=SYSTEM_PROMPT)
            return {"success": True, "solution": response}
        except Exception as e:
            return {"success": False, "error": str(e)}

    # ─────────────────────────────────────────────
    # LEGACY — kept for backward compatibility
    # ─────────────────────────────────────────────
    def answer_student_question(
        self, concept: str, question: str, context: str = None
    ) -> dict:
        messages = [{"role": "user", "content": question}]
        if context:
            messages[0]["content"] = f"Context: {context}\n\nQuestion: {question}"
        return self.chat_with_history(messages, subject=concept)

    # ─────────────────────────────────────────────
    # 7. FLASHCARD GENERATOR
    # ─────────────────────────────────────────────
    def generate_flashcards(self, content: str, topic: str = "") -> dict:
        """Generate Anki-style flashcards from any explanation or content."""
        prompt = f"""Generate exactly 6 concise flashcards for studying this content.

Topic: {topic or "General"}
Content: {content[:2500]}

Return ONLY valid JSON — no preamble, no commentary:
{{
  "topic": "{topic or 'General'}",
  "cards": [
    {{
      "id": 1,
      "front": "A clear, specific question or key term",
      "back": "The concise answer or definition (1-3 sentences max)",
      "hint": "A helpful memory aid or mnemonic"
    }}
  ]
}}

Make every card genuinely useful for exam revision. Return ONLY the JSON."""
        try:
            result = self.llm.generate_json(prompt, max_tokens=1500)
            return {"success": True, "flashcards": result}
        except Exception as e:
            return {"success": False, "error": str(e)}

    # ─────────────────────────────────────────────
    # 8. FEYNMAN TECHNIQUE EVALUATOR
    # ─────────────────────────────────────────────
    def evaluate_explanation(self, topic: str, student_explanation: str) -> dict:
        """
        Feynman Technique: student explains a concept in their own words,
        AI scores and corrects their understanding.
        """
        prompt = f"""A student is practising the Feynman Technique — explaining "{topic}" in their own words to test their understanding.

Student's explanation:
{student_explanation}

Evaluate their understanding and respond with:

**Score: X / 10**
[One sentence summary of their overall grasp]

**✅ What you got right:**
[Bullet list of correct points — be specific, acknowledge even small wins]

**🔍 Gaps & misconceptions:**
[Bullet list of what was missing, incomplete, or wrong — explain WHY]

**📖 Complete explanation:**
[A clear, accurate, student-friendly explanation of {topic} for comparison]

**💡 Remember:**
[One key insight or memory tip]

Be encouraging, honest, and educational."""
        try:
            response = self.llm.generate(prompt, max_tokens=1200, system=SYSTEM_PROMPT)
            return {"success": True, "evaluation": response}
        except Exception as e:
            return {"success": False, "error": str(e)}

    # ─────────────────────────────────────────────
    # 9. PRACTICE PROBLEM GENERATOR
    # ─────────────────────────────────────────────
    def generate_practice_problems(self, topic: str, difficulty: str = "medium", count: int = 3) -> dict:
        """Generate practice problems with worked solutions."""
        prompt = f"""Generate {count} practice problems on "{topic}" at {difficulty} difficulty.

Return ONLY valid JSON:
{{
  "topic": "{topic}",
  "problems": [
    {{
      "id": 1,
      "problem": "The problem statement",
      "hint": "A subtle hint without giving it away",
      "solution": "Full worked solution",
      "key_concept": "The main concept this tests"
    }}
  ]
}}

Make problems realistic and educational. Return ONLY JSON."""
        try:
            result = self.llm.generate_json(prompt, max_tokens=2000)
            return {"success": True, "problems": result}
        except Exception as e:
            return {"success": False, "error": str(e)}

    @staticmethod
    def get_tutor_availability() -> dict:
        return {
            "available": True,
            "response_time_seconds": 2,
            "status": "Ready to help!",
            "features": [
                "Chat & Q&A",
                "Concept Explanations",
                "Step-by-step Solutions",
                "Answer Feedback",
                "Quiz Generation",
                "Problem Solving",
                "Flashcard Generation",
                "Feynman Technique Evaluator",
                "Practice Problem Generator",
                "24/7 Availability",
            ],
        }
