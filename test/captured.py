import cv2

video = cv2.VideoCapture(0)

fps = video.get(cv2.CAP_PROP_FPS)
print(f"帧率: {fps}")
size = (int(video.get(cv2.CAP_PROP_FRAME_WIDTH)), int(video.get(cv2.CAP_PROP_FRAME_HEIGHT)))
print(f"分辨率: {size}")


# 摄像头拍照并保存
def saveCameraImage(name):
    # 读取一帧图像
    ret, frame = video.read()

    if not ret:
        return

    # 保存图像
    cv2.imwrite(name, frame)

    # 释放摄像头
    video.release()



if __name__ == "__main__":
    saveCameraImage('captured_image.jpg')