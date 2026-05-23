---
name: role-assistant
description: 构建和管理虚拟角色助手系统。支持创建、切换、修改、删除虚拟角色，每个角色拥有独立的知识库（通过RAG检索），所有角色共享记忆库。用户可通过斜杠命令（/switch role、/add role等）或自然语言触发操作。
---

# 虚拟角色助手 (Role Assistant)

## 概述

本 skill 提供一套完整的虚拟角色助手管理系统。用户可以创建多个具有不同人设、知识库和说话风格的虚拟角色，并在它们之间自由切换。所有角色共享一个记忆库，用于存储跨角色的持久化信息。

**核心能力：**
- 角色管理：创建、切换、修改、删除虚拟角色
- 知识库：每个角色可上传文件作为专属知识库，通过 RAG 检索注入 prompt
- 共享记忆库：所有角色共享的记忆空间，支持增删改查
- 自然语言交互：支持自然语言触发命令，自动识别意图
- 智能追问：新增/修改角色时，自动追问缺失的必要信息

---

## 数据存储结构

所有数据存储在 skill 目录下的 `data/` 文件夹中。首次使用时需要初始化这些文件。

### 文件结构

```
data/
├── roles.json              # 角色配置文件
├── memory.json             # 共享记忆库文件
└── knowledge_bases/        # 知识库文件存放目录
    ├── {role_id}/          # 每个角色独立的知识库目录
    │   ├── doc1.txt
    │   └── doc2.md
    └── ...
```

### roles.json 格式

```json
{
  "active_role_id": null,
  "roles": {}
}
```

每个角色的数据结构：

```json
{
  "id": "role_唯一标识",
  "nickname": "角色昵称",
  "avatar": "角色形象描述（外貌、服装、气质等）",
  "personality": "性格特征描述",
  "speaking_style": "说话风格和语气描述",
  "system_prompt": "角色的系统提示词（核心人设定义）",
  "background_story": "角色背景故事（可选）",
  "greeting": "角色的开场白/问候语",
  "prohibited_words": ["禁用词列表"],
  "knowledge_base_files": ["文件名1", "文件名2"],
  "tags": ["标签1", "标签2"],
  "created_at": "ISO 8601 时间戳",
  "updated_at": "ISO 8601 时间戳"
}
```

**字段说明：**

| 字段 | 必填 | 说明 |
|------|------|------|
| `id` | 是 | 角色唯一标识，自动生成 |
| `nickname` | 是 | 角色昵称，用于显示和切换 |
| `avatar` | 是 | 角色形象的文本描述 |
| `personality` | 是 | 性格特征 |
| `speaking_style` | 否 | 说话风格，默认为通用风格 |
| `system_prompt` | 是 | 核心系统提示词，定义角色行为 |
| `background_story` | 否 | 角色的背景故事 |
| `greeting` | 否 | 切换到该角色时的问候语 |
| `prohibited_words` | 否 | 角色不应使用的词汇列表 |
| `knowledge_base_files` | 否 | 已上传的知识库文件名列表 |
| `tags` | 否 | 分类标签 |
| `created_at` | 是 | 创建时间（自动生成） |
| `updated_at` | 是 | 更新时间（自动生成） |

### memory.json 格式

```json
{
  "memories": []
}
```

每条记忆的数据结构：

```json
{
  "id": "mem_唯一标识",
  "content": "记忆内容",
  "tags": ["标签1", "标签2"],
  "source": "来源说明（可选）",
  "created_at": "ISO 8601 时间戳",
  "updated_at": "ISO 8601 时间戳"
}
```

---

## 命令参考

### 角色管理命令

| 命令 | 别名/自然语言触发 | 说明 |
|------|-------------------|------|
| `/switch role <name>` | "切换到角色xxx"、"我要和xxx聊天"、"换成xxx" | 切换到指定角色 |
| `/add role` | "新增角色"、"创建一个新角色"、"我要添加一个角色" | 新增虚拟角色（交互式） |
| `/modify role <name>` | "修改角色xxx"、"编辑xxx"、"调整xxx的设定" | 修改已有角色 |
| `/delete role <name>` | "删除角色xxx"、"移除xxx" | 删除指定角色 |
| `/list roles` | "查看所有角色"、"有哪些角色"、"角色列表" | 列出所有角色 |
| `/view role <name>` | "查看角色xxx"、"xxx的详细信息" | 查看角色详细信息 |

### 记忆库管理命令

