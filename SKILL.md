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

## ⚡ 快速命令参考（AI 必读）

**所有操作都通过 `scripts/role_assistant.py` 脚本执行。**

### 初始化
```bash
python scripts/role_assistant.py init
```

### 角色管理
```bash
# 添加角色（使用 JSON 格式）
python scripts/role_assistant.py role add --json '{"nickname":"小雨","avatar":"...","personality":"...","system_prompt":"..."}'

# 添加角色（使用参数）
python scripts/role_assistant.py role add --nickname "小雨" --avatar "..." --personality "..." --system-prompt "..."

# 切换角色
python scripts/role_assistant.py role switch --name "小雨"

# 列出所有角色
python scripts/role_assistant.py role list

# 获取当前活跃角色
python scripts/role_assistant.py role active

# 获取角色详情
python scripts/role_assistant.py role get --name "小雨"

# 修改角色
python scripts/role_assistant.py role modify --name "小雨" --personality "新的性格"

# 删除角色
python scripts/role_assistant.py role delete --name "小雨"
```

### 记忆管理
```bash
# 添加记忆
python scripts/role_assistant.py memory add "用户喜欢喝咖啡"

# 列出记忆
python scripts/role_assistant.py memory list

# 搜索记忆
python scripts/role_assistant.py memory search "咖啡"

# 删除记忆
python scripts/role_assistant.py memory delete "mem_xxx"

# 获取所有记忆文本（用于注入 prompt）
python scripts/role_assistant.py memory text
```

### 知识库管理
```bash
# 上传知识库文件
python scripts/role_assistant.py kb upload --file "path/to/file.txt"

# 列出知识库文件
python scripts/role_assistant.py kb list

# 搜索知识库
python scripts/role_assistant.py kb search "搜索内容"

# 删除知识库文件
python scripts/role_assistant.py kb delete "filename.txt"
```

### 生成对话 Prompt
```bash
# 生成角色对话 prompt（自动注入记忆和知识库）
python scripts/role_assistant.py chat prompt --query "用户的问题"
```

**重要提示：**
- 所有命令都返回 JSON 格式的结果
- 使用 `--help` 查看详细参数说明
- 首次使用必须运行 `init` 命令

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

```bash
python scripts/role_assistant.py init
```

### 流程二：新增角色（交互式追问）

新增角色采用**分步追问**模式，收集完所有信息后执行：

```bash
python scripts/role_assistant.py role add --json '{"nickname":"小雨","avatar":"穿着蓝色连衣裙的少女，长发飘飘","personality":"温柔体贴，有点害羞","system_prompt":"你是一个名叫小雨的少女...","speaking_style":"轻声细语","greeting":"你好呀，我是小雨~"}' --auto-switch
```

**追问流程：**
1. 先收集必填信息：昵称、形象、性格、系统提示词
2. 再询问可选信息：说话风格、背景故事、开场白（可跳过）
3. 最后执行命令保存角色

### 流程三：切换角色

```bash
python scripts/role_assistant.py role switch --name "小雨"
```

切换后生成对话 prompt：

```bash
python scripts/role_assistant.py chat prompt --query "用户的问题"
```

### 流程四：修改角色

```bash
python scripts/role_assistant.py role modify --name "小雨" --personality "新的性格描述"
```

### 流程五：删除角色

```bash
python scripts/role_assistant.py role delete --name "小雨"
```

### 流程六：记忆库管理

```bash
# 添加记忆
python scripts/role_assistant.py memory add "用户喜欢喝咖啡" --tags "偏好,饮食"

# 列出记忆
python scripts/role_assistant.py memory list

# 搜索记忆
python scripts/role_assistant.py memory search "咖啡"

# 删除记忆
python scripts/role_assistant.py memory delete "mem_xxx"
```

### 流程七：知识库管理与 RAG 检索

