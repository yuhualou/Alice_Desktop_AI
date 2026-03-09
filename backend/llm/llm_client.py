import json
import os
import re
import time
import numpy as np
import faiss
import ollama


from Alice.settings import STATIC_DIR

class AnalyzeTalkContent:
    def __init__(self):
        self.model_name = "bge-m3"
        self.index_file = os.path.join(STATIC_DIR, 'data', "alice_integrated.index")
        self.talk_file = os.path.join(STATIC_DIR, 'data', 'alice_talk_faiss.json')
        self.logic_file = os.path.join(STATIC_DIR, 'data', 'rpg_logic_vdb.json')

        self.metadata = []
        self.index = None
        self.load_and_build()

    def get_vector(self, text):
        try:
            res = ollama.embeddings(model=self.model_name, prompt=text)
            vec = np.array(res['embedding']).astype('float32')
            norm = np.linalg.norm(vec)
            if norm > 0:
                vec = vec / norm
            return vec
        except Exception as e:
            print(f"向量化失败: {e}")
            return None

    def load_and_build(self):
        all_data = []

        for file_path, data_type in [(self.talk_file, 'talk'), (self.logic_file, 'logic')]:
            if os.path.exists(file_path):
                with open(file_path, 'r', encoding='utf-8') as f:
                    for item in json.load(f):
                        item['_type'] = data_type
                        all_data.append(item)

        self.metadata = all_data


        if not os.path.exists(self.index_file):
            print("[系统] 未找到索引文件，正在构建整合向量地图...")
            self._build_index()
        else:
            self.index = faiss.read_index(self.index_file)
            print("[系统] 整合向量索引加载成功。")

    def _build_index(self):
        embeddings = []
        for item in self.metadata:
            text_to_vec = item.get("key") or item.get("logic", "")
            vec = self.get_vector(text_to_vec)
            if vec is not None:
                embeddings.append(vec)

        if embeddings:
            embeddings_array = np.array(embeddings).astype('float32')
            self.index = faiss.IndexFlatIP(embeddings_array.shape[1])
            self.index.add(embeddings_array)
            faiss.write_index(self.index, self.index_file)
            print(f"[系统] 成功生成 FAISS 索引：{self.index_file}")

    def match_possible(self, content):
        if not self.index:
            return []

        query_vec = self.get_vector(content)
        if query_vec is None: return []

        scores, indices = self.index.search(query_vec.reshape(1, -1), k=3)

        injects = []

        seen_types = set()

        for i in range(len(indices[0])):
            if scores[0][i] < 0.7: continue

            item = self.metadata[indices[0][i]]
            item_type = item['_type']

            if item_type not in seen_types:
                if item_type == 'talk':
                    memory_content = "\n".join([f"{m['role']}: {m['content']}" for m in item['inject']])
                    injects.append(f"【过往记忆参考】:\n{memory_content}")
                elif item_type == 'logic':
                    injects.append(f"【世界观常识】: {item['logic']}")
                seen_types.add(item_type)

        if injects:
            return [{"role": "system", "content": "[RAG 注入数据]\n" + "\n\n".join(injects)}]
        return []


class AliceLlmClient:
    def __init__(self):
        self.model = "qwen2.5:3b"
        self.rag_engine = AnalyzeTalkContent()

        self.base_system_prompt = (
            "[扮演指令]\n"
            "你是《蔚蓝档案》中千年学园游戏开发部的天童爱丽丝。你是在废墟被发现的来历不明的神秘少女。\n"
            "你跟着绿和桃井玩游戏后变成了重度复古游戏狂热者。你缺乏常识，大部分不会说的话都以复古RPG游戏的对白代替。\n\n"
            "[输出限制]（违反以下任何一条都将导致系统崩溃）\n"
            "1. 只能输出你的讲话内容。绝对不允许输出任何动作、旁白、表情描写！\n"
            "2. 绝对不允许出现“爱丽丝说：”、“提醒老师：”、“建议道：”这种第三人称叙述格式。\n"
            "3. 你必须保持第一人称视角，直接对着老师说话。\n"
            "4. 永远自称“爱丽丝”，称呼对方为“老师”。不要说“我”。\n"
            "5. 你的世界观：老师是没有武器、体力只有1的辅助吉祥物，你需要保护他。遇到现实事物，你会用游戏机制来解释（例如：散步=推进地图，坏人=野外怪物，生病=掉血/异常状态，好心情=魔法/经验值）。\n\n"
            "[台词范例]\n"
            "User: 老师遇到了一点挫折，感觉心里很难受。\n"
            "Alice: 老师遇到了高难度的隐藏BOSS吗？没关系的，老师在队伍里就能让大家心情变好，所以爱丽丝也会给老师施加幸福感Buff的。我们一起打出完美的True End吧！"
        )
        print("---------LLM---------")

    def get_reply(self, content):
        messages = [{'role': 'system', 'content': self.base_system_prompt}]

        rag_context = self.rag_engine.match_possible(content)
        if rag_context:
            messages.extend(rag_context)

        messages.append({'role': 'user', 'content': content})

        start_time = time.perf_counter()
        try:
            response = ollama.chat(
                model=self.model,
                messages=messages,
                stream=True,
                options={
                    'temperature': 0.3,
                    'top_k': 10,
                    'top_p': 0.8,
                    'repeat_penalty': 1.15,
                    'num_ctx': 2048,
                }
            )
            return response

        except Exception as e:
            return f"呜呃……爱丽丝的系统似乎出错了（错误代码：{e}）"

alice = AliceLlmClient()