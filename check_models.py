import os
import site

def find_model_files():
    # 查找 face_recognition_models 安装位置
    for site_packages in site.getsitepackages():
        model_path = os.path.join(site_packages, 'face_recognition_models')
        if os.path.exists(model_path):
            print(f"找到模型目录: {model_path}")
            # 检查模型文件
            models_dir = os.path.join(model_path, 'face_recognition_models', 'models')
            if os.path.exists(models_dir):
                print("模型文件目录:", models_dir)
                for file in os.listdir(models_dir):
                    print(f"  - {file}")
            return True
    print("未找到 face_recognition_models 目录")
    return False

find_model_files()