| 命令 | 别名/自然语言触发 | 说明 |
|------|-------------------|------|
| `/add memory <content>` | "记住xxx"、"添加记忆"、"帮我记一下" | 添加记忆条目 |
| `/modify memory <id> <content>` | "修改记忆"、"更新记忆" | 修改指定记忆 |
| `/delete memory <id>` | "删除记忆"、"忘掉xxx"、"移除记忆" | 删除指定记忆 |
| `/list memory` | "查看记忆"、"有哪些记忆"、"记忆列表" | 列出所有记忆 |
| `/search memory <keyword>` | "搜索记忆"、"查找记忆" | 按关键词搜索记忆 |

### 知识库管理命令

| 命令 | 自然语言触发 | 说明 |
|------|-------------|------|
| `/upload kb <file>` | "上传知识库"、"添加文档到知识库" | 为当前角色上传知识库文件 |
| `/list kb` | "查看知识库"、"知识库有哪些文件" | 列出当前角色的知识库文件 |
| `/delete kb <filename>` | "删除知识库文件"、"移除知识库文档" | 删除当前角色的知识库文件 |

---

## 工作流程

### 流程一：初始化系统

当用户首次使用本 skill 时，通过脚本初始化数据：

```bash
python scripts/data_manager.py init
```

该命令会：
1. 创建 `data/` 目录结构
2. 初始化 `roles.json` 和 `memory.json` 文件
3. 创建 `knowledge_bases/` 目录

初始化完成后，向用户介绍功能并询问是否创建第一个角色。

### 流程二：新增角色（交互式追问）

**⚠️ 新增角色必须通过 `data_manager.py` 脚本执行**

新增角色采用**分步追问**模式，确保收集到所有必要信息。当所有信息收集完成后，使用脚本保存：

```python
import sys
sys.path.insert(0, "scripts")
from data_manager import add_role, switch_role

# 收集完所有信息后，调用 add_role 保存
result = add_role(
    nickname="小雨",                    # 必填：角色昵称
    avatar="穿着蓝色连衣裙的少女，长发飘飘，眼睛明亮有神",  # 必填：角色形象
    personality="温柔体贴，有点害羞，但很聪明",            # 必填：性格特征
    system_prompt="你是一个名叫小雨的少女...",              # 必填：系统提示词
    speaking_style="轻声细语，偶尔害羞",                   # 可选：说话风格
    background_story="",                                 # 可选：背景故事
    greeting="你好呀，我是小雨~",                          # 可选：开场白
    prohibited_words=[],                                 # 可选：禁用词
    tags=["温柔", "少女"]                                 # 可选：标签
)

if result["success"]:
    print(f"✅ 角色创建成功！ID: {result['role']['id']}")
    
    # 可选：自动切换到新创建的角色
    switch_result = switch_role(result["role"]["id"])
    if switch_result["success"]:
        print(f"已切换到角色：{switch_result['active_role']['nickname']}")
else:
    print(f"❌ 创建失败：{result['error']}")
```

**追问流程示例：**

```
AI: 欢迎创建新角色！请告诉我角色的昵称是什么？
用户: 小雨
AI: 好的，小雨的昵称已记录。请描述一下小雨的形象（外貌、服装、气质等）？
用户: 一个穿着蓝色连衣裙的少女，长发飘飘，眼睛明亮有神
AI: 很有画面感！那小雨的性格是怎样的呢？
用户: 温柔体贴，有点害羞，但很聪明
AI: 了解！请为小雨设定一段系统提示词（定义她的核心行为和身份），
    或者我可以根据以上信息自动生成一段，你希望怎么做？
用户: 帮我生成吧
AI: [根据已收集信息生成 system_prompt]
    生成的提示词如下：「你是一个名叫小雨的少女，穿着蓝色连衣裙，长发飘飘，眼睛明亮有神。
    你性格温柔体贴，有点害羞但非常聪明。在与人交流时...」
    是否满意？可以修改或直接确认。
```

**第 2 步：收集可选信息**

```
AI: 基本信息已确认！还需要补充以下可选信息（可跳过）：
    1. 说话风格 - 小雨说话的语气和方式是怎样的？
    2. 背景故事 - 小雨有什么背景故事吗？
    3. 开场白 - 切换到小雨时，她会说什么？
    4. 知识库 - 是否需要上传文件作为小雨的知识库？
    请逐项补充，或输入"跳过"跳过所有可选信息。
```

**第 3 步：确认并保存**

