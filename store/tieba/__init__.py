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

from model.m_baidu_tieba import TiebaComment, TiebaCreator, TiebaNote
from var import source_keyword_var

from . import tieba_store_impl
from .tieba_store_impl import *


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


# 贴吧帖子字段映射
TIEBA_NOTE_HEADERS = {
    "note_id": "note_id(帖子ID)",
    "title": "title(标题)",
    "desc": "desc(描述)",
    "note_url": "note_url(帖子链接)",
    "publish_time": "publish_time(发布时间)",
    "user_link": "user_link(用户主页)",
    "user_nickname": "user_nickname(用户昵称)",
    "user_avatar": "user_avatar(用户头像)",
    "tieba_name": "tieba_name(贴吧名称)",
    "tieba_link": "tieba_link(贴吧链接)",
    "total_replay_num": "total_replay_num(回复总数)",
    "total_replay_page": "total_replay_page(回复总页数)",
    "ip_location": "ip_location(IP地址)",
    "source_keyword": "source_keyword(搜索关键词)",
    "last_modify_ts": "last_modify_ts(最后修改时间)"
}

# 贴吧评论字段映射
TIEBA_COMMENT_HEADERS = {
    "comment_id": "comment_id(评论ID)",
    "parent_comment_id": "parent_comment_id(父评论ID)",
    "content": "content(评论内容)",
    "user_link": "user_link(用户主页)",
    "user_nickname": "user_nickname(用户昵称)",
    "user_avatar": "user_avatar(用户头像)",
    "publish_time": "publish_time(发布时间)",
    "ip_location": "ip_location(IP地址)",
    "sub_comment_count": "sub_comment_count(子评论数)",
    "note_id": "note_id(帖子ID)",
    "note_url": "note_url(帖子链接)",
    "tieba_id": "tieba_id(贴吧ID)",
    "tieba_name": "tieba_name(贴吧名称)",
    "tieba_link": "tieba_link(贴吧链接)",
    "last_modify_ts": "last_modify_ts(最后修改时间)"
}

# 贴吧创作者字段映射
TIEBA_CREATOR_HEADERS = {
    "user_id": "user_id(用户ID)",
    "user_name": "user_name(用户名)",
    "nickname": "nickname(昵称)",
    "gender": "gender(性别)",
    "avatar": "avatar(头像)",
    "ip_location": "ip_location(IP地址)",
    "follows": "follows(关注数)",
    "fans": "fans(粉丝数)",
    "registration_duration": "registration_duration(注册时长)",
    "last_modify_ts": "last_modify_ts(最后修改时间)"
}


class TieBaStoreFactory:
    STORES = {
        "csv": TieBaCsvStoreImplement,
        "db": TieBaDbStoreImplement,
        "json": TieBaJsonStoreImplement
    }

    @staticmethod
    def create_store() -> AbstractStore:
        store_class = TieBaStoreFactory.STORES.get(config.SAVE_DATA_OPTION)
        if not store_class:
            raise ValueError(
                "[TieBaStoreFactory.create_store] Invalid save option only supported csv or db or json ...")
        return store_class()


async def batch_update_tieba_notes(note_list: List[TiebaNote]):
    """
    Batch update tieba notes
    Args:
        note_list:

    Returns:

    """
    if not note_list:
        return
    for note_item in note_list:
        await update_tieba_note(note_item)


async def update_tieba_note(note_item: TiebaNote):
    """
    Add or Update tieba note
    Args:
        note_item:

    Returns:

    """
    note_item.source_keyword = source_keyword_var.get()
    save_note_item = note_item.model_dump()
    save_note_item.update({"last_modify_ts": utils.get_current_timestamp()})
    
    # 如果是CSV存储，转换为中英文表头
    if config.SAVE_DATA_OPTION == "csv":
        save_note_item = convert_to_bilingual_headers(save_note_item, TIEBA_NOTE_HEADERS)
    
    utils.logger.info(f"[store.tieba.update_tieba_note] tieba note: {save_note_item}")

    await TieBaStoreFactory.create_store().store_content(save_note_item)


async def batch_update_tieba_note_comments(note_id: str, comments: List[TiebaComment]):
    """
    Batch update tieba note comments
    Args:
        note_id:
        comments:

    Returns:

    """
    if not comments:
        return
    for comment_item in comments:
        await update_tieba_note_comment(note_id, comment_item)


async def update_tieba_note_comment(note_id: str, comment_item: TiebaComment):
    """
    Update tieba note comment
    Args:
        note_id:
        comment_item:

    Returns:

    """
    save_comment_item = comment_item.model_dump()
    save_comment_item.update({"last_modify_ts": utils.get_current_timestamp()})
    
    # 如果是CSV存储，转换为中英文表头
    if config.SAVE_DATA_OPTION == "csv":
        save_comment_item = convert_to_bilingual_headers(save_comment_item, TIEBA_COMMENT_HEADERS)
    
    utils.logger.info(f"[store.tieba.update_tieba_note_comment] tieba note id: {note_id} comment:{save_comment_item}")
    await TieBaStoreFactory.create_store().store_comment(save_comment_item)


async def save_creator(user_info: TiebaCreator):
    """
    Save creator information to local
    Args:
        user_info:

    Returns:

    """
    local_db_item = user_info.model_dump()
    local_db_item["last_modify_ts"] = utils.get_current_timestamp()
    
    # 如果是CSV存储，转换为中英文表头
    if config.SAVE_DATA_OPTION == "csv":
        local_db_item = convert_to_bilingual_headers(local_db_item, TIEBA_CREATOR_HEADERS)
    
    utils.logger.info(f"[store.tieba.save_creator] creator:{local_db_item}")
    await TieBaStoreFactory.create_store().store_creator(local_db_item)
