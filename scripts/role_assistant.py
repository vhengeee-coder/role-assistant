import argparse
import json
import sys
import os
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from data_manager import (
    init_data, load_roles, save_roles, load_memory, save_memory,
    add_role, modify_role, delete_role, switch_role,
    find_role_by_nickname, get_active_role, list_roles,
    add_memory, modify_memory, delete_memory, list_memories, search_memories, get_all_memories_text,
    add_kb_file, list_kb_files, delete_kb_file,
    KB_DIR, ROLES_FILE, MEMORY_FILE
)
from rag_search import search_relevant_chunks, load_knowledge_base

SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def ensure_init():
    if not os.path.exists(ROLES_FILE) or not os.path.exists(MEMORY_FILE):
        init_data()


def cmd_init(args):
    init_data()
    return {"success": True, "message": "数据初始化完成"}


def cmd_role_add(args):
    data = {}
    if args.json:
        data = json.loads(args.json)
    else:
        data = {
            "nickname": args.nickname,
            "avatar": args.avatar or "",
            "personality": args.personality or "",
            "system_prompt": args.system_prompt or "",
            "speaking_style": args.speaking_style or "",
            "background_story": args.background_story or "",
            "greeting": args.greeting or "",
            "prohibited_words": args.prohibited_words.split(",") if args.prohibited_words else [],
            "tags": args.tags.split(",") if args.tags else []
        }
    
    if not data.get("nickname"):
        return {"success": False, "error": "昵称是必填项"}
    if not data.get("avatar"):
        return {"success": False, "error": "形象是必填项"}
    if not data.get("personality"):
        return {"success": False, "error": "性格是必填项"}
    if not data.get("system_prompt"):
        return {"success": False, "error": "系统提示词是必填项"}
    
    result = add_role(
        nickname=data["nickname"],
        avatar=data["avatar"],
        personality=data["personality"],
        system_prompt=data["system_prompt"],
        speaking_style=data.get("speaking_style", ""),
        background_story=data.get("background_story", ""),
        greeting=data.get("greeting", ""),
        prohibited_words=data.get("prohibited_words", []),
        tags=data.get("tags", [])
    )
    
    if result["success"] and args.auto_switch:
        switch_role(result["role"]["id"])
        result["auto_switched"] = True
    
    return result


def cmd_role_switch(args):
    ensure_init()
    role = None
    if args.id:
        data = load_roles()
        role = data["roles"].get(args.id)
    elif args.name:
        role = find_role_by_nickname(args.name)
    
    if not role:
        data = load_roles()
        available = [r["nickname"] for r in data["roles"].values()]
        return {"success": False, "error": f"角色不存在", "available_roles": available}
    
    result = switch_role(role["id"])
    if result["success"]:
        result["greeting"] = result["active_role"].get("greeting", f"你好，我是{result['active_role']['nickname']}！")
    return result


def cmd_role_modify(args):
    ensure_init()
    role = None
    if args.id:
        data = load_roles()
        role = data["roles"].get(args.id)
    elif args.name:
        role = find_role_by_nickname(args.name)
    
    if not role:
        return {"success": False, "error": "角色不存在"}
    
    kwargs = {}
    if args.json:
        kwargs = json.loads(args.json)
    else:
        if args.nickname:
            kwargs["nickname"] = args.nickname
        if args.avatar:
            kwargs["avatar"] = args.avatar
        if args.personality:
            kwargs["personality"] = args.personality
        if args.system_prompt:
            kwargs["system_prompt"] = args.system_prompt
        if args.speaking_style:
            kwargs["speaking_style"] = args.speaking_style
        if args.background_story:
            kwargs["background_story"] = args.background_story
        if args.greeting:
            kwargs["greeting"] = args.greeting
    
    return modify_role(role["id"], **kwargs)


def cmd_role_delete(args):
    ensure_init()
    role = None
    if args.id:
        data = load_roles()
        role = data["roles"].get(args.id)
    elif args.name:
        role = find_role_by_nickname(args.name)
    
    if not role:
        return {"success": False, "error": "角色不存在"}
    
    return delete_role(role["id"])


