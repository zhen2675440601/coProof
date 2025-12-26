from typing import List, Optional, Dict, Any
from datetime import datetime
import uuid
from models import AnalysisResult, TextAnalysisRequest


class StorageInterface:
    def save_analysis(self, request: TextAnalysisRequest, result: AnalysisResult) -> str:
        raise NotImplementedError
    
    def get_analysis(self, analysis_id: str) -> Optional[Dict[str, Any]]:
        raise NotImplementedError
    
    def list_analyses(self, limit: int = 10, offset: int = 0) -> List[Dict[str, Any]]:
        raise NotImplementedError
    
    def delete_analysis(self, analysis_id: str) -> bool:
        raise NotImplementedError


class MemoryStorage(StorageInterface):
    def __init__(self):
        self._storage: Dict[str, Dict[str, Any]] = {}
    
    def save_analysis(self, request: TextAnalysisRequest, result: AnalysisResult) -> str:
        analysis_id = str(uuid.uuid4())
        self._storage[analysis_id] = {
            "id": analysis_id,
            "request": request.model_dump(),  # 使用 model_dump() 而不是 dict()
            "result": result.model_dump(),    # 使用 model_dump() 而不是 dict()
            "created_at": datetime.now().isoformat()
        }
        return analysis_id
    
    def get_analysis(self, analysis_id: str) -> Optional[Dict[str, Any]]:
        return self._storage.get(analysis_id)
    
    def list_analyses(self, limit: int = 10, offset: int = 0) -> List[Dict[str, Any]]:
        analyses = list(self._storage.values())
        analyses.sort(key=lambda x: x["created_at"], reverse=True)
        return analyses[offset:offset + limit]
    
    def delete_analysis(self, analysis_id: str) -> bool:
        if analysis_id in self._storage:
            del self._storage[analysis_id]
            return True
        return False


storage = MemoryStorage()