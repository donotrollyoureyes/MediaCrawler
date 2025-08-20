# 声明：本代码仅供学习和研究目的使用。使用者应遵守以下原则：  
# 1. 不得用于任何商业用途。  
# 2. 使用时应遵守目标平台的使用条款和robots.txt规则。  
# 3. 不得进行大规模爬取或对平台造成运营干扰。  
# 4. 应合理控制请求频率，避免给目标平台带来不必要的负担。   
# 5. 不得用于任何非法或不当的用途。
#   
# 详细许可条款请参阅项目根目录下的LICENSE文件。  
# 使用本代码即表示您同意遵守上述原则和LICENSE中的所有条款。  


import argparse
import logging
from typing import List

from .crawler_util import *
from .slider_util import *
from .time_util import *


def init_loging_config():
    level = logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s %(name)s %(levelname)s (%(filename)s:%(lineno)d) - %(message)s",
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    _logger = logging.getLogger("MediaCrawler")
    _logger.setLevel(level)
    return _logger


logger = init_loging_config()

def str2bool(v):
    if isinstance(v, bool):
        return v
    if v.lower() in ('yes', 'true', 't', 'y', '1'):
        return True
    elif v.lower() in ('no', 'false', 'f', 'n', '0'):
        return False
    else:
        raise argparse.ArgumentTypeError('Boolean value expected.')

def parse_keywords(keywords_config: str) -> List[str]:
    """
    统一解析关键词配置，实现统一的搜索逻辑：
    - 逗号(,)分隔：表示"或"关系，分别搜索每个关键词
    - 空格分隔：表示"与"关系，作为一个整体关键词搜索
    
    Args:
        keywords_config: 关键词配置字符串
        
    Returns:
        List[str]: 解析后的关键词列表
        
    Examples:
        "关键词1,关键词2,关键词3" -> ["关键词1", "关键词2", "关键词3"] (OR关系)
        "关键词1 关键词2" -> ["关键词1 关键词2"] (AND关系)
        "关键词1,关键词2 关键词3" -> ["关键词1", "关键词2 关键词3"] (混合关系)
    """
    if not keywords_config or not keywords_config.strip():
        return []
    
    # 按逗号分割，每个部分可能包含空格分隔的多个词（AND关系）
    keyword_groups = [keyword.strip() for keyword in keywords_config.split(",") if keyword.strip()]
    
    return keyword_groups


def parse_and_keywords(keyword_str: str) -> List[str]:
    """
    解析AND关系的关键词（空格分隔）
    
    Args:
        keyword_str: 关键词字符串，空格分隔表示AND关系
        
    Returns:
        List[str]: 解析后的关键词列表
        
    Examples:
        "关键词1 关键词2" -> ["关键词1", "关键词2"]
        "word1 word2 word3" -> ["word1", "word2", "word3"]
    """
    if not keyword_str or not keyword_str.strip():
        return []
    
    # 按空格分割，去除空字符串
    keywords = [keyword.strip() for keyword in keyword_str.split() if keyword.strip()]
    
    return keywords


def filter_by_content_keywords(items: List[dict], current_keyword: str) -> List[dict]:
    """
    根据关键词对内容进行二次筛选
    
    当搜索关键词包含空格时，表示AND关系，需要检查标题和描述是否同时包含所有关键词
    
    Args:
        items: 待筛选的内容列表
        current_keyword: 当前搜索关键词
        
    Returns:
        List[dict]: 筛选后的内容列表
    """
    # 解析AND关系的关键词
    and_keywords = parse_and_keywords(current_keyword)
    
    # 如果只有一个关键词，不需要进一步筛选
    if len(and_keywords) <= 1:
        return items
    
    logger.info(f"[filter_by_content_keywords] 开始进行内容关键词筛选，需要同时包含关键词: {and_keywords}")
    
    filtered_items = []
    for item in items:
        # 处理既有字典又有对象的情况
        if hasattr(item, 'dict'):
            item_dict = item.dict()
        else:
            item_dict = item
        
        # 获取标题和描述内容
        title = ""
        desc = ""
        
        # B站数据结构：标题和描述在View字段下
        if 'View' in item_dict:
            view_info = item_dict.get('View', {})
            title = str(view_info.get('title', ''))
            desc = str(view_info.get('desc', ''))
        # 快手数据结构：标题在photo.caption字段下
        elif 'photo' in item_dict:
            photo_info = item_dict.get('photo', {})
            title = str(photo_info.get('caption', ''))
            desc = str(photo_info.get('caption', ''))  # 快手的caption既是标题也是描述
        # 抖音数据结构：描述在aweme_info.desc字段下
        elif 'aweme_id' in item_dict:
            title = str(item_dict.get('aweme_info', {}).get('desc', ''))
            desc = str(item_dict.get('aweme_info', {}).get('desc', ''))
        # 小红书数据结构
        elif 'note_title' in item_dict:
            title = str(item_dict.get('note_title', ''))
            desc = str(item_dict.get('note_desc', ''))
        # 微博数据结构：文本在text字段
        elif 'text' in item_dict:
            title = str(item_dict.get('text', ''))
            desc = str(item_dict.get('text', ''))  # 微博的text既是标题也是内容
        # 贴吧数据结构
        elif 'content' in item_dict:
            title = str(item_dict.get('content', ''))
            desc = str(item_dict.get('content', ''))
        # 知乎数据结构
        elif hasattr(item, 'title') and hasattr(item, 'desc'):
            title = str(getattr(item, 'title', ''))
            desc = str(getattr(item, 'desc', ''))
        # 通用字段匹配（兜底方案）
        else:
            # 尝试获取标题
            if 'title' in item_dict:
                title = str(item_dict.get('title', ''))
            elif 'video_title' in item_dict:
                title = str(item_dict.get('video_title', ''))
            
            # 尝试获取描述
            if 'desc' in item_dict:
                desc = str(item_dict.get('desc', ''))
            elif 'description' in item_dict:
                desc = str(item_dict.get('description', ''))
            elif 'video_desc' in item_dict:
                desc = str(item_dict.get('video_desc', ''))
        
        # 合并标题和描述
        combined_content = (title + " " + desc).lower()
        
        # 检查是否同时包含所有关键词
        contains_all_keywords = all(
            keyword.lower() in combined_content 
            for keyword in and_keywords
        )
        
        if contains_all_keywords:
            filtered_items.append(item)
    
    logger.info(f"[filter_by_content_keywords] 内容关键词筛选完成，筛选前: {len(items)}, 筛选后: {len(filtered_items)}")
    
    return filtered_items
