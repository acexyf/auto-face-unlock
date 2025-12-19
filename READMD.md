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

pip install --upgrade pip setuptools wheel

pip install wheel
pip install setuptools
pip install numpy==2.2.6
pip install cmake
pip install dlib==20.0.0
pip install opencv-python
pip install face_recognition_models==0.3.0
pip install face_recognition==1.3.0
```

如果安装dlib报如下错误：

```
ModuleNotFoundError: No module named 'cmake'

Failed to build dlib
error: failed-wheel-build-for-install

× Failed to build installable wheels for some pyproject.toml based projects
╰─> dlib
```

将pip安装的cmake卸载，直接用系统安装的cmake：

```
pip uninstall cmake
```


```
# 安装gnome-screensaver
sudo apt install gnome-screensaver
```





# crontab定时执行

```
35 8 * * 1-5 /home/corner/projects/auto-face-unlock/nohup.sh
0 13 * * 1-5 /home/corner/projects/auto-face-unlock/nohup.sh
30 11 * * 1-5 /home/corner/projects/auto-face-unlock/kill.sh
```


