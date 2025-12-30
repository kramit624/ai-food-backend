import os
from groq import Groq
from typing import List, Dict, Optional
from dotenv import load_dotenv

load_dotenv()

class GroqClient:
    def __init__(self):
        self.api_key = os.getenv("GROQ_API_KEY")
        if not self.api_key:
            raise ValueError("GROQ_API_KEY not found in environment variables")
        
        self.client = Groq(api_key=self.api_key)
        self.model = "llama-3.3-70b-versatile"
    
    def chat_completion(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 2000,
        stream: bool = False
    ) -> str:
        """
        Send chat completion request to Groq API
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            temperature: Creativity (0-2)
            max_tokens: Max response length
            stream: Whether to stream response
        
        Returns:
            Generated text response
        """
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                stream=stream
            )
            
            if stream:
                
                full_response = ""
                for chunk in response:
                    if chunk.choices[0].delta.content:
                        full_response += chunk.choices[0].delta.content
                return full_response
            else:
                return response.choices[0].message.content
                
        except Exception as e:
            raise Exception(f"Groq API error: {str(e)}")
    
    def analyze_ingredients(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.5
    ) -> str:
        """
        Specialized method for ingredient analysis
        Uses lower temperature for more factual responses
        """
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        return self.chat_completion(
            messages=messages,
            temperature=temperature,
            max_tokens=2500
        )
    
    def detect_intent(
        self,
        user_input: str,
        conversation_history: Optional[List[Dict]] = None
    ) -> Dict:
        """
        Detect user's health concerns and intent from their input
        """
        from services.llm.prompt_templates import INTENT_DETECTION_PROMPT
        
        messages = []
        
        if conversation_history:
            messages.extend(conversation_history)
        
        messages.extend([
            {"role": "system", "content": INTENT_DETECTION_PROMPT},
            {"role": "user", "content": user_input}
        ])
        
        response = self.chat_completion(messages, temperature=0.3)
        
        # Parse response to extract intent
        return {"raw_response": response}
    
    def set_model(self, model_name: str):
        """
        Change the model being used
        Available: llama-3.3-70b-versatile, mixtral-8x7b-32768, etc.
        """
        self.model = model_name


groq_client = GroqClient()