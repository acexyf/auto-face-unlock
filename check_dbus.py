#!/usr/bin/env python3
import dbus

def test_dbus():
    try:
        # 尝试连接会话总线
        bus = dbus.SessionBus()
        print("✓ D-Bus 会话总线连接成功")
        
        # 尝试获取系统信息（可选）
        system_bus = dbus.SystemBus()
        print("✓ D-Bus 系统总线连接成功")
        
        return True
        
    except Exception as e:
        print(f"✗ D-Bus 连接失败: {e}")
        return False

if __name__ == "__main__":
    test_dbus()