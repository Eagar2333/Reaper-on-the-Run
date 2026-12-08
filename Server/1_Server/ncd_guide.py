import os
import json
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse, Response

# 创建一个新的API路由实例
router = APIRouter()

# 定义数据文件的基础路径
# 这会定位到与ncd_guide.py同级的ncd_guide_data文件夹
DATA_PATH = os.path.join(os.path.dirname(__file__), "ncd_guide_data")

# --- API Endpoints ---

@router.get("/materials/index", summary="获取学习资料目录")
async def get_materials_index():
    """
    读取并返回学习资料的索引文件 (materials_index.json)。
    """
    index_path = os.path.join(DATA_PATH, "materials_index.json")
    if not os.path.exists(index_path):
        raise HTTPException(status_code=404, detail="学习资料索引文件未找到")
    return FileResponse(index_path)

@router.get("/materials/{filename}", summary="获取单个学习资料内容")
async def get_material_content(filename: str):
    """
    根据文件名读取并返回对应的Markdown文件内容。
    为了安全，我们只允许字母、数字、下划线和连字符。
    """
    if not all(c.isalnum() or c in "-_" for c in filename):
        raise HTTPException(status_code=400, detail="无效的文件名")
    
    file_path = os.path.join(DATA_PATH, "materials", f"{filename}.md")
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail=f"学习资料 '{filename}.md' 未找到")
        
    # 直接返回Markdown文本内容
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    return Response(content=content, media_type="text/markdown")


@router.get("/exercises/index", summary="获取案例习题列表")
async def get_exercises_index():
    """
    读取并返回案例习题的索引文件 (exercises_index.json)。
    """
    index_path = os.path.join(DATA_PATH, "exercises_index.json")
    if not os.path.exists(index_path):
        raise HTTPException(status_code=404, detail="案例习题索引文件未找到")
    return FileResponse(index_path)

@router.get("/exercises/{filename}", summary="获取单个案例习题内容")
async def get_exercise_content(filename: str):
    """
    根据文件名读取并返回对应的JSON习题文件。
    """
    if not all(c.isalnum() or c in "-_" for c in filename):
        raise HTTPException(status_code=400, detail="无效的文件名")
        
    file_path = os.path.join(DATA_PATH, "exercises", f"{filename}.json")
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail=f"案例习题 '{filename}.json' 未找到")
    return FileResponse(file_path)