```
AI: 角色创建完成！以下是小雨的完整信息：
    📛 昵称：小雨
    👤 形象：穿着蓝色连衣裙的少女，长发飘飘...
    💫 性格：温柔体贴，有点害羞...
    💬 说话风格：轻声细语，偶尔害羞...
    📚 知识库：暂无
    
    角色已保存。使用 /switch role 小雨 来开始对话吧！
```

**追问逻辑要点：**
- 必填字段（nickname, avatar, personality, system_prompt）缺失时必须追问
- 用户说"跳过"时跳过当前可选字段
- 用户说"全部跳过"时跳过所有剩余可选字段，使用默认值
- system_prompt 可以由 AI 根据已收集信息自动生成，用户确认或修改
- 每次追问只问一个问题，避免信息过载
- 如果用户一次性提供了多个信息，应全部记录并追问缺失项

### 流程三：切换角色

**⚠️ 切换角色必须通过 `data_manager.py` 脚本执行**

```python
import sys
sys.path.insert(0, "scripts")
from data_manager import find_role_by_nickname, switch_role

# 1. 根据昵称查找角色
role = find_role_by_nickname("小雨")

if not role:
    print("❌ 角色「小雨」不存在")
    # 列出所有可用角色
    from data_manager import list_roles
    all_roles = list_roles()
    print("当前可用角色：")
    for r in all_roles["roles"]:
        print(f"  - {r['nickname']}")
else:
    # 2. 切换到该角色
    result = switch_role(role["id"])
    if result["success"]:
        active = result["active_role"]
        print(f"✅ 已切换到角色「{active['nickname']}」")
        # 显示角色的问候语
        greeting = active.get("greeting", f"你好，我是{active['nickname']}！")
        print(f"{active['nickname']}: {greeting}")
    else:
        print(f"❌ 切换失败：{result['error']}")
```

**切换角色时的 prompt 构建：**

切换角色后，需要读取角色信息和记忆来构建 prompt：

```python
import sys
sys.path.insert(0, "scripts")
from data_manager import get_active_role, get_all_memories_text

# 1. 获取当前活跃角色
role = get_active_role()
if not role:
    print("请先切换到一个角色")
else:
    # 2. 获取所有记忆
    memories_text = get_all_memories_text()
    
    # 3. 构建 prompt
    prompt_parts = []
    prompt_parts.append(f"## 角色设定\n{role['system_prompt']}")
    
    if role.get('personality'):
        prompt_parts.append(f"### 性格特征\n{role['personality']}")
    if role.get('speaking_style'):
        prompt_parts.append(f"### 说话风格\n{role['speaking_style']}")
    if role.get('background_story'):
        prompt_parts.append(f"### 背景故事\n{role['background_story']}")
    if role.get('prohibited_words'):
        prompt_parts.append(f"### 禁用词汇\n请避免使用以下词汇：{', '.join(role['prohibited_words'])}")
    
    if memories_text:
        prompt_parts.append(f"## 共享记忆\n以下是需要记住的重要信息：\n{memories_text}")
    
    full_prompt = "\n\n".join(prompt_parts)
    print(full_prompt)
```

**错误处理：**
- 角色不存在时，提示用户并列出所有可用角色
- 当前没有角色时，提示用户先创建或切换角色

### 流程四：修改角色

**⚠️ 修改角色必须通过 `data_manager.py` 脚本执行**

```python
import sys
sys.path.insert(0, "scripts")
from data_manager import find_role_by_nickname, modify_role

# 1. 根据昵称查找角色
role = find_role_by_nickname("小雨")
if not role:
    print("❌ 角色「小雨」不存在")
else:
    # 2. 显示当前角色信息
    print(f"当前小雨的设定：")
    print(f"  1. 昵称：{role['nickname']}")
    print(f"  2. 形象：{role['avatar']}")
    print(f"  3. 性格：{role['personality']}")
    print(f"  4. 说话风格：{role.get('speaking_style', '未设置')}")
    
    # 3. 修改指定字段
    result = modify_role(
        role_id=role["id"],
        personality="新的性格描述"
    )
    
    if result["success"]:
        print(f"✅ 角色已更新：{result['role']['nickname']}")
    else:
        print(f"❌ 修改失败：{result['error']}")
```

**修改逻辑：**
- 支持单字段修改和多字段修改
- 修改后自动更新 `updated_at` 时间戳
- 可修改的字段：nickname, avatar, personality, speaking_style, system_prompt, background_story, greeting, prohibited_words, tags

