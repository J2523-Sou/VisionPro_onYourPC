VisionPro_onYourPC（仮称）
開発リポジトリ

# 全体構成
## main.py
    全体制御を行う．

## hand.py
    手を認識し，ランドマークの座標を返す．

## gesture.py
    手の状態を以下のイベントから判定する．
| イベント | 意味 |
| --- | --- |
| `NONE` | このフレームで特別なイベントはない |
| `PINCH_START` | ピンチを開始した |
| `PINCH_HOLD` | ピンチを継続している |
| `PINCH_END` | ピンチを終了した |
| `TRACKING_LOST` | 検出中の手を見失った、または距離計算が無効になった |