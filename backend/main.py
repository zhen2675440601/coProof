from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import Optional
import os
import tempfile
from models import (
    TextAnalysisRequest, FileAnalysisRequest, AnalysisResponse,
    AnalysisResult, InputMethod, ModelConfig, ModelProvider
)
from analysis_service import AnalysisService
from text_processor import TextProcessor, FileProcessor
from storage import storage
from config import settings

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    debug=settings.debug
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

analysis_service = AnalysisService()
text_processor = TextProcessor()
file_processor = FileProcessor()


@app.get("/")
async def root():
    return {
        "app": settings.app_name,
        "version": settings.app_version,
        "status": "running"
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


@app.post("/api/analyze/text", response_model=AnalysisResponse)
async def analyze_text(request: TextAnalysisRequest):
    try:
        if not request.text:
            raise HTTPException(status_code=400, detail="Text content is required")
        
        # 调试信息：打印model_config的类型和内容
        print(f"DEBUG: model_config type = {type(request.model)}")
        print(f"DEBUG: model_config = {request.model}")
        if hasattr(request.model, 'provider'):
            print(f"DEBUG: provider = {request.model.provider}")
        
        # 如果请求中没有提供api_key，尝试从环境变量/配置中获取
        if not request.model.api_key:
            if request.model.provider == ModelProvider.OPENAI:
                request.model.api_key = settings.openai_api_key
                if not request.model.base_url:
                    request.model.base_url = settings.openai_base_url
            elif request.model.provider == ModelProvider.ANTHROPIC:
                request.model.api_key = settings.anthropic_api_key
            elif request.model.provider == ModelProvider.ZHIPUAI:
                request.model.api_key = settings.zhipuai_api_key
            elif request.model.provider == ModelProvider.DASHSCOPE:
                request.model.api_key = settings.dashscope_api_key
            elif request.model.provider == ModelProvider.QIANFAN:
                # 百度千帆比较特殊，需要access_key和secret_key
                # 这里我们假设api_key可能包含access_key，base_url可能包含secret_key
                # 或者我们需要修改ModelConfig结构来支持更多字段
                # 暂时简单处理，如果未提供，尝试从配置获取
                pass

        cleaned_text = text_processor.clean_text(request.text)
        pages_data = text_processor.paginate_text(cleaned_text, settings.page_size)
        
        pages = []
        for page_data in pages_data:
            page_analysis = await analysis_service.analyze_page(
                page_data["content"],
                page_data["page_number"],
                request.model  # 这里传递的是ModelConfig对象，不是字典
            )
            pages.append(page_analysis)
        
        error_statistics = analysis_service.calculate_statistics(pages)
        suggestions = analysis_service.generate_suggestions(pages)
        
        result = AnalysisResult(
            total_pages=len(pages),
            pages=pages,
            error_statistics=error_statistics,
            suggestions=suggestions
        )
        
        analysis_id = storage.save_analysis(request, result)
        
        return AnalysisResponse(
            success=True,
            message="Analysis completed successfully",
            data=result
        )
    
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/analyze/file", response_model=AnalysisResponse)
async def analyze_file(
    file: UploadFile = File(...),
    model_provider: str = "ollama",
    model_name: str = "qwen2.5",
    api_key: Optional[str] = None,
    base_url: Optional[str] = None
):
    try:
        file_extension = file.filename.split('.')[-1].lower()
        
        if file_extension not in ['pdf', 'docx', 'md']:
            raise HTTPException(
                status_code=400,
                detail="Unsupported file format. Please upload PDF, Word, or Markdown file."
            )
        
        with tempfile.NamedTemporaryFile(delete=False, suffix=f".{file_extension}") as temp_file:
            content = await file.read()
            temp_file.write(content)
            temp_file_path = temp_file.name
        
        try:
            text = file_processor.process_file(temp_file_path, file_extension)
            cleaned_text = text_processor.clean_text(text)
            pages_data = text_processor.paginate_text(cleaned_text, settings.page_size)
            
            model_config = ModelConfig(
                provider=ModelProvider(model_provider),
                model_name=model_name,
                api_key=api_key,
                base_url=base_url
            )
            
            pages = []
            for page_data in pages_data:
                page_analysis = await analysis_service.analyze_page(
                    page_data["content"],
                    page_data["page_number"],
                    model_config
                )
                pages.append(page_analysis)
            
            error_statistics = analysis_service.calculate_statistics(pages)
            suggestions = analysis_service.generate_suggestions(pages)
            
            result = AnalysisResult(
                total_pages=len(pages),
                pages=pages,
                error_statistics=error_statistics,
                suggestions=suggestions
            )
            
            return AnalysisResponse(
                success=True,
                message=f"File analyzed successfully. Total characters: {len(cleaned_text)}",
                data=result
            )
        
        finally:
            os.unlink(temp_file_path)
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/analysis/{analysis_id}")
async def get_analysis(analysis_id: str):
    analysis = storage.get_analysis(analysis_id)
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
    return analysis


@app.get("/api/analyses")
async def list_analyses(limit: int = 10, offset: int = 0):
    analyses = storage.list_analyses(limit, offset)
    return {"analyses": analyses}


@app.delete("/api/analysis/{analysis_id}")
async def delete_analysis(analysis_id: str):
    success = storage.delete_analysis(analysis_id)
    if not success:
        raise HTTPException(status_code=404, detail="Analysis not found")
    return {"message": "Analysis deleted successfully"}


@app.get("/api/models/providers")
async def get_providers():
    providers = [
        {"value": "openai", "label": "OpenAI", "requires_api_key": True},
        {"value": "anthropic", "label": "Anthropic (Claude)", "requires_api_key": True},
        {"value": "zhipuai", "label": "智谱AI (GLM)", "requires_api_key": True},
        {"value": "qianfan", "label": "百度千帆", "requires_api_key": True},
        {"value": "dashscope", "label": "阿里云通义千问", "requires_api_key": True},
        {"value": "ollama", "label": "Ollama (本地)", "requires_api_key": False}
    ]
    return {"providers": providers}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="localhost", port=8000)



