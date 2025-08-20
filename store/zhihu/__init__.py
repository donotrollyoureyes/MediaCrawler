# 声明：本代码仅供学习和研究目的使用。使用者应遵守以下原则：  
# 1. 不得用于任何商业用途。  
# 2. 使用时应遵守目标平台的使用条款和robots.txt规则。  
# 3. 不得进行大规模爬取或对平台造成运营干扰。  
# 4. 应合理控制请求频率，避免给目标平台带来不必要的负担。   
# 5. 不得用于任何非法或不当的用途。
#   
# 详细许可条款请参阅项目根目录下的LICENSE文件。  
# 使用本代码即表示您同意遵守上述原则和LICENSE中的所有条款。  


# -*- coding: utf-8 -*-
from typing import List
from ..time_proc import bjtime

import config
from base.base_crawler import AbstractStore
from model.m_zhihu import ZhihuComment, ZhihuContent, ZhihuCreator
from store.zhihu.zhihu_store_impl import (ZhihuCsvStoreImplement,
                                          ZhihuDbStoreImplement,
                                          ZhihuJsonStoreImplement)
from tools import utils
from var import source_keyword_var


def convert_to_bilingual_headers(data_dict: dict, header_mapping: dict) -> dict:
    """
    将字典的键从英文转换为中英文双语表头
    Args:
        data_dict: 原始数据字典
        header_mapping: 字段映射字典
    
    Returns:
        转换后的字典
    """
    converted_dict = {}
    for key, value in data_dict.items():
        bilingual_key = header_mapping.get(key, key)
        converted_dict[bilingual_key] = value
    return converted_dict


# 知乎内容字段映射
ZHIHU_CONTENT_HEADERS = {
    "content_id": "content_id(内容ID)",
    "content_type": "content_type(内容类型)",
    "content_text": "content_text(内容文本)",
    "content_url": "content_url(内容链接)",
    "question_id": "question_id(问题ID)",
    "title": "title(标题)",
    "desc": "desc(描述)",
    "created_time": "created_time(创建时间)",
    "updated_time": "updated_time(更新时间)",
    "voteup_count": "voteup_count(赞同数)",
    "comment_count": "comment_count(评论数)",
    "source_keyword": "source_keyword(搜索关键词)",
    "user_id": "user_id(用户ID)",
    "user_link": "user_link(用户主页)",
    "user_nickname": "user_nickname(用户昵称)",
    "user_avatar": "user_avatar(用户头像)",
    "user_url_token": "user_url_token(用户令牌)",
    "last_modify_ts": "last_modify_ts(最后修改时间)"
}

# 知乎评论字段映射
ZHIHU_COMMENT_HEADERS = {
    "comment_id": "comment_id(评论ID)",
    "parent_comment_id": "parent_comment_id(父评论ID)",
    "content": "content(评论内容)",
    "publish_time": "publish_time(发布时间)",
    "ip_location": "ip_location(IP地址)",
    "sub_comment_count": "sub_comment_count(子评论数)",
    "like_count": "like_count(点赞数)",
    "dislike_count": "dislike_count(踩数)",
    "content_id": "content_id(内容ID)",
    "content_type": "content_type(内容类型)",
    "user_id": "user_id(用户ID)",
    "user_link": "user_link(用户主页)",
    "user_nickname": "user_nickname(用户昵称)",
    "user_avatar": "user_avatar(用户头像)",
    "last_modify_ts": "last_modify_ts(最后修改时间)"
}

# 知乎创作者字段映射
ZHIHU_CREATOR_HEADERS = {
    "user_id": "user_id(用户ID)",
    "user_link": "user_link(用户主页)",
    "user_nickname": "user_nickname(用户昵称)",
    "user_avatar": "user_avatar(用户头像)",
    "url_token": "url_token(用户令牌)",
    "gender": "gender(性别)",
    "ip_location": "ip_location(IP地址)",
    "follows": "follows(关注数)",
    "fans": "fans(粉丝数)",
    "anwser_count": "anwser_count(回答数)",
    "video_count": "video_count(视频数)",
    "question_count": "question_count(提问数)",
    "article_count": "article_count(文章数)",
    "column_count": "column_count(专栏数)",
    "get_voteup_count": "get_voteup_count(获赞数)",
    "last_modify_ts": "last_modify_ts(最后修改时间)"
}


class ZhihuStoreFactory:
    STORES = {
        "csv": ZhihuCsvStoreImplement,
        "db": ZhihuDbStoreImplement,
        "json": ZhihuJsonStoreImplement
    }

    @staticmethod
    def create_store() -> AbstractStore:
        store_class = ZhihuStoreFactory.STORES.get(config.SAVE_DATA_OPTION)
        if not store_class:
            raise ValueError("[ZhihuStoreFactory.create_store] Invalid save option only supported csv or db or json ...")
        return store_class()

async def batch_update_zhihu_contents(contents: List[ZhihuContent]):
    """
    批量更新知乎内容
    Args:
        contents:

    Returns:

    """
    if not contents:
        return

    for content_item in contents:
        await update_zhihu_content(content_item)

async def update_zhihu_content(content_item: ZhihuContent):
    """
    更新知乎内容
    Args:
        content_item:

    Returns:

    """
    content_item.source_keyword = source_keyword_var.get()
    local_db_item = content_item.model_dump()
    local_db_item.update({"last_modify_ts": utils.get_current_time()})
    local_db_item.update({"created_time": bjtime(local_db_item['created_time'])})
    local_db_item.update({"updated_time": bjtime(local_db_item['updated_time'])})
    
    # 如果是CSV存储，转换为中英文表头
    if config.SAVE_DATA_OPTION == "csv":
        local_db_item = convert_to_bilingual_headers(local_db_item, ZHIHU_CONTENT_HEADERS)
    
    utils.logger.info(f"[store.zhihu.update_zhihu_content] zhihu content: {local_db_item}")
    await ZhihuStoreFactory.create_store().store_content(local_db_item)



async def batch_update_zhihu_note_comments(comments: List[ZhihuComment]):
    """
    批量更新知乎内容评论
    Args:
        comments:

    Returns:

    """
    if not comments:
        return
    
    for comment_item in comments:
        await update_zhihu_content_comment(comment_item)


async def update_zhihu_content_comment(comment_item: ZhihuComment):
    """
    更新知乎内容评论
    Args:
        comment_item:

    Returns:

    """
    local_db_item = comment_item.model_dump()
    local_db_item.update({"last_modify_ts": utils.get_current_time()})
    local_db_item.update({"publish_time": bjtime(local_db_item['publish_time'])})
    
    # 如果是CSV存储，转换为中英文表头
    if config.SAVE_DATA_OPTION == "csv":
        local_db_item = convert_to_bilingual_headers(local_db_item, ZHIHU_COMMENT_HEADERS)
    
    utils.logger.info(f"[store.zhihu.update_zhihu_note_comment] zhihu content comment:{local_db_item}")
    await ZhihuStoreFactory.create_store().store_comment(local_db_item)


async def save_creator(creator: ZhihuCreator):
    """
    保存知乎创作者信息
    Args:
        creator:

    Returns:

    """
    if not creator:
        return
    local_db_item = creator.model_dump()
    local_db_item.update({"last_modify_ts": utils.get_current_time()})
    
    # 如果是CSV存储，转换为中英文表头
    if config.SAVE_DATA_OPTION == "csv":
        local_db_item = convert_to_bilingual_headers(local_db_item, ZHIHU_CREATOR_HEADERS)
    
    await ZhihuStoreFactory.create_store().store_creator(local_db_item)