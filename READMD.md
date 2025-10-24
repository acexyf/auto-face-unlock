# python虚拟环境搭建

```
python3 -m venv venv_face_unlock
source venv_face_unlock/bin/activate
```

```
# 退出虚拟环境
deactivate
```



```
mkdir -p registered
```

# 安装依赖

```
sudo apt-get install python3-dev cmake
sudo apt-get install build-essential libopenblas-dev libx11-dev


pip install wheel
pip install setuptools
pip install numpy
pip install cmake
pip install dlib
pip install opencv-python
pip install face_recognition_models==0.3.0
pip install face_recognition==1.3.0
```



```
# 安装gnome-screensaver
sudo apt install gnome-screensaver
```