```bash
# 上传知识库文件
python scripts/role_assistant.py kb upload --file "path/to/file.txt"

# 列出知识库文件
python scripts/role_assistant.py kb list

# 搜索知识库
python scripts/role_assistant.py kb search "搜索内容"

# 删除知识库文件
python scripts/role_assistant.py kb delete "filename.txt"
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

**由于 Trae 的安全限制，skill 目录下的文件无法直接写入。所有数据操作必须通过 `scripts/role_assistant.py` 脚本执行。**

### 为什么必须使用脚本？

Trae 的安全策略限制了对 skill 目录的直接文件写入操作。因此：

1. **所有操作**：统一通过 `role_assistant.py` 脚本执行
2. **返回格式**：所有命令返回 JSON 格式的结果
3. **无需手动编码**：脚本自动处理 base64 编码等细节

---

## 实现指南

### 快速命令参考

所有操作都通过 `scripts/role_assistant.py` 脚本执行，返回 JSON 格式结果。

#### 初始化
```bash
python scripts/role_assistant.py init
```

#### 角色管理
```bash
# 添加角色
python scripts/role_assistant.py role add --nickname "小雨" --avatar "..." --personality "..." --system-prompt "..."

# 切换角色
python scripts/role_assistant.py role switch --name "小雨"

# 列出角色
python scripts/role_assistant.py role list

# 获取当前活跃角色
python scripts/role_assistant.py role active

# 修改角色
python scripts/role_assistant.py role modify --name "小雨" --personality "新性格"

# 删除角色
python scripts/role_assistant.py role delete --name "小雨"
```

#### 记忆管理
```bash
# 添加记忆
python scripts/role_assistant.py memory add "记忆内容"

# 列出记忆
python scripts/role_assistant.py memory list

# 搜索记忆
python scripts/role_assistant.py memory search "关键词"

# 删除记忆
python scripts/role_assistant.py memory delete "mem_xxx"
```

#### 知识库管理
```bash
# 上传文件
python scripts/role_assistant.py kb upload --file "path/to/file.txt"

# 列出文件
python scripts/role_assistant.py kb list

# 搜索知识库
python scripts/role_assistant.py kb search "搜索内容"

# 删除文件
python scripts/role_assistant.py kb delete "filename.txt"
```

#### 生成对话 Prompt
```bash
# 生成角色对话 prompt（自动注入记忆和知识库）
python scripts/role_assistant.py chat prompt --query "用户的问题"
```

### 命令参考表

| 命令 | 说明 | 示例 |
|------|------|------|
| `init` | 初始化数据 | `python scripts/role_assistant.py init` |
| `role add` | 添加角色 | `python scripts/role_assistant.py role add --nickname "小雨" --avatar "..." --personality "..." --system-prompt "..."` |
| `role switch` | 切换角色 | `python scripts/role_assistant.py role switch --name "小雨"` |
| `role list` | 列出角色 | `python scripts/role_assistant.py role list` |
| `role active` | 获取当前角色 | `python scripts/role_assistant.py role active` |
| `role get` | 获取角色详情 | `python scripts/role_assistant.py role get --name "小雨"` |
| `role modify` | 修改角色 | `python scripts/role_assistant.py role modify --name "小雨" --personality "新性格"` |
| `role delete` | 删除角色 | `python scripts/role_assistant.py role delete --name "小雨"` |
| `memory add` | 添加记忆 | `python scripts/role_assistant.py memory add "记忆内容"` |
| `memory list` | 列出记忆 | `python scripts/role_assistant.py memory list` |
| `memory search` | 搜索记忆 | `python scripts/role_assistant.py memory search "关键词"` |
| `memory delete` | 删除记忆 | `python scripts/role_assistant.py memory delete "mem_xxx"` |
| `memory text` | 获取记忆文本 | `python scripts/role_assistant.py memory text` |
| `kb upload` | 上传知识库 | `python scripts/role_assistant.py kb upload --file "path/to/file.txt"` |
| `kb list` | 列出知识库 | `python scripts/role_assistant.py kb list` |
| `kb search` | 搜索知识库 | `python scripts/role_assistant.py kb search "搜索内容"` |
| `kb delete` | 删除知识库 | `python scripts/role_assistant.py kb delete "filename.txt"` |
| `chat prompt` | 生成对话 prompt | `python scripts/role_assistant.py chat prompt --query "用户问题"` |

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
