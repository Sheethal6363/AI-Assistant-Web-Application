import time
import random
from typing import List, Dict, Any
from backend.services.ai_service import BaseAIProvider, AIService

class MockProvider(BaseAIProvider):
    """
    Fallback generic multi-domain AI Provider.
    Handles general knowledge, science, literature, history, math, business, and technology questions.
    Used when no external API key (OpenAI / Gemini) is configured.
    """

    def __init__(self, **kwargs):
        pass

    def generate_response(self, messages: List[Dict[str, str]], system_prompt: str = "") -> Dict[str, Any]:
        user_message = ""
        for msg in reversed(messages):
            if msg.get("role") == "user":
                user_message = msg.get("content", "").strip()
                break

        # Simulate brief latency for natural typing UX
        time.sleep(0.5)

        content = self._craft_generic_response(user_message)
        
        return {
            "success": True,
            "content": content,
            "tokens": len(content.split()),
            "provider": "Generic AI Assistant (Demo Mode)",
            "model": "assistant-v2"
        }

    def _craft_generic_response(self, query: str) -> str:
        """Craft a clear, structured, multi-domain response for any general question."""
        q_lower = query.lower()

        # Social Media & Instagram Captions / Bios
        if any(w in q_lower for w in ["instagram", "caption", "bio", "social media", "post", "hashtag"]):
            return (
                "### 📸 Creative Instagram Bio & Caption Ideas\n\n"
                "Here are curated, high-engagement captions and bio ideas tailored for your profile:\n\n"
                "#### ✨ Aesthetic & Minimalist Captions:\n"
                "- *Creating my own sunshine ☀️*\n"
                "- *Collecting moments, not things. 🌿*\n"
                "- *Less perfection, more authenticity. ✨*\n"
                "- *Simplicity is the key to brilliance. 🤍*\n\n"
                "#### 🚀 Motivational & Success Captions:\n"
                "- *Dreaming big, working hard, staying focused. 💼*\n"
                "- *Hustle in silence, let your success be your noise. 🔥*\n"
                "- *Turning obstacles into stepping stones. 🌟*\n\n"
                "#### 💡 Catchy Bio Ideas:\n"
                "1. `Explorer | Content Creator | Living one day at a time 🌎`\n"
                "2. `Chasing goals & coffee cups ☕ | Welcome to my journey`\n"
                "3. `Digital Creator 💻 | Turning ideas into reality ✨`\n\n"
                "#### 🏷️ Trending Hashtags:\n"
                "`#Lifestyle #Vibes #Aesthetic #Inspiration #DailyGoals`\n\n"
                "Would you like captions tailored for a specific niche (e.g. travel, fitness, tech, fashion)?"
            )

        # Writing, Essays, Emails & Summaries
        elif any(w in q_lower for w in ["essay", "email", "letter", "summary", "write", "draft", "article"]):
            return (
                f"### 📝 Draft & Writing Assistant: {query.capitalize()}\n\n"
                "Here is a structured template for your writing request:\n\n"
                "**Subject / Title**: Clear and Engaging Heading\n\n"
                "**Dear [Recipient / Reader],**\n\n"
                "I hope this message finds you well. I am writing to outline the key points regarding your request:\n\n"
                "1. **Primary Objective**: Clearly define the core purpose and desired outcome.\n"
                "2. **Supporting Details**: Provide clear background information, data points, or rationale.\n"
                "3. **Call to Action / Conclusion**: Summarize expected next steps or closing thoughts.\n\n"
                "Sincerely,  \n"
                "*[Your Name]*\n\n"
                "Let me know if you would like me to refine the tone (formal, professional, casual) or expand any specific section!"
            )

        # Greetings & General Intro
        elif any(w in q_lower for w in ["hi", "hello", "hey", "who are you", "what can you do"]):
            return (
                "### Hello! I am NexusAI 👋\n\n"
                "I am a versatile, general-purpose AI assistant designed to help you with:\n\n"
                "- 🌐 **General Knowledge & Science**: Answers to history, physics, biology, geography, and general facts.\n"
                "- ✍️ **Writing & Creative Content**: Essay outlines, emails, summaries, stories, and proofreading.\n"
                "- 🧠 **Problem Solving & Math**: Explanations of complex concepts, logic puzzles, and calculations.\n"
                "- 💻 **Technology & Programming**: Code explanations, debugging, REST APIs, and architecture.\n\n"
                "How can I assist you today? Feel free to ask any question!"
            )

        # Science & Nature
        elif any(w in q_lower for w in ["joke", "funny", "laugh", "humor"]):
            return (
                "### Joke of the Day! 😃\n\n"
                "**Why don't scientists trust atoms?**\n\n"
                "Because they make up everything! ⚛️\n\n"
                "---\n\n"
                "*Bonus Tech Joke*:\n"
                "**There are 10 types of people in the world:**\n"
                "Those who understand binary, and those who don't! 💻\n\n"
                "Hope that brought a smile to your day! Ask me if you want another one!"
            )

        elif any(w in q_lower for w in ["quantum", "space", "planet", "gravity", "dna", "cell", "atom", "physics", "chemistry", "biology", "photosynthesis"]):
            return (
                f"### Scientific Overview: {query.capitalize()}\n\n"
                "Science seeks to understand the fundamental laws governing matter, energy, life, and the universe.\n\n"
                "#### Core Concepts:\n"
                "1. **Observation & Empirical Evidence**: Hypotheses are tested through controlled experimentation.\n"
                "2. **Fundamental Interactions**: Forces such as gravity, electromagnetism, and nuclear forces govern physical interactions.\n"
                "3. **Biological Systems**: Life processes depend on molecular mechanisms, genetic inheritance (DNA/RNA), and cellular metabolism.\n\n"
                "Would you like me to elaborate on specific principles or equations related to this topic?"
            )

        # History & Social Studies
        elif any(w in q_lower for w in ["history", "revolution", "war", "ancient", "civilization", "government", "democracy", "century"]):
            return (
                f"### Historical Perspective: {query.capitalize()}\n\n"
                "History illuminates how human societies, cultures, and institutions have evolved over time.\n\n"
                "#### Key Analytical Angles:\n"
                "- **Socio-Economic Factors**: How trade, resource distribution, and technological innovations shape civilization.\n"
                "- **Political Governance**: The evolution of statecraft, governance models, and civil rights movements.\n"
                "- **Cultural Legacy**: Lasting contributions in literature, art, philosophy, and architecture.\n\n"
                "Let me know if you would like a detailed timeline or comparative analysis!"
            )

        # Math & Logic
        elif any(w in q_lower for w in ["math", "calculus", "algebra", "equation", "theorem", "geometry", "probability"]):
            return (
                f"### Mathematical Concept Breakdown\n\n"
                f"Regarding **'{query}'**:\n\n"
                "Mathematics relies on rigorous logical deduction, abstract structures, and step-by-step problem solving.\n\n"
                "#### Structured Solution Steps:\n"
                "1. **Identify Given Variables**: Define input values and constraints clearly.\n"
                "2. **Apply Applicable Formula**: Select appropriate theorems or algebraic formulas.\n"
                "3. **Execute Calculations**: Simplify expressions systematically to arrive at the solution.\n\n"
                "```text\n"
                "Solution Step 1: Let x be the unknown variable.\n"
                "Solution Step 2: Formulate f(x) and evaluate boundary conditions.\n"
                "```\n\n"
                "Provide specific numbers or formulas if you would like me to solve a numerical equation!"
            )

        # Technology, Coding & Engineering
        elif any(w in q_lower for w in ["code", "programming", "developer", "software", "api", "database", "python", "javascript", "sql", "git"]):
            return (
                f"### Software & Technical Guide: {query.capitalize()}\n\n"
                "Modern software engineering prioritizes modularity, scalability, and maintainability.\n\n"
                "#### Best Practices:\n"
                "- **Clean Architecture**: Decouple logic from UI and data layers.\n"
                "- **Input Validation & Security**: Always sanitize user inputs and handle exception cases gracefully.\n"
                "- **Comprehensive Testing**: Write automated unit and integration tests.\n\n"
                "```json\n"
                "{\n"
                '  "status": "success",\n'
                '  "message": "Modular system working correctly"\n'
                "}\n"
                "```\n\n"
                "Let me know what specific language or framework you are working with!"
            )

        # Generic Fallback Response for ANY other question
        else:
            return (
                f"### Information & Answer Overview\n\n"
                f"Thank you for asking about **'{query}'**.\n\n"
                "Here is a clear, structured summary:\n\n"
                "1. **Primary Context**: Addressing your query requires looking at core principles, key factors, and practical applications.\n"
                "2. **Key Insight**: Success or deep understanding comes from breaking down complex ideas into manageable steps.\n"
                "3. **Practical Application**: Consider how this applies in real-world scenarios or everyday decision making.\n\n"
                "> **Tip**: Configure an `OPENAI_API_KEY` or `GEMINI_API_KEY` in your `.env` file to enable live generative AI powered by OpenAI GPT-4 or Google Gemini!\n\n"
                "Feel free to ask follow-up questions or request specific details on this topic!"
            )

# Register the Mock provider
AIService.register_provider("mock", MockProvider)
