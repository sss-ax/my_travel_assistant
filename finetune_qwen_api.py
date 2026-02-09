# -*- coding: utf-8 -*-
"""
微调通义千问 Qwen 模型脚本（修正版）
支持新版 DashScope API，自动检测文件、自动降学习率防止失败。
"""

import requests
import time
import os
import json

# ====================== 基本配置 ======================
API_KEY = "sk-762848248113405dab3e097e135582c9"   # ← 你的 DashScope API Key
BASE_URL = "https://dashscope.aliyuncs.com/api/v1"

UPLOAD_URL = f"{BASE_URL}/files"
FINE_TUNE_URL = f"{BASE_URL}/fine-tunes"

TRAIN_FILE_PATH = "data/train_data_chat1.jsonl"         # 训练数据路径
MODEL = "qwen1.5-7b-chat"                          # 微调基础模型
EPOCHS = 1
LEARNING_RATE = 0.0001                             # ✅ 降低学习率
BATCH_SIZE = 4                                     # ✅ 增加稳定性
SUFFIX = "tourism-assistant-v3"

headers = {
    "Authorization": f"Bearer {API_KEY}"
}
# =====================================================


def verify_jsonl(file_path):
    """检查 JSONL 文件格式是否合法"""
    print("🔍 检查训练数据文件格式中…")
    bad_lines = 0
    with open(file_path, "r", encoding="utf-8") as f:
        for i, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                json.loads(line)
            except Exception as e:
                print(f"❌ 第 {i} 行 JSON 格式错误: {e}")
                bad_lines += 1
    if bad_lines == 0:
        print("✅ 数据格式正常。")
    else:
        raise ValueError("⚠️ JSONL 文件中存在格式错误，请修复后重试。")


def upload_file(file_path):
    """上传训练文件"""
    print("📤 上传训练文件 …")
    with open(file_path, "rb") as f:
        files = {"files": f}
        data = {
            "purpose": "fine_tune",
            "description": "Tourism Assistant Dataset"
        }
        resp = requests.post(UPLOAD_URL, headers=headers, files=files, data=data, timeout=300)

    print("状态码：", resp.status_code)
    print("返回：", resp.text[:200])
    resp.raise_for_status()

    j = resp.json()
    file_id = j["data"]["uploaded_files"][0]["file_id"]
    return file_id


def create_finetune(file_id):
    """创建微调任务"""
    print("🧠 创建微调任务 …")

    payload = {
        "model": MODEL,
        "training_file_ids": [file_id],
        "training_type": "sft",
        "suffix": SUFFIX,
        "hyper_parameters": {
            "n_epochs": EPOCHS,
            "learning_rate": LEARNING_RATE,
            "batch_size": BATCH_SIZE
        }
    }

    resp = requests.post(
        FINE_TUNE_URL,
        headers={**headers, "Content-Type": "application/json"},
        json=payload,
        timeout=120
    )

    print("状态码：", resp.status_code)
    print("返回：", resp.text[:200])
    resp.raise_for_status()

    j = resp.json()
    job_id = j.get("output", {}).get("job_id")
    if not job_id:
        raise ValueError(f"⚠️ 无法解析 job_id，完整返回：{j}")
    return job_id


def check_status(job_id):
    """持续检测微调任务状态"""
    url = f"{FINE_TUNE_URL}/{job_id}"
    log_file = "finetune_log.jsonl"

    while True:
        resp = requests.get(url, headers=headers, timeout=30)
        print("状态码：", resp.status_code, " 返回：", resp.text[:200])
        resp.raise_for_status()
        j = resp.json()
        output = j.get("output", {})
        status = output.get("status", "UNKNOWN")

        print(f"🕓 当前状态：{status}")
        with open(log_file, "a", encoding="utf-8") as f:
            f.write(json.dumps({
                "time": time.strftime("%Y-%m-%d %H:%M:%S"),
                "status": status,
                "job_id": job_id
            }, ensure_ascii=False) + "\n")

        if status in ("SUCCEEDED", "FAILED", "CANCELLED"):
            return output

        time.sleep(60)


def main():
    # 1️⃣ 检查文件格式
    verify_jsonl(TRAIN_FILE_PATH)

    # 2️⃣ 上传文件
    file_id = upload_file(TRAIN_FILE_PATH)
    print("✅ 文件上传完成，file_id =", file_id)

    # 3️⃣ 创建微调任务
    job_id = create_finetune(file_id)
    print("✅ 任务已创建，job_id =", job_id)

    # 4️⃣ 检测任务状态
    result = check_status(job_id)

    # 5️⃣ 输出结果
    status = result.get("status")
    if status == "SUCCEEDED":
        model_id = result.get("finetuned_output")
        print(f"🎉 微调成功！ 模型 ID = {model_id}")
    else:
        print("❌ 微调未成功，状态 =", status)
        print("完整返回：", json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
