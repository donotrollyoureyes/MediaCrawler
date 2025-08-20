from datetime import datetime, timezone, timedelta
from tools import utils
runTime = utils.get_current_time().replace(':', '-')
# 假设 video_item_view.get("pubdate") 返回的是秒级时间戳
def bjtime(timestamp):
    # 参数有效性验证
    if not isinstance(timestamp, (int, float)):
        return timestamp
        
    # 处理毫秒级时间戳（转换为秒级）
    if len(str(int(timestamp))) == 13:
        timestamp = timestamp / 1000

    # 验证时间戳有效性（1970~当前时间+1年）
    try:
        dt = datetime.fromtimestamp(timestamp)
        if dt.year < 1970 or dt.year > datetime.now().year + 1:
            return timestamp
    except (ValueError, OverflowError):
        return timestamp

    # 转换为北京时间（UTC+8）的可读格式
    beijing_tz = timezone(timedelta(hours=8))
    create_time = datetime.fromtimestamp(timestamp, tz=beijing_tz).strftime("%Y-%m-%d %H:%M:%S")

    return create_time
