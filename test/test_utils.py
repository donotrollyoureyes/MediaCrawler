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

from tools import utils


def test_convert_cookies():
    xhs_cookies = "a1=x000101360; webId=1190c4d3cxxxx125xxx; "
    cookie_dict = utils.convert_str_cookie_to_dict(xhs_cookies)
    assert cookie_dict.get("webId") == "1190c4d3cxxxx125xxx"
    assert cookie_dict.get("a1") == "x000101360"

def test_parse_keywords():
    """测试关键词解析函数"""
    from tools.utils import parse_keywords
    
    # 测试"或"关系（逗号分隔）
    result1 = parse_keywords("关键词1,关键词2,关键词3")
    assert result1 == ["关键词1", "关键词2", "关键词3"], f"Expected ['关键词1', '关键词2', '关键词3'], got {result1}"
    
    # 测试"与"关系（空格分隔）
    result2 = parse_keywords("关键词1 关键词2")
    assert result2 == ["关键词1 关键词2"], f"Expected ['关键词1 关键词2'], got {result2}"
    
    # 测试混合关系
    result3 = parse_keywords("关键词1,关键词2 关键词3,关键词4")
    assert result3 == ["关键词1", "关键词2 关键词3", "关键词4"], f"Expected ['关键词1', '关键词2 关键词3', '关键词4'], got {result3}"
    
    # 测试空字符串
    result4 = parse_keywords("")
    assert result4 == [], f"Expected [], got {result4}"
    
    # 测试只有空格和逗号
    result5 = parse_keywords(" , , ")
    assert result5 == [], f"Expected [], got {result5}"
    
    # 测试实际配置示例
    result6 = parse_keywords("Firecrawler dify")
    assert result6 == ["Firecrawler dify"], f"Expected ['Firecrawler dify'], got {result6}"
    
    result7 = parse_keywords("Firecrawler,dify,AI工具")
    assert result7 == ["Firecrawler", "dify", "AI工具"], f"Expected ['Firecrawler', 'dify', 'AI工具'], got {result7}"
    
    print("✅ 所有关键词解析测试通过！")

if __name__ == "__main__":
    test_parse_keywords()
