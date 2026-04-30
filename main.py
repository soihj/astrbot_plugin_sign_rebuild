from astrbot.api.event import filter, AstrMessageEvent
from astrbot.api.star import Context, Star, register
from astrbot.api import logger
import os
import datetime

from .database import SignDatabase
from .image_generator import ImageGenerator
from .sign_manager import SignManager

@register("astrbot_plugin_sign", "FengYing", "一个签到插件，具体使用请看README.md", "1.0.5", "https://github.com/FengYing1314/astrbot_plugin_sign")
class SignPlugin(Star):
    def __init__(self, context: Context):
        super().__init__(context)
        self.db = SignDatabase(os.path.dirname(__file__))
        self.img_gen = ImageGenerator(os.path.dirname(__file__))
        
    @filter.command("签到")
    async def sign(self, event: AstrMessageEvent):
        '''每日签到'''
        try:
            user_id = event.get_sender_id()
            today = datetime.date.today().strftime('%Y-%m-%d')
            
            user_data = self.db.get_user_data(user_id) or {}
            
            if user_data.get('last_sign') == today:
                image_path = await self.img_gen.create_sign_image("今天已经签到过啦喵~")
                if image_path:
                    yield event.image_result(image_path)
                    if os.path.exists(image_path):
                        os.remove(image_path)
                return

            # 计算连续天数
            continuous_days = 1
            if user_data.get('last_sign') == (datetime.date.today() - datetime.timedelta(days=1)).strftime('%Y-%m-%d'):
                continuous_days = user_data.get('continuous_days', 0) + 1

            # 计算奖励
            coins_got, coins_gift = SignManager.calculate_sign_rewards(continuous_days)
            fortune_result, fortune_value = SignManager.get_fortune()

            # 更新数据
            self.db.update_user_data(
                user_id,
                total_days=user_data.get('total_days', 0) + 1,
                last_sign=today,
                continuous_days=continuous_days,
                coins=user_data.get('coins', 0) + coins_got + coins_gift,
                total_coins_gift=user_data.get('total_coins_gift', 0) + coins_gift,
                last_fortune_result=fortune_result,
                last_fortune_value=fortune_value
            )

            # 记录历史
            self.db.log_coins(user_id, coins_got, "基础签到")
            if coins_gift > 0:
                self.db.log_coins(user_id, coins_gift, "连续签到奖励")
            self.db.log_fortune(user_id, fortune_result, fortune_value)

            # 生成结果消息
            result = SignManager.format_sign_result(
                user_data, coins_got, coins_gift, 
                fortune_result, fortune_value
            )

            image_path = await self.img_gen.create_sign_image(result)
            if image_path:
                yield event.image_result(image_path)
                if os.path.exists(image_path):
                    os.remove(image_path)

        except Exception as e:
            logger.error(f"签到失败: {str(e)}")
            yield event.plain_result("签到失败了喵~请联系管理员检查日志")

    # ... 其他命令处理方法 ...
    # 为了简洁,其他命令处理方法的实现逻辑类似,
    # 都是通过调用 db、img_gen 和 SignManager 的方法来完成功能

    @filter.command("查询")
    async def query(self, event: AstrMessageEvent):
        '''查看个人签到信息和金币'''
        try:
            user_id = event.get_sender_id()
            user_data = self.db.get_user_data(user_id)

            if not user_data:
                yield event.plain_result("你还没有签到记录喵~发送 /签到 开始第一次签到吧！")
                return

            msg = (
                f"个人信息查询\n"
                f"━━━━━━━━━━━━━━\n"
                f"用户ID: {user_id[:8]}...\n"
                f"当前金币: {user_data.get('coins', 0)}\n"
                f"累计签到: {user_data.get('total_days', 0)} 天\n"
                f"连续签到: {user_data.get('continuous_days', 0)} 天\n"
                f"上次签到: {user_data.get('last_sign', '无')}\n"
                f"最新运势: {user_data.get('last_fortune_result', '无')} ({user_data.get('last_fortune_value', 0)})"
            )

            image_path = await self.img_gen.create_sign_image(msg)
            if image_path:
                yield event.image_result(image_path)
                if os.path.exists(image_path): os.remove(image_path)
            else:
                yield event.plain_result(msg)
        except Exception as e:
            logger.error(f"查询失败: {str(e)}")
            yield event.plain_result("查询失败了喵~")

    @filter.command("排行")
    async def ranking(self, event: AstrMessageEvent):
        '''查看签到排行榜'''
        try:
            ranking_data = self.db.get_ranking(10)

            if not ranking_data:
                yield event.plain_result("排行榜空空如也喵~")
                return

            msg = "金币排行榜 Top 10\n━━━━━━━━━━━━━━\n"
            for i, (uid, coins, days) in enumerate(ranking_data, 1):
                msg += f"第{i}名: {uid[:8]}.. | 金币：{coins} | 天数：{days}天\n"

            image_path = await self.img_gen.create_sign_image(msg)
            if image_path:
                yield event.image_result(image_path)
                if os.path.exists(image_path): os.remove(image_path)
            else:
                yield event.plain_result(msg)
        except Exception as e:
            logger.error(f"获取排行榜失败: {str(e)}")
            yield event.plain_result("获取排行榜失败了喵~")

    @filter.command("签到帮助")
    async def sign_help(self, event: AstrMessageEvent):
        '''显示帮助信息'''
        try:
            msg = (
                "签到插件使用帮助\n"
                "━━━━━━━━━━━━━━\n"
                "• 签到 - 每日签到获取随机金币\n"
                "• 查询 - 查看个人签到信息和金币\n"
                "• 排行 - 查看签到排行榜\n"
                "• 运势历史 - 查看最近的运势记录\n"
                "• 签到帮助 - 显示本帮助信息\n"
                "• 三狗 - 查看三狗目前的位置\n"
                "━━━━━━━━━━━━━━\n"
                "注：连续签到可获得额外奖励喵~"
            )

            image_path = await self.img_gen.create_sign_image(msg)
            if image_path:
                yield event.image_result(image_path)
                if os.path.exists(image_path): os.remove(image_path)
            else:
                yield event.plain_result(msg)
        except Exception as e:
            logger.error(f"获取帮助失败: {str(e)}")
            yield event.plain_result("获取帮助失败了喵~")

    @filter.command("运势历史")
    async def fortune_history(self, event: AstrMessageEvent):
        '''查看历史运势记录'''
        try:
            user_id = event.get_sender_id()
            history_data = self.db.get_fortune_history(user_id, 5)  # 默认取最近5条

            if not history_data:
                yield event.plain_result("你还没有占卜记录喵~请先发送 /签到")
                return

            msg = "🔮 最近5次运势记录\n━━━━━━━━━━━━━━\n"
            for result, value, timestamp in history_data:
                # 截取时间字符串 (例如: 2023-10-25 14:30)
                time_str = timestamp[:16] if timestamp else "未知时间"
                msg += f"[{time_str}] {result} ({value}/100)\n"

            image_path = await self.img_gen.create_sign_image(msg)
            if image_path:
                yield event.image_result(image_path)
                if os.path.exists(image_path): os.remove(image_path)
            else:
                yield event.plain_result(msg)
        except Exception as e:
            logger.error(f"获取运势历史失败: {str(e)}")
            yield event.plain_result("获取运势历史失败了喵~")

    @filter.command("三狗")
    async def fetch_goons(self, event: AstrMessageEvent):
        '''获取三狗当前位置'''
        import aiohttp
        import time
        from datetime import datetime

        yield event.plain_result("📡 正在连接塔科夫数据接口获取最新位置，请稍候喵...")

        timestamp = int(time.time() * 1000)
        url = f"https://www.eftarkov.com/news/goon.json?{timestamp}"

        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }

        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=headers, timeout=10) as response:
                    if response.status != 200:
                        yield event.plain_result(f"获取失败了喵，接口状态码: {response.status}")
                        return

                    data = await response.json(content_type=None)

                    msg = "🐺 三狗(Goons)当前刷新位置\n━━━━━━━━━━━━━━\n"
                    found_data = False

                    # 针对具体的嵌套结构，提前把我们需要遍历的列表找出来
                    target_lists = []

                    # 1. 提取 PVP 列表
                    if "PVP" in data and isinstance(data["PVP"], list):
                        target_lists.append(("PVP 上报记录", data["PVP"]))

                    # 2. 提取 PVE 嵌套的 online 和 local 列表
                    if "PVE" in data and isinstance(data["PVE"], dict):
                        if "online" in data["PVE"] and isinstance(data["PVE"]["online"], list):
                            target_lists.append(("PVE 线上上报记录", data["PVE"]["online"]))
                        if "local" in data["PVE"] and isinstance(data["PVE"]["local"], list):
                            target_lists.append(("PVE 本地上报记录", data["PVE"]["local"]))

                    # 开始格式化输出
                    for title, records in target_lists:
                        if len(records) > 0:
                            found_data = True
                            msg += f"🚩 {title}\n"

                            # 明确指定取前 6 条数据
                            for record in records[:6]:
                                if isinstance(record, dict):
                                    # 直接通过键名获取具体数据
                                    map_name = record.get("map", "未知")
                                    raw_time = record.get("update_time", 0)
                                    pattern = record.get("pattern", "未知")

                                    try:
                                        ts = int(raw_time)
                                        if ts > 9999999999:
                                            ts = ts / 1000

                                        time_str = datetime.fromtimestamp(ts).strftime('%m-%d %H:%M')

                                        diff = int(time.time() - ts)
                                        if diff < 0:
                                            diff = 0  # 防止服务器时间比本地快导致出现负数

                                        if diff < 60:
                                            ago = f"[{diff}秒前]"
                                        elif diff < 3600:
                                            ago = f"[{diff // 60}分钟前]"
                                        else:
                                            ago = f"[{diff // 3600}小时前]"

                                        show_time = f"{time_str} {ago}"
                                    except Exception:
                                        show_time = str(raw_time)

                                    msg += f" 📍 {map_name} ({pattern}) | {show_time}\n"

                            msg += "━━━━━━━━━━━━━━\n"

                    if not found_data:
                        msg += "暂未解析到具体记录喵，可能是接口暂时没有数据~"

                    yield event.plain_result(msg.strip())

        except Exception as e:
            from astrbot.api import logger
            logger.error(f"获取三狗位置失败: {str(e)}")
            yield event.plain_result("获取三狗位置失败了喵，请检查网络或后台日志。")