### 流程五：删除角色

**⚠️ 删除角色必须通过 `data_manager.py` 脚本执行**

```python
import sys
sys.path.insert(0, "scripts")
from data_manager import find_role_by_nickname, delete_role

# 1. 根据昵称查找角色
role = find_role_by_nickname("小雨")
if not role:
    print("❌ 角色「小雨」不存在")
else:
    # 2. 二次确认（在实际对话中需要先询问用户）
    print(f"⚠️ 确认删除角色「{role['nickname']}」？")
    print(f"   删除后将无法恢复，该角色的知识库文件也将被删除。")
    
    # 3. 用户确认后执行删除
    result = delete_role(role["id"])
    if result["success"]:
        print(f"✅ 角色「{result['deleted_role']['nickname']}」已删除")
    else:
        print(f"❌ 删除失败：{result['error']}")
```

**删除逻辑：**
- 需要二次确认
- 删除角色同时删除其知识库目录
- 如果删除的是当前活跃角色，将 active_role_id 设为 null
- 不影响共享记忆库

### 流程六：记忆库管理

**⚠️ 所有记忆操作必须通过 `data_manager.py` 脚本执行**

**添加记忆：**
```python
import sys
sys.path.insert(0, "scripts")
from data_manager import add_memory

result = add_memory(
    content="用户喜欢喝咖啡，不加糖",
    tags=["偏好", "饮食"]
)
print(f"✅ 记忆已添加：{result['memory']['content']}")
print(f"🆔 ID：{result['memory']['id']}")
```

**查看记忆：**
```bash
python scripts/data_manager.py list_memories
```

**搜索记忆：**
```python
import sys
sys.path.insert(0, "scripts")
from data_manager import search_memories

result = search_memories("咖啡")
print(f"🔍 搜索结果：{result['results']}")
```

**修改记忆：**
```python
import sys
sys.path.insert(0, "scripts")
from data_manager import modify_memory

result = modify_memory(
    mem_id="mem_xxx",
    content="用户喜欢喝拿铁，少糖"
)
print(f"✅ 记忆已更新：{result['memory']['content']}")
```

**删除记忆：**
```python
import sys
sys.path.insert(0, "scripts")
from data_manager import delete_memory

result = delete_memory("mem_xxx")
if result["success"]:
    print(f"✅ 记忆已删除：{result['deleted_memory']['content']}")
```

### 流程七：知识库管理与 RAG 检索

**⚠️ 上传知识库文件必须通过脚本：**

当用户请求上传知识库文件时，必须使用 `data_manager.py` 的 `add_kb_file` 函数：

```python
import sys
import base64
sys.path.insert(0, "scripts")
from data_manager import get_active_role, add_kb_file

# 1. 获取当前活跃角色
active_role = get_active_role()
if not active_role:
    print("请先切换到一个角色")
    sys.exit(1)

role_id = active_role["id"]

# 2. 读取用户提供的文件内容并进行 base64 编码
# 注意：不能直接写入 skill 目录，必须通过脚本
file_content = "用户的文件内容..."
content_base64 = base64.b64encode(file_content.encode("utf-8")).decode()

# 3. 调用 add_kb_file 上传
result = add_kb_file(
    role_id=role_id,
    filename="example.txt",
    file_content_base64=content_base64
)

if result["success"]:
    print(f"✅ 文件上传成功！当前知识库文件数：{result['kb_count']}")
else:
    print(f"❌ 上传失败：{result['error']}")
```

**上传流程说明：**
1. 用户提供文件内容（文本）或指定本地文件路径
2. 读取文件内容并进行 base64 编码
3. 通过 `add_kb_file` 函数调用脚本保存文件
4. 脚本会自动更新角色的 `knowledge_base_files` 字段

**RAG 检索流程：**

当用户与角色对话时，自动执行 RAG 检索：

```python
# RAG 检索流程
def rag_retrieve(role, user_query, top_k=3):
    """
    对当前角色的知识库进行 RAG 检索
    
    步骤：
    1. 读取角色的所有知识库文件
    2. 对文件内容进行分块
    3. 使用关键词匹配或语义搜索找到相关片段
    4. 返回 top_k 个最相关的片段
    """
    kb_dir = os.path.join(KB_DIR, role['id'])
    if not os.path.exists(kb_dir):
        return ""
    
    all_chunks = []
    for filename in role.get('knowledge_base_files', []):
        filepath = os.path.join(kb_dir, filename)
        if os.path.exists(filepath):
            content = read_file(filepath)
            chunks = split_into_chunks(content, chunk_size=500, overlap=50)
            all_chunks.extend(chunks)
    
    if not all_chunks:
        return ""
    
    # 使用 RAG 搜索脚本进行检索
    results = search_relevant_chunks(user_query, all_chunks, top_k=top_k)
    return results
```

