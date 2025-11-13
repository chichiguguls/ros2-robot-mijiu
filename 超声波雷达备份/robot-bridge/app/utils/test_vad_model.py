# import onnxruntime as ort
# import os

# # 🔹 模型路径
# model_path = "../../model/silero_vad.onnx"  # 这里改成你实际路径
# if not os.path.exists(model_path):
#     raise FileNotFoundError(f"ONNX model not found: {model_path}")

# print(f"Trying to load ONNX model from: {model_path}")

# # 🔹 加载模型
# session = ort.InferenceSession(model_path, providers=["CPUExecutionProvider"])
# print("✅ Model loaded successfully")

# # 🔹 打印输入信息
# print("\n--- Model Inputs ---")
# for inp in session.get_inputs():
#     print(f"Name: {inp.name}, Shape: {inp.shape}, Type: {inp.type}")

# # 🔹 打印输出信息
# print("\n--- Model Outputs ---")
# for out in session.get_outputs():
#     print(f"Name: {out.name}, Shape: {out.shape}, Type: {out.type}")

# # 🔹 测试推理（用空白音频，长度 16000 样本 = 1 秒）
# import numpy as np
# dummy_audio = np.zeros(16000, dtype=np.float32).reshape(1, -1)
# input_name = session.get_inputs()[0].name
# output_name = session.get_outputs()[0].name

# try:
#     outputs = session.run([output_name], {input_name: dummy_audio})
#     prob = float(np.array(outputs[0]).flatten()[0])
#     print(f"\nTest inference success, prob={prob:.3f}")
# except Exception as e:
#     print(f"\nTest inference failed: {e}")
