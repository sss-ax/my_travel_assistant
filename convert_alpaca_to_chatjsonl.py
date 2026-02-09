# -*- coding: utf-8 -*-
import json
import os

input_path = "data/train_data1.jsonl"       # 你的原始文件
output_path = "data/train_data_chat1.jsonl" # 转换后的文件

system_prompt = "你是一位熟悉深圳景点的智能导游助手，能够根据用户提问回答与旅游相关的问题。"

count = 0
with open(input_path, "r", encoding="utf-8") as fin, open(output_path, "w", encoding="utf-8") as fout:
    for line in fin:
        try:
            j = json.loads(line)
            instr = j.get("instruction", "").strip()
            inp = j.get("input", "").strip()
            output = j.get("output", "").strip()

            # 拼接 prompt
            user_content = instr if not inp else f"{instr}\n{inp}"

            chat_sample = {
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_content},
                    {"role": "assistant", "content": output}
                ]
            }

            fout.write(json.dumps(chat_sample, ensure_ascii=False) + "\n")
            count += 1

        except Exception as e:
            print(f"⚠️ 第 {count+1} 行出错: {e}")

print(f"✅ 已转换 {count} 条数据 → {output_path}")
