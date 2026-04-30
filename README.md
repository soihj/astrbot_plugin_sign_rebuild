## 📝 AstrBot 签到插件

本插件修改自[FengYing1314/astrbot_plugin_sign](https://github.com/FengYing1314/astrbot_plugin_sign)

已经将源插件中未实现的部分通过gemini实现

支持每日签到、查询签到信息、排行榜、占卜等功能.

------

## ✨ 功能特点

- 🎯 每日签到获取随机金币 (0-100)
- 💰 连续签到额外奖励 (最高200金币)
- 🏆 签到排行榜查看
- 📊 个人签到数据查询
- 🎨 签到结果图片生成
- 🔮 每日运势占卜系统
- 📈 完整的签到统计系统
- 💾 数据持久化存储
- 🐺塔克夫三狗查询

## 💰 金币系统说明

### 获取金币

- ✅ 基础签到：随机获得 0-100 金币
- 🔄 连续签到：每天额外获得 (连续天数 × 10) 金币，上限200
- 📊 所有收支都会被记录在数据库中


## 📖 使用方法

### 👥 普通用户指令

- 📝 `签到` - 进行每日签到
- 🔍 `查询` - 查看个人签到信息和金币
- 📊 `排行` - 查看签到排行榜
- ❓ `签到帮助` - 显示帮助信息
- 🔮 `运势历史` - 查看历史运势记录
- 🐺·`三狗` - 查看塔克夫三狗位置「三狗追踪_逃离塔科夫Wiki，逃离塔科夫中文Wiki，逃离塔科夫教程，逃离塔科夫工具，逃离塔科夫任务，逃离塔科夫百科，逃离塔科夫攻略，逃离塔科夫，塔科夫，藏身处，任务，维基，Tarkov，Escape From Tarkov，Tarkov Market，Tarkov Wiki](https://www.eftarkov.com/news/web_206.html」

### 👑 管理员指令

- 💎 `修改金币 <用户id> <金币数>` - 修改指定用户的金币数量

## ⚙️ 自定义设置

1.  🖼️ 底图要求：
    -   文件名：`Basemap.png`
    -   分辨率：1640x856
    -   位置：插件目录下

2.  📝 字体文件：
    -   使用 `LXGWWenKai-Medium.ttf` 字体
    -   需放置在插件目录下

## ⚠️ 注意事项

- 💾 所有数据存储在SQLite数据库中,数据库目录为"AstrBot/data/plugins_db/strbot_plugin_sign.db"
- 📊 支持完整的金币和运势历史记录
- 🖼️ 签到结果会以图片形式展示
- ⚡ 插件依赖PIL库进行图片生成

## 👨‍💻 作者

-   原作者：[FengYing](https://github.com/FengYing1314/)
-   原仓库：[GitHub](https://github.com/FengYing1314/astrbot_plugin_sign)
-   现维护者：[soihj](https://github.com/soihj)
    -    在原项目基础上，新增了逃离塔科夫「三狗追踪」API获取功能，并对部分查询逻辑与图文排版进行了重构优化，将查询、排行、签到帮助、运势历史补充完整。


## 🤝 感谢

- 特别感谢原作者 [FengYing](https://github.com/FengYing1314/) 提供的优秀基础签到框架！
- 感谢 [孤灯照镜上](https://github.com/Gorden-86) 对本项目做出的贡献，特别是占卜,删除记录,连续签到功能的实现!
- 数据来源感谢：[逃离塔科夫中文Wiki](https://www.eftarkov.com/) 提供的 API 接口支持。
- 感谢gemini3.1 pro对本项目实现的支持，将时间缩短至半小时
