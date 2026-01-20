"""Abstract interfaces for dependency inversion."""

from abc import ABC, abstractmethod
from typing import Dict, List, Any


class ILLMClient(ABC):
    """Interface for LLM client."""
    
    @abstractmethod
    def invoke(self, prompt: str, system_prompt: str = None) -> str:
        """
        Invoke the LLM with a prompt.
        
        Args:
            prompt: User prompt.
            system_prompt: Optional system prompt.
            
        Returns:
            LLM response as string.
        """
        pass


class IPromptBuilder(ABC):
    """Interface for building prompts."""
    
    @abstractmethod
    def build_correlation_prompt(self, alerts: List[Dict[str, Any]]) -> str:
        """
        Build a prompt for alert correlation.
        
        Args:
            alerts: List of alert dictionaries.
            
        Returns:
            Formatted prompt string.
        """
        pass
    
    @abstractmethod
    def get_system_prompt(self) -> str:
        """Get the system prompt for correlation."""
        pass


class IResponseParser(ABC):
    """Interface for parsing LLM responses."""
    
    @abstractmethod
    def parse_correlation_response(self, response: str) -> Dict[str, Any]:
        """
        Parse LLM correlation response into structured data.
        
        Args:
            response: Raw LLM response string.
            
        Returns:
            Parsed response as dictionary.
        """
        pass


class ICorrelator(ABC):
    """Interface for alert correlation."""
    
    @abstractmethod
    def correlate(self, alerts: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Correlate and group alerts.
        
        Args:
            alerts: List of raw alert payloads.
            
        Returns:
            Correlation result with groups.
        """
        pass