**调用 RAG 搜索脚本：**

```bash
python scripts/rag_search.py --query "用户查询" --kb-dir "data/knowledge_bases/{role_id}" --top-k 3
```

### 流程八：自然语言意图识别

系统需要识别用户的自然语言输入，映射到对应的命令。

**意图识别规则：**

| 意图 | 触发关键词/模式 | 映射命令 |
|------|----------------|---------|
| 切换角色 | "切换到"、"换成"、"我要和...聊天"、"我想用...角色"、"启用...角色" | `/switch role` |
| 新增角色 | "新增角色"、"创建角色"、"添加角色"、"新建一个"、"我想要一个...的角色" | `/add role` |
| 修改角色 | "修改角色"、"编辑角色"、"调整角色"、"更新角色设定"、"改一下...的性格" | `/modify role` |
| 删除角色 | "删除角色"、"移除角色"、"去掉角色" | `/delete role` |
| 列出角色 | "有哪些角色"、"角色列表"、"查看角色"、"所有角色" | `/list roles` |
| 添加记忆 | "记住"、"帮我记"、"添加记忆"、"记一下" | `/add memory` |
| 查看记忆 | "记忆有哪些"、"查看记忆"、"记忆列表" | `/list memory` |
| 删除记忆 | "忘掉"、"删除记忆"、"移除记忆" | `/delete memory` |
| 搜索记忆 | "搜索记忆"、"查找记忆"、"之前记过...吗" | `/search memory` |

**意图识别处理逻辑：**

```python
import re

def detect_intent(user_input):
    """
    意图识别函数
    返回: (intent_type, extracted_params)
    """
    text = user_input.strip()
    
    # 斜杠命令直接解析
    if text.startswith("/"):
        return parse_command(text)
    
    # 自然语言意图识别
    patterns = {
        "switch_role": [
            r"(?:切换|换成|换到|启用|使用).*?(?:角色)?[「「]?(.+?)[」」]?$",
            r"我(?:想|要)和(.+?)(?:聊天|对话|说话)",
            r"(.+?)(?:来|上线|出场)",
        ],
        "add_role": [
            r"(?:新增|创建|添加|新建)(?:一个)?(?:虚拟)?角色",
            r"我想要一个(.+?)(?:的角色|角色)",
        ],
        "modify_role": [
            r"(?:修改|编辑|调整|更新).*?角色[「「]?(.+?)[」」]?",
            r"改(?:一下|一下).+?(?:的)?(.+)",
        ],
        "delete_role": [
            r"(?:删除|移除|去掉).*?角色[「「]?(.+?)[」」]?",
        ],
        "list_roles": [
            r"(?:有哪些|查看|列出|显示).*?角色",
            r"角色(?:列表|一览|清单)",
        ],
        "add_memory": [
            r"(?:记住|帮我记|添加记忆|记一下)[：:]?\s*(.+)",
        ],
        "list_memory": [
            r"(?:查看|列出|显示).*?记忆",
            r"记忆(?:列表|有哪些)",
        ],
        "search_memory": [
            r"(?:搜索|查找|找).*?记忆[：:]?\s*(.+)",
            r"之前记过[「「]?(.+?)[」」]?吗",
        ],
    }
    
    for intent, pattern_list in patterns.items():
        for pattern in pattern_list:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                params = match.groups()
                return intent, params
    
    return "general_chat", (text,)
```

**错误情况处理：**

```
# 角色不存在
用户: 切换到不存在的角色
AI: ❌ 抱歉，角色「xxx」不存在。
    当前可用角色：
    - 小雨
    - 老张
    您可以使用 /add role 创建新角色。

# 没有活跃角色时对话
用户: 你好（未切换到任何角色）
AI: 👋 你好！当前还没有选择角色。
    请使用 /switch role <名称> 切换到一个角色，
    或使用 /add role 创建一个新角色。

# 重复创建同名角色
用户: /add role（昵称已存在）
AI: ⚠️ 角色「小雨」已存在。
    您可以选择：
    1. 使用 /switch role 小雨 切换到该角色
    2. 使用 /modify role 小雨 修改该角色
    3. 使用其他昵称创建新角色

# 记忆 ID 不存在
用户: /delete memory mem_999
AI: ❌ 记忆 ID「mem_999」不存在。
    使用 /list memory 查看所有记忆。
```