def cmd_role_list(args):
    ensure_init()
    result = list_roles()
    if not args.verbose:
        simplified = []
        for r in result["roles"]:
            simplified.append({
                "id": r["id"],
                "nickname": r["nickname"],
                "avatar": r["avatar"][:50] + "..." if len(r.get("avatar", "")) > 50 else r.get("avatar", ""),
                "personality": r["personality"][:50] + "..." if len(r.get("personality", "")) > 50 else r.get("personality", ""),
                "tags": r.get("tags", [])
            })
        result["roles"] = simplified
    return result


def cmd_role_get(args):
    ensure_init()
    role = None
    if args.id:
        data = load_roles()
        role = data["roles"].get(args.id)
    elif args.name:
        role = find_role_by_nickname(args.name)
    else:
        role = get_active_role()
    
    if not role:
        return {"success": False, "error": "角色不存在"}
    
    return {"success": True, "role": role}


def cmd_role_active(args):
    ensure_init()
    role = get_active_role()
    if not role:
        return {"success": True, "message": "当前没有活跃角色", "active_role": None}
    return {"success": True, "active_role": role}


def cmd_memory_add(args):
    ensure_init()
    tags = args.tags.split(",") if args.tags else []
    return add_memory(content=args.content, tags=tags, source=args.source or "")


def cmd_memory_list(args):
    ensure_init()
    result = list_memories()
    if args.limit:
        result["memories"] = result["memories"][-args.limit:]
        result["showing"] = f"最近 {args.limit} 条"
    return result


def cmd_memory_search(args):
    ensure_init()
    return search_memories(args.keyword)


def cmd_memory_modify(args):
    ensure_init()
    tags = args.tags.split(",") if args.tags else None
    return modify_memory(args.id, content=args.content, tags=tags)


def cmd_memory_delete(args):
    ensure_init()
    return delete_memory(args.id)


def cmd_memory_text(args):
    ensure_init()
    return {"text": get_all_memories_text()}


def cmd_kb_upload(args):
    ensure_init()
    import base64
    
    active = get_active_role()
    if not active:
        return {"success": False, "error": "请先切换到一个角色"}
    
    role_id = args.role_id or active["id"]
    
    if args.file:
        if not os.path.exists(args.file):
            return {"success": False, "error": f"文件不存在: {args.file}"}
        with open(args.file, "rb") as f:
            content = base64.b64encode(f.read()).decode()
        filename = os.path.basename(args.file)
    elif args.content and args.filename:
        content = base64.b64encode(args.content.encode("utf-8")).decode()
        filename = args.filename
    else:
        return {"success": False, "error": "请提供 --file 或 --content + --filename"}
    
    return add_kb_file(role_id, filename, content)


def cmd_kb_list(args):
    ensure_init()
    active = get_active_role()
    if not active:
        return {"success": False, "error": "请先切换到一个角色"}
    
    role_id = args.role_id or active["id"]
    return list_kb_files(role_id)


def cmd_kb_delete(args):
    ensure_init()
    active = get_active_role()
    if not active:
        return {"success": False, "error": "请先切换到一个角色"}
    
    role_id = args.role_id or active["id"]
    return delete_kb_file(role_id, args.filename)


def cmd_kb_search(args):
    ensure_init()
    active = get_active_role()
    if not active:
        return {"success": False, "error": "请先切换到一个角色"}
    
    role_id = args.role_id or active["id"]
    kb_dir = os.path.join(KB_DIR, role_id)
    
    if not os.path.exists(kb_dir):
        return {"success": True, "results": [], "message": "知识库为空"}
    
    chunks, source_map = load_knowledge_base(kb_dir)
    if not chunks:
        return {"success": True, "results": [], "message": "知识库为空"}
    
    results = search_relevant_chunks(args.query, chunks, top_k=args.top_k or 3)
    for r in results:
        for idx, chunk in enumerate(chunks):
            if chunk.strip() == r["content"]:
                r["source"] = source_map.get(idx, "unknown")
                break
    
    return {"success": True, "query": args.query, "results": results}


