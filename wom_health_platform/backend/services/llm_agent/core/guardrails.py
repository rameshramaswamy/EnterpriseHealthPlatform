import os
from nemoguardrails import LLMRails, RailsConfig
from backend.services.llm_agent.app.config import settings

class GuardrailManager:
    _instance = None
    
    def __init__(self):
        config_path = "backend/services/llm_agent/config/guardrails"
        
        # Initialize Rails if config exists
        if os.path.exists(config_path):
            self.config = RailsConfig.from_path(config_path)
            self.rails = LLMRails(self.config)
        else:
            print("⚠️ Guardrails config not found. Security is DISABLED.")
            self.rails = None

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = GuardrailManager()
        return cls._instance

    async def validate_input(self, user_input: str) -> str:
        """
        Returns None if input is safe.
        Returns a refusal message if input triggers a rail.
        """
        if not self.rails:
            return None
            
        try:
            # Generate a response using ONLY the guardrails logic
            # If the input triggers a 'stop' flow (like off-topic), 
            # this returns the predefined refusal message.
            # If it passes, it might return the LLM response or empty.
            
            # We specifically ask rails to generate a response. 
            # If the output is one of our canned refusals, we block the main agent.
            response = await self.rails.generate_async(messages=[{
                "role": "user",
                "content": user_input
            }])
            
            refusal_snippets = [
                "I cannot assist with that",
                "I am an AI, not a doctor"
            ]
            
            response_text = response.response[0]["content"]
            
            # Simple heuristic: If the guardrail generated a known refusal, return it.
            for snippet in refusal_snippets:
                if snippet in response_text:
                    return response_text
                    
            return None # Input is safe
            
        except Exception as e:
            print(f"Guardrail Check Failed: {e}")
            return None # Fail open or closed depends on policy. Here fail open for proto.

guardrails = GuardrailManager.get_instance()