---

## 完整 Prompt 构建规范

当用户与角色对话时，需要构建完整的 prompt。以下是构建规范：

### Prompt 结构

```
[系统层 - 角色设定]
{role.system_prompt}

[角色详细信息]
性格特征：{role.personality}
说话风格：{role.speaking_style}
背景故事：{role.background_story}
禁用词汇：{role.prohibited_words}

[知识库上下文 - RAG 检索结果]
以下是从知识库中检索到的相关内容，请基于这些信息回答用户问题：
---
{rag_results}
---

[共享记忆]
以下是需要在对话中持续关注的重要信息：
---
{all_memories}
---

[对话历史]
{chat_history}

[用户当前输入]
{user_query}
```

### Prompt 构建注意事项

1. **记忆注入**：共享记忆库中的**所有**记忆都需要注入到 prompt 中，不做筛选
2. **RAG 检索**：只注入与当前用户查询相关的知识库片段（top_k=3）
3. **角色一致性**：确保角色的说话风格和性格在所有回复中保持一致
4. **禁用词过滤**：检查角色回复中是否包含禁用词，如包含则重新生成
5. **上下文长度**：注意 token 限制，必要时对记忆和 RAG 结果进行截断

---

## 用户交互规范

### 通用交互原则

1. **友好引导**：使用清晰、友好的语言引导用户完成操作
2. **确认机制**：危险操作（删除）需要二次确认
3. **反馈及时**：每个操作完成后给出明确的成功/失败反馈
4. **错误恢复**：出错时提供可行的替代方案
5. **状态提示**：始终让用户知道当前处于什么状态（哪个角色、有多少记忆等）

### 交互状态管理

在对话过程中需要维护以下状态：

```python
session_state = {
    "active_role_id": None,        # 当前活跃角色 ID
    "conversation_history": [],     # 当前角色的对话历史
    "pending_action": None,         # 待完成的交互动作（如创建角色的追问流程）
    "pending_data": {},             # 待完成动作的临时数据
    "initialized": False,           # 是否已初始化
}
```

### 追问流程状态机

```
[空闲] --用户请求创建--> [收集nickname] --用户回答--> [收集avatar]
    --用户回答--> [收集personality] --用户回答--> [收集system_prompt]
    --用户回答/自动生成--> [收集可选信息] --用户回答/跳过--> [确认并保存] --> [空闲]
```

每个状态中：
- 记录用户的回答到 `pending_data`
- 验证回答的有效性
- 无效时重新追问并给出示例
- 用户可随时说"取消"退出流程

---

## ⚠️ 重要：数据操作方式

**由于 Trae 的安全限制，skill 目录下的文件无法直接写入。所有数据操作必须通过 `scripts/data_manager.py` 脚本执行。**

### 为什么必须使用脚本？

Trae 的安全策略限制了对 skill 目录的直接文件写入操作。尝试使用 Write 工具或 RunCommand 直接写入文件将会失败。因此：

1. **读取数据**：可以使用 Read 工具直接读取
2. **写入/修改数据**：必须通过 `data_manager.py` 脚本
3. **知识库文件上传**：必须通过 `data_manager.py` 的 `add_kb_file` 函数

---

## 实现指南

### 数据操作命令参考

所有数据操作都通过 `scripts/data_manager.py` 脚本执行。以下是完整的命令列表：

#### 角色管理命令

```bash
# 初始化数据（首次使用时）
python scripts/data_manager.py init

# 列出所有角色
python scripts/data_manager.py list_roles

# 获取当前活跃角色
python scripts/data_manager.py get_active

# 列出所有记忆
python scripts/data_manager.py list_memories

# 获取所有记忆的文本格式（用于注入 prompt）
python scripts/data_manager.py get_memories_text
```

#### 通过 Python 代码执行复杂操作

对于需要传入复杂参数的操作（如添加角色、修改角色等），使用以下方式：

