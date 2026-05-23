import argparse
import json
import math
import os
import re
import sys
from collections import Counter
from pathlib import Path


def read_file(filepath):
    ext = os.path.splitext(filepath)[1].lower()
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            return f.read()
    except UnicodeDecodeError:
        try:
            with open(filepath, "r", encoding="gbk") as f:
                return f.read()
        except Exception:
            return ""


def tokenize(text):
    text = text.lower()
    cjk = re.findall(r'[\u4e00-\u9fff]', text)
    english_words = re.findall(r'[a-z]+', text)
    tokens = []
    for i in range(len(cjk) - 1):
        tokens.append(cjk[i] + cjk[i + 1])
    tokens.extend(english_words)
    return tokens


def split_into_chunks(text, chunk_size=500, overlap=50):
    if not text.strip():
        return []
    
    paragraphs = re.split(r'\n\s*\n', text)
    chunks = []
    current_chunk = ""
    
    for para in paragraphs:
        para = para.strip()
        if not para:
            continue
        
        if len(current_chunk) + len(para) <= chunk_size:
            current_chunk += ("\n\n" if current_chunk else "") + para
        else:
            if current_chunk:
                chunks.append(current_chunk)
            if len(para) > chunk_size:
                sentences = re.split(r'(?<=[。！？.!?\n])', para)
                sub_chunk = ""
                for sent in sentences:
                    if len(sub_chunk) + len(sent) <= chunk_size:
                        sub_chunk += sent
                    else:
                        if sub_chunk:
                            chunks.append(sub_chunk)
                        sub_chunk = sent
                if sub_chunk:
                    current_chunk = sub_chunk
                else:
                    current_chunk = ""
            else:
                current_chunk = para
    
    if current_chunk:
        chunks.append(current_chunk)
    
    if overlap > 0 and len(chunks) > 1:
        overlapped_chunks = [chunks[0]]
        for i in range(1, len(chunks)):
            prev_tail = chunks[i - 1][-overlap:] if len(chunks[i - 1]) > overlap else chunks[i - 1]
            overlapped_chunks.append(prev_tail + chunks[i])
        chunks = overlapped_chunks
    
    return chunks


def compute_tfidf_scores(query_tokens, chunks_tokens, all_tokens):
    idf = {}
    total_chunks = len(chunks_tokens)
    token_doc_count = Counter()
    
    for chunk_tokens in chunks_tokens:
        unique_tokens = set(chunk_tokens)
        for token in unique_tokens:
            token_doc_count[token] += 1
    
    for token in set(query_tokens):
        df = token_doc_count.get(token, 0)
        idf[token] = math.log((total_chunks + 1) / (df + 1)) + 1
    
    scores = []
    for i, chunk_tokens in enumerate(chunks_tokens):
        tf = Counter(chunk_tokens)
        chunk_len = len(chunk_tokens) if chunk_tokens else 1
        
        score = 0.0
        for qt in query_tokens:
            tf_val = tf.get(qt, 0) / chunk_len
            idf_val = idf.get(qt, 0)
            score += tf_val * idf_val
        
        bigram_matches = 0
        for qi in range(len(query_tokens) - 1):
            bigram = query_tokens[qi] + query_tokens[qi + 1]
            chunk_text = "".join(chunk_tokens)
            if bigram in chunk_text:
                bigram_matches += 1
        
        score += bigram_matches * 0.5
        scores.append((i, score))
    
    return scores


def search_relevant_chunks(query, chunks, top_k=3):
    if not chunks:
        return []
    
    query_tokens = tokenize(query)
    if not query_tokens:
        return chunks[:top_k]
    
    chunks_tokens = [tokenize(chunk) for chunk in chunks]
    all_tokens = set()
    for ct in chunks_tokens:
        all_tokens.update(ct)
    all_tokens.update(query_tokens)
    
    scores = compute_tfidf_scores(query_tokens, chunks_tokens, all_tokens)
    scores.sort(key=lambda x: x[1], reverse=True)
    
    results = []
    seen_content = set()
    for idx, score in scores[:top_k * 2]:
        content = chunks[idx].strip()
        content_hash = hash(content[:100])
        if content_hash not in seen_content and score > 0:
            seen_content.add(content_hash)
            results.append({
                "content": content,
                "score": round(score, 4)
            })
            if len(results) >= top_k:
                break
    
    return results


def load_knowledge_base(kb_dir):
    chunks = []
    source_map = {}
    
    if not os.path.exists(kb_dir):
        return chunks, source_map
    
    supported_exts = {".txt", ".md", ".json", ".csv", ".log", ".py", ".js", ".html", ".xml"}
    
    for filename in os.listdir(kb_dir):
        filepath = os.path.join(kb_dir, filename)
        if not os.path.isfile(filepath):
            continue
        
        ext = os.path.splitext(filename)[1].lower()
        if ext not in supported_exts:
            continue
        
        content = read_file(filepath)
        if not content.strip():
            continue
        
        file_chunks = split_into_chunks(content)
        for i, chunk in enumerate(file_chunks):
            chunk_id = len(chunks)
            chunks.append(chunk)
            source_map[chunk_id] = filename
    
    return chunks, source_map


def main():
    parser = argparse.ArgumentParser(description="RAG Knowledge Base Search")
    parser.add_argument("--query", required=True, help="Search query")
    parser.add_argument("--kb-dir", required=True, help="Knowledge base directory path")
    parser.add_argument("--top-k", type=int, default=3, help="Number of results to return")
    parser.add_argument("--format", choices=["json", "text"], default="json", help="Output format")
    
    args = parser.parse_args()
    
    if not os.path.exists(args.kb_dir):
        result = {"results": [], "error": f"Knowledge base directory not found: {args.kb_dir}"}
        print(json.dumps(result, ensure_ascii=False, indent=2))
        sys.exit(0)
    
    chunks, source_map = load_knowledge_base(args.kb_dir)
    
    if not chunks:
        result = {"results": [], "message": "Knowledge base is empty"}
        print(json.dumps(result, ensure_ascii=False, indent=2))
        sys.exit(0)
    
    search_results = search_relevant_chunks(args.query, chunks, top_k=args.top_k)
    
    for r in search_results:
        for chunk_id, content in enumerate(chunks):
            if content.strip() == r["content"]:
                r["source"] = source_map.get(chunk_id, "unknown")
                break
    
    if args.format == "json":
        output = {"query": args.query, "results": search_results}
        print(json.dumps(output, ensure_ascii=False, indent=2))
    else:
        if not search_results:
            print("No relevant content found.")
        else:
            for i, r in enumerate(search_results, 1):
                print(f"--- Result {i} (score: {r['score']}, source: {r.get('source', 'unknown')}) ---")
                print(r["content"])
                print()


if __name__ == "__main__":
    main()
