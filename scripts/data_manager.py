import json
import os
import sys
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(SKILL_DIR, "data")
ROLES_FILE = os.path.join(DATA_DIR, "roles.json")
MEMORY_FILE = os.path.join(DATA_DIR, "memory.json")
KB_DIR = os.path.join(DATA_DIR, "knowledge_bases")


def ensure_dirs():
    os.makedirs(DATA_DIR, exist_ok=True)
    os.makedirs(KB_DIR, exist_ok=True)


def init_data():
    ensure_dirs()
    if not os.path.exists(ROLES_FILE):
        save_roles({"active_role_id": None, "roles": {}})
    if not os.path.exists(MEMORY_FILE):
        save_memory({"memories": []})
    return {"success": True, "message": "数据初始化完成"}


def load_roles():
    ensure_dirs()
    if not os.path.exists(ROLES_FILE):
        save_roles({"active_role_id": None, "roles": {}})
    with open(ROLES_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_roles(data):
    ensure_dirs()
    with open(ROLES_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def load_memory():
    ensure_dirs()
    if not os.path.exists(MEMORY_FILE):
        save_memory({"memories": []})
    with open(MEMORY_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_memory(data):
    ensure_dirs()
    with open(MEMORY_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def now_iso():
    return datetime.now(timezone.utc).isoformat()


def gen_id(prefix):
    return f"{prefix}_{int(time.time())}_{uuid.uuid4().hex[:6]}"


def add_role(nickname, avatar, personality, system_prompt,
             speaking_style="", background_story="", greeting="",
             prohibited_words=None, tags=None):
    data = load_roles()
    role_id = gen_id("role")
    ts = now_iso()

    for r in data["roles"].values():
        if r["nickname"] == nickname:
            return {"success": False, "error": f"角色昵称「{nickname}」已存在", "existing_role_id": r["id"]}

    role = {
        "id": role_id,
        "nickname": nickname,
        "avatar": avatar,
        "personality": personality,
        "speaking_style": speaking_style,
        "system_prompt": system_prompt,
        "background_story": background_story,
        "greeting": greeting,
        "prohibited_words": prohibited_words or [],
        "knowledge_base_files": [],
        "tags": tags or [],
        "created_at": ts,
        "updated_at": ts
    }

    data["roles"][role_id] = role
    os.makedirs(os.path.join(KB_DIR, role_id), exist_ok=True)
    save_roles(data)
    return {"success": True, "role": role}


def modify_role(role_id, **kwargs):
    data = load_roles()
    if role_id not in data["roles"]:
        return {"success": False, "error": f"角色ID「{role_id}」不存在"}

    role = data["roles"][role_id]
    for key, value in kwargs.items():
        if key in role and key not in ("id", "created_at"):
            role[key] = value

    role["updated_at"] = now_iso()
    data["roles"][role_id] = role
    save_roles(data)
    return {"success": True, "role": role}


def find_role_by_nickname(nickname):
    data = load_roles()
    for role in data["roles"].values():
        if role["nickname"] == nickname:
            return role
    return None


def delete_role(role_id):
    data = load_roles()
    if role_id not in data["roles"]:
        return {"success": False, "error": f"角色ID「{role_id}」不存在"}

    role = data["roles"].pop(role_id)
    if data["active_role_id"] == role_id:
        data["active_role_id"] = None

    import shutil
    role_kb_dir = os.path.join(KB_DIR, role_id)
    if os.path.exists(role_kb_dir):
        shutil.rmtree(role_kb_dir)

    save_roles(data)
    return {"success": True, "deleted_role": role}


def switch_role(role_id):
    data = load_roles()
    if role_id not in data["roles"]:
        return {"success": False, "error": f"角色ID「{role_id}」不存在"}

    data["active_role_id"] = role_id
    save_roles(data)
    return {"success": True, "active_role": data["roles"][role_id]}


def get_active_role():
    data = load_roles()
    if not data["active_role_id"]:
        return None
    return data["roles"].get(data["active_role_id"])


def list_roles():
    data = load_roles()
    roles = list(data["roles"].values())
    return {
        "active_role_id": data["active_role_id"],
        "roles": roles,
        "count": len(roles)
    }


def add_memory(content, tags=None, source=""):
    data = load_memory()
    mem_id = gen_id("mem")
    ts = now_iso()

    memory = {
        "id": mem_id,
        "content": content,
        "tags": tags or [],
        "source": source,
        "created_at": ts,
        "updated_at": ts
    }

    data["memories"].append(memory)
    save_memory(data)
    return {"success": True, "memory": memory}


def modify_memory(mem_id, content=None, tags=None):
    data = load_memory()
    for i, mem in enumerate(data["memories"]):
        if mem["id"] == mem_id:
            if content is not None:
                mem["content"] = content
            if tags is not None:
                mem["tags"] = tags
            mem["updated_at"] = now_iso()
            data["memories"][i] = mem
            save_memory(data)
            return {"success": True, "memory": mem}
    return {"success": False, "error": f"记忆ID「{mem_id}」不存在"}


def delete_memory(mem_id):
    data = load_memory()
    for i, mem in enumerate(data["memories"]):
        if mem["id"] == mem_id:
            removed = data["memories"].pop(i)
            save_memory(data)
            return {"success": True, "deleted_memory": removed}
    return {"success": False, "error": f"记忆ID「{mem_id}」不存在"}


def list_memories():
    data = load_memory()
    return {"memories": data["memories"], "count": len(data["memories"])}


def search_memories(keyword):
    data = load_memory()
    results = []
    for mem in data["memories"]:
        if keyword.lower() in mem["content"].lower():
            results.append(mem)
        elif any(keyword.lower() in tag.lower() for tag in mem.get("tags", [])):
            results.append(mem)
    return {"keyword": keyword, "results": results, "count": len(results)}


def get_all_memories_text():
    data = load_memory()
    if not data["memories"]:
        return ""
    lines = [f"- {m['content']}" for m in data["memories"]]
    return "\n".join(lines)


def add_kb_file(role_id, filename, file_content_base64):
    import base64
    data = load_roles()
    if role_id not in data["roles"]:
        return {"success": False, "error": f"角色ID「{role_id}」不存在"}

    role = data["roles"][role_id]
    role_kb_dir = os.path.join(KB_DIR, role_id)
    os.makedirs(role_kb_dir, exist_ok=True)

    filepath = os.path.join(role_kb_dir, filename)
    with open(filepath, "wb") as f:
        f.write(base64.b64decode(file_content_base64))

    if filename not in role["knowledge_base_files"]:
        role["knowledge_base_files"].append(filename)
    role["updated_at"] = now_iso()
    data["roles"][role_id] = role
    save_roles(data)

    return {"success": True, "filename": filename, "kb_count": len(role["knowledge_base_files"])}


def list_kb_files(role_id):
    data = load_roles()
    if role_id not in data["roles"]:
        return {"success": False, "error": f"角色ID「{role_id}」不存在"}

    role = data["roles"][role_id]
    files_info = []
    role_kb_dir = os.path.join(KB_DIR, role_id)
    for fname in role.get("knowledge_base_files", []):
        fpath = os.path.join(role_kb_dir, fname)
        size = os.path.getsize(fpath) if os.path.exists(fpath) else 0
        files_info.append({"name": fname, "size_bytes": size})

    return {"success": True, "files": files_info, "count": len(files_info)}


def delete_kb_file(role_id, filename):
    data = load_roles()
    if role_id not in data["roles"]:
        return {"success": False, "error": f"角色ID「{role_id}」不存在"}

    role = data["roles"][role_id]
    if filename not in role.get("knowledge_base_files", []):
        return {"success": False, "error": f"文件「{filename}」不在该角色的知识库中"}

    filepath = os.path.join(KB_DIR, role_id, filename)
    if os.path.exists(filepath):
        os.remove(filepath)

    role["knowledge_base_files"].remove(filename)
    role["updated_at"] = now_iso()
    data["roles"][role_id] = role
    save_roles(data)

    return {"success": True, "deleted_file": filename}


def main():
    if len(sys.argv) < 2:
        print(json.dumps({"error": "Usage: data_manager.py <command> [args...]"}, ensure_ascii=False))
        sys.exit(1)

    command = sys.argv[1]

    commands = {
        "init": lambda: (ensure_dirs(), save_roles({"active_role_id": None, "roles": {}}), save_memory({"memories": []}), {"success": True, "message": "Data initialized"}),
        "list_roles": lambda: list_roles(),
        "get_active": lambda: get_active_role() or {"message": "No active role"},
        "list_memories": lambda: list_memories(),
        "get_memories_text": lambda: {"text": get_all_memories_text()},
    }

    if command in commands:
        result = commands[command]()
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(json.dumps({"error": f"Unknown command: {command}"}, ensure_ascii=False))
        sys.exit(1)


if __name__ == "__main__":
    main()
