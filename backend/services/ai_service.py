from abc import ABC, abstractmethod
from typing import List, Dict, Any

class BaseAIProvider(ABC):
    """Abstract base class for all AI model providers."""

    @abstractmethod
    def generate_response(self, messages: List[Dict[str, str]], system_prompt: str = "") -> Dict[str, Any]:
        """
        Generate response from the AI provider.

        Args:
            messages: List of message dictionaries [{'role': 'user', 'content': '...'}, ...]
            system_prompt: System instructions for the model.

        Returns:
            Dict containing 'content', 'tokens', 'provider', and status information.
        """
        pass

class AIService:
    """Factory service for selecting and invoking the configured AI provider."""

    _providers = {}

    @classmethod
    def register_provider(cls, name: str, provider_class):
        """Register a provider class."""
        cls._providers[name.lower()] = provider_class

    @classmethod
    def get_provider(cls, provider_name: str, **kwargs) -> BaseAIProvider:
        """Instantiate and return requested provider or fallback to mock provider."""
        provider_key = provider_name.lower()
        if provider_key in cls._providers:
            return cls._providers[provider_key](**kwargs)
        
        # Fallback to mock provider if provider is unknown
        from backend.services.mock_provider import MockProvider
        return MockProvider(**kwargs)
