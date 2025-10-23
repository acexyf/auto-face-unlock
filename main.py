#!/usr/bin/env python3
"""
Linux 人脸识别解锁系统
从 registered 文件夹读取已注册人脸，实时比对并解锁
"""

import cv2
import face_recognition
import numpy as np
import os
import time
import subprocess
import sys
from pathlib import Path
from threading import Timer
from datetime import datetime
import re

class FaceUnlockSystem:
    def __init__(self):
        self.known_face_encodings = []
        self.known_face_names = []
        self.registered_dir = "registered"
        self.capture_interval = 1 # 2秒间隔
        self.face_match_threshold = 0.6  # 人脸匹配阈值
        
        # 创建注册目录
        os.makedirs(self.registered_dir, exist_ok=True)
        
        # 初始化加载已注册人脸
        self.load_registered_faces()
    
    def load_registered_faces(self):
        """从 registered 文件夹加载所有已注册的人脸"""
        print("正在加载已注册的人脸数据...")
        
        supported_formats = ('.jpg', '.jpeg', '.png', '.bmp')
        image_files = [f for f in os.listdir(self.registered_dir) 
                      if f.lower().endswith(supported_formats)]
        
        if not image_files:
            print(f"在 {self.registered_dir} 目录中未找到任何人脸图像")
            print("请将注册的人脸图片放入该目录（支持 jpg, png, bmp 格式）")
            return False
        
        loaded_count = 0
        
        for image_file in image_files:
            try:
                image_path = os.path.join(self.registered_dir, image_file)
                
                # 加载图像
                image = face_recognition.load_image_file(image_path)
                
                # 检测人脸编码
                face_encodings = face_recognition.face_encodings(image)
                
                if len(face_encodings) > 0:
                    # 使用检测到的第一个人脸
                    face_encoding = face_encodings[0]
                    self.known_face_encodings.append(face_encoding)
                    
                    # 使用文件名（不含扩展名）作为人名
                    name = os.path.splitext(image_file)[0]
                    self.known_face_names.append(name)
                    
                    loaded_count += 1
                    print(f"✓ 已加载: {image_file} -> {name}")
                else:
                    print(f"✗ 未检测到人脸: {image_file}")
                    
            except Exception as e:
                print(f"✗ 加载图像失败 {image_file}: {e}")
        
        print(f"\n成功加载 {loaded_count}/{len(image_files)} 张人脸图像")
        return loaded_count > 0
    
    def unlock_linux_system(self):
        """解锁 Linux 系统"""
        print("尝试解锁 Linux 系统...")
        
        success = False
        
        # 方法1: 使用 loginctl 解锁当前会话
        try:
            # 获取当前会话
            result = subprocess.run(['loginctl', 'list-sessions'], 
                                  capture_output=True, text=True, timeout=5)
            
            if result.returncode == 0:
                lines = result.stdout.strip().split('\n')
                for line in lines[1:]:  # 跳过标题行
                    if line.strip():
                        parts = line.split()
                        if len(parts) >= 3 and ('seat0' in line or 'x11' in line or 'wayland' in line):
                            session_id = parts[0]
                            # 解锁会话
                            unlock_result = subprocess.run(
                                ['loginctl', 'unlock-session', session_id],
                                capture_output=True, text=True, timeout=5
                            )
                            if unlock_result.returncode == 0:
                                print(f"✓ 使用 loginctl 解锁会话 {session_id} 成功")
                                success = True
                                break
        except Exception as e:
            print(f"loginctl 解锁失败: {e}")
        
        # 方法2: 使用 DBus 解锁 GNOME 屏幕保护程序
        if not success:
            try:
                dbus_command = [
                    'dbus-send', '--type=method_call', '--dest=org.gnome.ScreenSaver',
                    '/org/gnome/ScreenSaver', 'org.gnome.ScreenSaver.SetActive',
                    'boolean:false'
                ]
                result = subprocess.run(dbus_command, capture_output=True, text=True, timeout=5)
                if result.returncode == 0:
                    print("✓ 使用 DBus 解锁 GNOME 成功")
                    success = True
            except Exception as e:
                print(f"DBus 解锁失败: {e}")
        
        # 方法3: 模拟键盘输入（需要 xdotool）
        if not success:
            try:
                # 检查 xdotool 是否安装
                subprocess.run(['which', 'xdotool'], check=True, capture_output=True)
                
                # 发送任意键唤醒系统
                subprocess.run(['xdotool', 'key', 'space'], timeout=5)
                print("✓ 使用 xdotool 发送唤醒信号成功")
                success = True
            except Exception as e:
                print(f"xdotool 解锁失败: {e}")
        
        # 方法4: 使用 gdbus（GNOME 替代方法）
        if not success:
            try:
                gdbus_command = [
                    'gdbus', 'call', '--session', '--dest=org.gnome.ScreenSaver',
                    '--object-path=/org/gnome/ScreenSaver', '--method=org.gnome.ScreenSaver.SetActive',
                    'false'
                ]
                result = subprocess.run(gdbus_command, capture_output=True, text=True, timeout=5)
                if result.returncode == 0:
                    print("✓ 使用 gdbus 解锁成功")
                    success = True
            except Exception as e:
                print(f"gdbus 解锁失败: {e}")
        
        return success
    
    def check_system_locked(self):
        """检查系统是否处于锁定状态"""
        try:
            # 方法1: 检查 gnome-screensaver
            result = subprocess.run([
                'dbus-send', '--print-reply', '--dest=org.gnome.ScreenSaver',
                '/org/gnome/ScreenSaver', 'org.gnome.ScreenSaver.GetActive'
            ], capture_output=True, text=True, timeout=5)
            
            if 'boolean true' in result.stdout.lower():
                return True
        except:
            pass
        
        try:
            # 方法2: 检查 loginctl
            result = subprocess.run([
                'loginctl', 'show-session', 'self', '--property=LockedHint'
            ], capture_output=True, text=True, timeout=5)
            
            if 'yes' in result.stdout.lower():
                return True
        except:
            pass
        
        # 如果无法确定锁定状态，默认返回 True 继续尝试解锁
        return True
    
    def is_screen_locked_process(self):
        """
        使用loginctl命令检查会话状态
        """
        try:
            # 获取当前用户会话
            result = subprocess.run(
                ['loginctl', 'show-user', '--property=Display', '--value'],
                capture_output=True, text=True, check=True
            )
            session_id = result.stdout.strip()
            
            if session_id:
                # 检查会话状态
                result = subprocess.run(
                    ['loginctl', 'show-session', session_id, '--property=LockedHint', '--value'],
                    capture_output=True, text=True, check=True
                )
                return result.stdout.strip().lower() == 'yes'
            return False
        except subprocess.CalledProcessError as e:
            print(f"命令执行错误: {e}")
            return False

    def is_screen_locked_process1(self):
        """
        通过检查gnome-screensaver进程状态来判断
        """
        try:
            # 检查gnome-screensaver进程是否在运行
            result = subprocess.run(
                ['pgrep', '-f', 'gnome-screensaver'],
                capture_output=True, text=True
            )
            
            if result.returncode == 0:
                # 如果进程在运行，进一步检查锁屏状态
                result = subprocess.run(
                    ['dbus-send', '--session', '--dest=org.gnome.ScreenSaver',
                    '--type=method_call', '--print-reply=literal',
                    '/org/gnome/ScreenSaver', 'org.gnome.ScreenSaver.GetActive'],
                    capture_output=True, text=True
                )
                return 'boolean true' in result.stdout
            return False
        except Exception as e:
            print(f"错误: {e}")
            return False

    def is_screen_locked_gdbus(self):
        """
        使用gdbus命令查询屏幕保护器状态
        """
        try:
            result = subprocess.run([
                'gdbus', 'call', '--session', '--dest', 'org.gnome.ScreenSaver',
                '--object-path', '/org/gnome/ScreenSaver',
                '--method', 'org.gnome.ScreenSaver.GetActive'
            ], capture_output=True, text=True)
            
            return '(true,)' in result.stdout
        except Exception as e:
            print(f"错误: {e}")
            return False


    def start_face_verification(self):
        """开始人脸验证循环"""
        if not self.known_face_encodings:
            print("错误: 没有可用的注册人脸数据")
            print(f"请将人脸图像放入 {self.registered_dir} 目录")
            return False
        
        
        # 打开摄像头
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            print("错误: 无法打开摄像头")
            return False
        
        # 设置摄像头分辨率（可选）
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        
        last_capture_time = 0
        verification_attempts = 0
        max_attempts = 1  # 最大尝试次数
        
        try:
            while verification_attempts < max_attempts:
                current_time = time.time()
                
                # 每隔2秒处理一帧
                if current_time - last_capture_time >= self.capture_interval:
                    ret, frame = cap.read()
                    if not ret:
                        print("无法从摄像头读取帧")
                        continue
                    
                    # 调整图像大小以加快处理速度
                    small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
                    rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
                    
                    # 检测人脸位置
                    face_locations = face_recognition.face_locations(rgb_small_frame)
                    face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)
                    
                    face_names = []
                    match_found = False
                    matched_name = ""
                    
                    for face_encoding in face_encodings:
                        # 比较人脸
                        matches = face_recognition.compare_faces(
                            self.known_face_encodings, 
                            face_encoding, 
                            tolerance=self.face_match_threshold
                        )
                        
                        name = "Unknown"
                        
                        # 计算人脸距离
                        face_distances = face_recognition.face_distance(
                            self.known_face_encodings, 
                            face_encoding
                        )
                        
                        if len(face_distances) > 0:
                            best_match_index = np.argmin(face_distances)
                            if matches[best_match_index]:
                                name = self.known_face_names[best_match_index]
                                match_found = True
                                matched_name = name
                        
                        face_names.append(name)
                    
                    # 在图像上绘制结果
                    for (top, right, bottom, left), name in zip(face_locations, face_names):
                        # 缩放回原始尺寸
                        top *= 4; right *= 4; bottom *= 4; left *= 4
                        
                        color = (0, 255, 0) if name != "Unknown" else (0, 0, 255)
                        cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
                        cv2.rectangle(frame, (left, bottom - 35), (right, bottom), color, cv2.FILLED)
                        cv2.putText(frame, name, (left + 6, bottom - 6), 
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
                    
                    # 显示状态信息
                    status = f"Attempts: {verification_attempts + 1}/{max_attempts}"
                    cv2.putText(frame, status, (10, 30), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                    
                    last_capture_time = current_time
                    verification_attempts += 1
                    
                    # 如果匹配成功，尝试解锁
                    if match_found:
                        return True
                    else:
                        return False
                
                # 检查退出按键
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    print("用户手动退出")
                    break
        
        except KeyboardInterrupt:
            print("\n程序被用户中断")
        except Exception as e:
            print(f"验证过程中发生错误: {e}")
        finally:
            # 清理资源
            cap.release()
            cv2.destroyAllWindows()
        
        return verification_attempts < max_attempts  # 返回是否成功解锁

def check_dependencies():
    """检查必要的依赖是否安装"""
    try:
        import cv2
        import face_recognition
        import numpy as np
        return True
    except ImportError as e:
        print(f"缺少必要的依赖: {e}")
        print("\n请安装以下依赖:")
        print("pip install opencv-python face_recognition numpy")
        return False

def timeTask():
    print(datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

    # isLock = unlock_system.check_system_locked()
    # print(isLock, 'isLock')

    success = unlock_system.start_face_verification()

    
    if success:
        print('识别到人脸，开始尝试解锁系统')
        unlock_system.unlock_linux_system()
        time.sleep(3)


    Timer(unlock_system.capture_interval, timeTask, ()).start()




if __name__ == "__main__":
    print("=" * 50)
    print("      Linux人脸识别解锁系统运行")
    print("=" * 50)

    # 检查依赖
    if not check_dependencies():
        sys.exit(1)
    
    # 创建解锁系统实例
    unlock_system = FaceUnlockSystem()
    
    Timer(unlock_system.capture_interval, timeTask, ()).start()

