"""AWS Bedrock client wrapper for Claude models."""

import os
import json
import logging
import boto3
from botocore.config import Config
from typing import Optional

from ..core.interfaces import ILLMClient
from ..core.exceptions import LLMClientError
from ..config import LLMConfig

logger = logging.getLogger(__name__)


class BedrockClient(ILLMClient):
    """AWS Bedrock client for Claude models."""

    def __init__(self, config: LLMConfig):
        """
        Initialize the Bedrock client.

        Args:
            config: LLM configuration with region, model_id, api_key (bearer token), etc.
        """
        self._config = config
        self._client = self._create_client()

    def _create_client(self):
        """Create the boto3 Bedrock runtime client."""
        try:
            # Configure Bedrock client with production timeouts
            bedrock_config = Config(
                read_timeout=120,  # 2 minutes for model inference
                connect_timeout=60,  # 1 minute for connection
                retries={
                    'max_attempts': 3,
                    'mode': 'adaptive'
                }
            )

            # If api_key is provided, use it as bearer token
            if self._config.api_key:
                os.environ['AWS_BEARER_TOKEN_BEDROCK'] = self._config.api_key
                logger.info("Using AWS Bedrock bearer token authentication")

            return boto3.client(
                "bedrock-runtime",
                region_name=self._config.region,
                config=bedrock_config
            )
        except Exception as e:
            logger.error(f"Failed to create Bedrock client: {e}")
            raise LLMClientError(f"Failed to initialize Bedrock client: {e}") from e
    
    def invoke(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """
        Invoke Claude model via Bedrock.
        
        Args:
            prompt: User prompt.
            system_prompt: Optional system prompt.
            
        Returns:
            Model response as string.
        """
        try:
            messages = [{"role": "user", "content": prompt}]
            
            request_body = {
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": self._config.max_tokens,
                "temperature": self._config.temperature,
                "messages": messages
            }
            
            if system_prompt:
                request_body["system"] = system_prompt
            
            logger.debug(f"Invoking Bedrock model: {self._config.model_id}")
            
            response = self._client.invoke_model(
                modelId=self._config.model_id,
                body=json.dumps(request_body),
                contentType="application/json",
                accept="application/json"
            )
            
            response_body = json.loads(response["body"].read())
            
            # Extract text from Claude response
            if "content" in response_body and len(response_body["content"]) > 0:
                return response_body["content"][0]["text"]
            
            raise LLMClientError("Empty response from Bedrock")
            
        except self._client.exceptions.ClientError as e:
            logger.error(f"Bedrock API error: {e}")
            raise LLMClientError(f"Bedrock API error: {e}") from e
        except Exception as e:
            logger.error(f"Failed to invoke Bedrock model: {e}")
            raise LLMClientError(f"Failed to invoke model: {e}") from e