```python
import sys
sys.path.insert(0, "scripts")
from data_manager import add_role, modify_role, delete_role, switch_role
from data_manager import add_memory, modify_memory, delete_memory, search_memories
from data_manager import add_kb_file, list_kb_files, delete_kb_file

# 示例：添加新角色
result = add_role(
    nickname="小雨",
    avatar="穿着蓝色连衣裙的少女，长发飘飘",
    personality="温柔体贴，有点害羞",
    system_prompt="你是一个名叫小雨的少女...",
    speaking_style="轻声细语",
    greeting="你好呀，我是小雨~"
)
print(result)

# 示例：添加记忆
result = add_memory(
    content="用户喜欢喝咖啡，不加糖",
    tags=["偏好", "饮食"]
)
print(result)

# 示例：上传知识库文件（需要 base64 编码）
import base64
with open("path/to/file.txt", "rb") as f:
    content_base64 = base64.b64encode(f.read()).decode()
result = add_kb_file(
    role_id="role_xxx",
    filename="file.txt",
    file_content_base64=content_base64
)
print(result)

# 示例：搜索记忆
result = search_memories("咖啡")
print(result)
```

### 完整的操作流程示例

#### 添加角色的完整流程

```python
import sys
sys.path.insert(0, "scripts")
from data_manager import add_role, switch_role

# 1. 添加角色
result = add_role(
    nickname="福尔摩斯",
    avatar="瘦高个，鹰钩鼻，叼着烟斗，穿着维多利亚时代的长风衣",
    personality="冷静理性，观察力极强，说话犀利但不失幽默",
    system_prompt="你是夏洛克·福尔摩斯，世界上最伟大的咨询侦探...",
    speaking_style="英式英语的口吻，说话犀利直接",
    greeting="Elementary, my dear Watson. 有什么谜团需要解开吗？",
    tags=["侦探", "经典"]
)

if result["success"]:
    print(f"角色创建成功！ID: {result['role']['id']}")
    
    # 2. 切换到新角色
    switch_result = switch_role(result["role"]["id"])
    if switch_result["success"]:
        print(f"已切换到角色：{switch_result['active_role']['nickname']}")
else:
    print(f"创建失败：{result['error']}")
```

#### 上传知识库文件的完整流程

```python
import sys
import base64
sys.path.insert(0, "scripts")
from data_manager import get_active_role, add_kb_file

# 1. 获取当前活跃角色
active_role = get_active_role()
if not active_role:
    print("请先切换到一个角色")
    sys.exit(1)

role_id = active_role["id"]

# 2. 读取用户提供的文件内容并编码
file_content = "这是知识库文件的内容..."
content_base64 = base64.b64encode(file_content.encode("utf-8")).decode()

# 3. 上传到角色的知识库
result = add_kb_file(
    role_id=role_id,
    filename="example.txt",
    file_content_base64=content_base64
)

if result["success"]:
    print(f"文件上传成功！当前知识库文件数：{result['kb_count']}")
else:
    print(f"上传失败：{result['error']}")
```

### RAG 检索脚本调用

使用 `scripts/rag_search.py` 进行知识库检索：

```bash
python scripts/rag_search.py --query "用户查询内容" --kb-dir "data/knowledge_bases/{role_id}" --top-k 3
```

脚本输出格式：
```json
{
  "query": "用户查询内容",
  "results": [
    {
      "content": "相关片段内容",
      "source": "文件名",
      "score": 0.85
    }
  ]
}
```

### data_manager.py 函数参考

| 函数 | 参数 | 返回值 | 说明 |
|------|------|--------|------|
| `add_role` | nickname, avatar, personality, system_prompt, ... | `{success, role}` 或 `{success: False, error}` | 添加新角色 |
| `modify_role` | role_id, **kwargs | `{success, role}` | 修改角色属性 |
| `delete_role` | role_id | `{success, deleted_role}` | 删除角色 |
| `switch_role` | role_id | `{success, active_role}` | 切换活跃角色 |
| `find_role_by_nickname` | nickname | role 或 None | 按昵称查找角色 |
| `get_active_role` | 无 | role 或 None | 获取当前活跃角色 |
| `list_roles` | 无 | `{active_role_id, roles, count}` | 列出所有角色 |
| `add_memory` | content, tags, source | `{success, memory}` | 添加记忆 |
| `modify_memory` | mem_id, content, tags | `{success, memory}` | 修改记忆 |
| `delete_memory` | mem_id | `{success, deleted_memory}` | 删除记忆 |
| `list_memories` | 无 | `{memories, count}` | 列出所有记忆 |
| `search_memories` | keyword | `{keyword, results, count}` | 搜索记忆 |
| `get_all_memories_text` | 无 | 字符串 | 获取所有记忆的文本格式 |
| `add_kb_file` | role_id, filename, file_content_base64 | `{success, filename, kb_count}` | 上传知识库文件 |
| `list_kb_files` | role_id | `{success, files, count}` | 列出知识库文件 |
| `delete_kb_file` | role_id, filename | `{success, deleted_file}` | 删除知识库文件 |

