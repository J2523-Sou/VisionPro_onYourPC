# camera.py
# カメラからフレームを取得する処理

import cv2

class Camera:
    # コンストラクタ
    def __init__(self, device=0, width=1920, height=1080, fps=30):
        self.cap = cv2.VideoCapture(device)     # device番のカメラを開く

        if not self.cap.isOpened():     # カメラ起動のエラー処理
            self.cap.release()
            raise RuntimeError("Failed to open camera.")

        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)       # フレームサイズ，FPS指定
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
        self.cap.set(cv2.CAP_PROP_FPS, fps)

    # フレーム読み込み
    def read(self):
        ret, frame = self.cap.read()

        if not ret:     # フレーム読み込みのエラー処理
            raise RuntimeError("Failed to read frame.")

        return frame

    # 終了処理
    def release(self):
        self.cap.release()