def cmd_chat_prompt(args):
    ensure_init()
    role = get_active_role()
    if not role:
        return {"success": False, "error": "请先切换到一个角色"}
    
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
    
    if args.query:
        kb_dir = os.path.join(KB_DIR, role['id'])
        if os.path.exists(kb_dir):
            chunks, _ = load_knowledge_base(kb_dir)
            if chunks:
                results = search_relevant_chunks(args.query, chunks, top_k=3)
                if results:
                    kb_text = "\n".join([f"- {r['content']}" for r in results])
                    prompt_parts.append(f"## 相关知识库内容\n{kb_text}")
    
    memories_text = get_all_memories_text()
    if memories_text:
        prompt_parts.append(f"## 共享记忆\n{memories_text}")
    
    return {
        "success": True,
        "role": role["nickname"],
        "prompt": "\n\n".join(prompt_parts)
    }


def main():
    parser = argparse.ArgumentParser(description="Role Assistant - 虚拟角色助手管理工具")
    subparsers = parser.add_subparsers(dest="command", help="可用命令")
    
    subparsers.add_parser("init", help="初始化数据")
    
    role_parser = subparsers.add_parser("role", help="角色管理")
    role_sub = role_parser.add_subparsers(dest="action", help="角色操作")
    
    add_p = role_sub.add_parser("add", help="添加角色")
    add_p.add_argument("--nickname", help="角色昵称")
    add_p.add_argument("--avatar", help="角色形象")
    add_p.add_argument("--personality", help="性格特征")
    add_p.add_argument("--system-prompt", help="系统提示词")
    add_p.add_argument("--speaking-style", help="说话风格")
    add_p.add_argument("--background-story", help="背景故事")
    add_p.add_argument("--greeting", help="开场白")
    add_p.add_argument("--prohibited-words", help="禁用词，逗号分隔")
    add_p.add_argument("--tags", help="标签，逗号分隔")
    add_p.add_argument("--json", help="JSON 格式的角色数据")
    add_p.add_argument("--auto-switch", action="store_true", help="创建后自动切换")
    
    switch_p = role_sub.add_parser("switch", help="切换角色")
    switch_p.add_argument("--id", help="角色 ID")
    switch_p.add_argument("--name", help="角色昵称")
    
    modify_p = role_sub.add_parser("modify", help="修改角色")
    modify_p.add_argument("--id", help="角色 ID")
    modify_p.add_argument("--name", help="角色昵称")
    modify_p.add_argument("--nickname", help="新昵称")
    modify_p.add_argument("--avatar", help="新形象")
    modify_p.add_argument("--personality", help="新性格")
    modify_p.add_argument("--system-prompt", help="新系统提示词")
    modify_p.add_argument("--speaking-style", help="新说话风格")
    modify_p.add_argument("--background-story", help="新背景故事")
    modify_p.add_argument("--greeting", help="新开场白")
    modify_p.add_argument("--json", help="JSON 格式的修改数据")
    
    delete_p = role_sub.add_parser("delete", help="删除角色")
    delete_p.add_argument("--id", help="角色 ID")
    delete_p.add_argument("--name", help="角色昵称")
    
    list_p = role_sub.add_parser("list", help="列出角色")
    list_p.add_argument("--verbose", action="store_true", help="显示详细信息")
    
    get_p = role_sub.add_parser("get", help="获取角色详情")
    get_p.add_argument("--id", help="角色 ID")
    get_p.add_argument("--name", help="角色昵称")
    
    role_sub.add_parser("active", help="获取当前活跃角色")
    
    mem_parser = subparsers.add_parser("memory", help="记忆管理")
    mem_sub = mem_parser.add_subparsers(dest="action", help="记忆操作")
    
    mem_add = mem_sub.add_parser("add", help="添加记忆")
    mem_add.add_argument("content", help="记忆内容")
    mem_add.add_argument("--tags", help="标签，逗号分隔")
    mem_add.add_argument("--source", help="来源")
    
    mem_list = mem_sub.add_parser("list", help="列出记忆")
    mem_list.add_argument("--limit", type=int, help="显示最近 N 条")
    
    mem_search = mem_sub.add_parser("search", help="搜索记忆")
    mem_search.add_argument("keyword", help="搜索关键词")
    
    mem_modify = mem_sub.add_parser("modify", help="修改记忆")
    mem_modify.add_argument("id", help="记忆 ID")
    mem_modify.add_argument("content", help="新内容")
    mem_modify.add_argument("--tags", help="新标签，逗号分隔")
    
    mem_delete = mem_sub.add_parser("delete", help="删除记忆")
    mem_delete.add_argument("id", help="记忆 ID")
    
    mem_sub.add_parser("text", help="获取所有记忆的文本格式")
    
    kb_parser = subparsers.add_parser("kb", help="知识库管理")
    kb_subparsers = kb_parser.add_subparsers(dest="action", help="知识库操作")
    
    kb_upload = kb_subparsers.add_parser("upload", help="上传知识库文件")
    kb_upload.add_argument("--file", help="本地文件路径")
    kb_upload.add_argument("--filename", help="文件名（与 --content 配合使用）")
    kb_upload.add_argument("--content", help="文件内容（与 --filename 配合使用）")
    kb_upload.add_argument("--role-id", help="角色 ID（默认使用当前活跃角色）")
    
    kb_list_p = kb_subparsers.add_parser("list", help="列出知识库文件")
    kb_list_p.add_argument("--role-id", help="角色 ID")
    
    kb_delete_p = kb_subparsers.add_parser("delete", help="删除知识库文件")
    kb_delete_p.add_argument("filename", help="文件名")
    kb_delete_p.add_argument("--role-id", help="角色 ID")
    
    kb_search_p = kb_subparsers.add_parser("search", help="搜索知识库")
    kb_search_p.add_argument("query", help="搜索查询")
    kb_search_p.add_argument("--role-id", help="角色 ID")
    kb_search_p.add_argument("--top-k", type=int, default=3, help="返回结果数")
    
    chat_parser = subparsers.add_parser("chat", help="对话相关")
    chat_subparsers = chat_parser.add_subparsers(dest="action", help="对话操作")
    
    chat_prompt = chat_subparsers.add_parser("prompt", help="生成角色对话 prompt")
    chat_prompt.add_argument("--query", help="用户查询（用于 RAG 检索）")
    
    args = parser.parse_args()
    
    commands = {
        "init": cmd_init,
        "role": {
            "add": cmd_role_add,
            "switch": cmd_role_switch,
            "modify": cmd_role_modify,
            "delete": cmd_role_delete,
            "list": cmd_role_list,
            "get": cmd_role_get,
            "active": cmd_role_active
        },
        "memory": {
            "add": cmd_memory_add,
            "list": cmd_memory_list,
            "search": cmd_memory_search,
            "modify": cmd_memory_modify,
            "delete": cmd_memory_delete,
            "text": cmd_memory_text
        },
        "kb": {
            "upload": cmd_kb_upload,
            "list": cmd_kb_list,
            "delete": cmd_kb_delete,
            "search": cmd_kb_search
        },
        "chat": {
            "prompt": cmd_chat_prompt
        }
    }
    
    try:
        if not args.command:
            parser.print_help()
            return
        
        if args.command == "init":
            result = cmd_init(args)
        elif args.command in ["role", "memory", "kb", "chat"]:
            action = getattr(args, "action", None)
            if not action:
                if args.command == "role":
                    role_parser.print_help()
                elif args.command == "memory":
                    mem_parser.print_help()
                elif args.command == "kb":
                    kb_parser.print_help()
                elif args.command == "chat":
                    chat_parser.print_help()
                return
            
            cmd_func = commands[args.command].get(action)
            if cmd_func:
                result = cmd_func(args)
            else:
                result = {"success": False, "error": f"未知操作: {action}"}
        else:
            result = {"success": False, "error": f"未知命令: {args.command}"}
        
        print(json.dumps(result, ensure_ascii=False, indent=2))
    
    except Exception as e:
        print(json.dumps({"success": False, "error": str(e)}, ensure_ascii=False, indent=2))
        sys.exit(1)


if __name__ == "__main__":
    main()