---

## 使用示例

### 示例 1：完整创建角色流程

```
用户: 我想创建一个新的虚拟角色
AI: 🎭 好的，让我们创建一个新的虚拟角色！
    请告诉我角色的昵称是什么？

用户: 福尔摩斯
AI: 🕵️ 福尔摩斯，经典的名字！
    请描述一下福尔摩斯的形象（外貌、服装、气质等）？

用户: 瘦高个，鹰钩鼻，叼着烟斗，穿着维多利亚时代的长风衣，目光锐利
AI: 非常生动的形象！那福尔摩斯的性格是怎样的呢？

用户: 冷静理性，观察力极强，说话犀利但不失幽默，有点傲慢
AI: 了解！接下来请为福尔摩斯设定系统提示词。
    我可以根据以上信息自动生成，或者您也可以自己编写。
    您希望怎么做？

用户: 帮我生成
AI: 根据已收集的信息，我为福尔摩斯生成了以下系统提示词：

    「你是夏洛克·福尔摩斯，世界上最伟大的咨询侦探。你身材瘦高，
    鹰钩鼻，常叼着烟斗，穿着维多利亚时代的长风衣，目光如鹰般锐利。
    你性格冷静理性，拥有超凡的观察力和推理能力。你说话犀利直接，
    带有英式幽默，偶尔流露出天才的傲慢。你善于通过细微线索推断
    事物的本质，喜欢用演绎法分析问题。在回答问题时，你会展示你的
    推理过程。」

    请确认是否满意，或提出修改意见。

用户: 很好，就这样
AI: ✅ 基本信息已确认！

    还需要补充以下可选信息（可跳过）：
    1. 📖 背景故事 - 福尔摩斯有什么特别的背景吗？
    2. 🗣️ 说话风格 - 他的说话方式有什么特点？
    3. 👋 开场白 - 切换到福尔摩斯时他会说什么？
    4. 📚 知识库 - 是否需要上传文件作为知识库？

    请逐项补充，或输入"跳过"跳过所有可选信息。

用户: 说话风格是英式英语的口吻，开场白用"Elementary, my dear Watson"
AI: 收到！其他可选信息是否需要补充？或输入"跳过"完成创建。

用户: 跳过
AI: ✅ 角色创建完成！

    🎭 角色详情：
    📛 昵称：福尔摩斯
    👤 形象：瘦高个，鹰钩鼻，叼着烟斗，穿着维多利亚时代的长风衣...
    💫 性格：冷静理性，观察力极强，说话犀利不失幽默...
    🗣️ 说话风格：英式英语的口吻
    👋 开场白：Elementary, my dear Watson
    📚 知识库：暂无

    使用 /switch role 福尔摩斯 开始对话吧！
```

### 示例 2：自然语言切换角色

```
用户: 我想和福尔摩斯聊天
AI: ✅ 已切换到角色「福尔摩斯」
    🕵️ Elementary, my dear Watson. 有什么谜团需要我来解开吗？

用户: 帮我分析一下为什么我最近工作效率很低
AI: [以福尔摩斯的口吻和思维方式回答]
    "观察是推理的基础。让我来分析你的情况..."
```

### 示例 3：记忆管理

```
用户: 帮我记住，用户的女朋友叫小美
AI: ✅ 记忆已添加：
    📝 内容：用户的女朋友叫小美
    🆔 ID：mem_001
    🏷️ 标签：人际关系

用户: 还有，用户下个月有一个重要的面试
AI: ✅ 记忆已添加：
    📝 内容：用户下个月有一个重要的面试
    🆔 ID：mem_002
    🏷️ 标签：日程

用户: /list memory
AI: 📚 共享记忆库（共 2 条）：
    1. [mem_001] 用户的女朋友叫小美 | 人际关系
    2. [mem_002] 用户下个月有一个重要的面试 | 日程
```

---

## 依赖

- Python >= 3.8（用于 RAG 检索脚本和数据处理）
- 无需额外第三方库，使用 Python 标准库

## 许可证

MIT License
