"""Provider boundary. Cloud is deliberately unconfigured; no silent fallback."""
from typing import Protocol
from . import local_ai

class AIProvider(Protocol):
    def status(self): ...
    def assist(self,text,task='summary'): ...

class OllamaLocal:
    def status(self):return local_ai.status()
    def assist(self,text,task='summary'):return local_ai.assist(text,task)

class CloudModel:
    def status(self):return 'UNCONFIGURED: human setup and data policy required'
    def assist(self,text,task='summary'):raise ValueError('Cloud provider disabled; no credentials or transmission')

def provider(name='local') -> AIProvider:
    if name=='local':return OllamaLocal()
    if name in ('cloud','openai_future','ollama_cloud_future'):return CloudModel()
    raise ValueError('Unknown provider')
