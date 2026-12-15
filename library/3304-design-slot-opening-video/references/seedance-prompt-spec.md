# Seedance 六秒影片描述規格

## 1. 核心要求

把已確認的事件與注意力編排稿翻譯成時間碼生成描述。不要把 Seedance 格式誤認為故事公式。

時間段長度由動作可讀性決定，不要平均分配。六秒內允許 0.2 秒的反應、0.7 秒的撞擊鏈或 1.2 秒的能力展示，只要總時間完整且連續。

## 2. 輸出結構

依下列順序撰寫：

### 開頭總述

寫明畫幅、時長、題材與視覺品質：

```text
16:9 cinematic slot-game opening, exactly 6 seconds. Bright premium stylized game CGI...
```

### WORLD / ENVIRONMENT

只描述會參與動作、建立材質或影響光線的場景資訊。不要用半篇文字介紹不可見世界觀。

### SUBJECT / CHARACTER / OBJECT CONSISTENCY

寫明跨鏡一致的外型、服裝、材質、能力、比例與關鍵道具。若使用參考圖，要求嚴格遵循參考。

### AUDIO

寫明音樂是否存在、主要節拍、材質聲、撞擊聲、抽空、卡合、轉輪與盤面啟動聲。讓聲音與速度變化同步。

### VIDEO

先用一段話說明完整因果、第一幀狀態、連續性與最終 Slot 承接。不要在這裡先列第一／第二／第三注意力。

### 時間碼段落

每段包含：

- 畫面與動作。
- 當下景別、角度與鏡頭運動。
- 速度與受力。
- 哪個可見元素把眼睛帶到下一動作。
- 與前一段相同物件的連續性。
- 音效與節拍。

### STYLE / NEGATIVE

重申明亮商業遊戲風格、色彩、材質與品質，並列出不要過暗、不要硬切、不要重複構圖、不要角色漂移、不要額外人物等限制。

## 3. 時間碼寫法

使用連續且不重疊的區間，例如：

```text
[0:00-0:00.70] ...
[0:00.70-0:01.55] ...
[0:01.55-0:02.90] ...
[0:02.90-0:03.20] ... short reaction ...
[0:03.20-0:05.10] ... physical slot transformation ...
[0:05.10-0:06.00] ... playable hero state ...
```

這只是時間碼格式示例，不是建議節奏。依每個事件重新決定分段。

## 4. 連續性語言

重複指明同一物件，避免模型重新生成：

- `the same escaped flame`
- `the same ruby carried by the scarab`
- `the returning trident thrown in the previous shot`
- `the shell fragments from the impact`
- `the original ring now unfolding into the cabinet frame`

同時說明方向與落點：

- `continues left-to-right without resetting`
- `lands in the exact socket established earlier`
- `the camera follows the existing trajectory`

## 5. 第一幀與最後畫面

### 第一幀

預設從動作或異常已開始的狀態進入，不花時間淡入或建立無關空鏡。若概念需要安靜或封閉狀態，該安靜本身必須是可讀的張力。

### 最後畫面

保留約 0.5–1.0 秒讓盤面可辨識並開始運作。角色、能量、符號或轉輪仍可運動，但不能遮住主要遊戲資訊。

## 6. 短促第三注意力

若事件產生短促情緒改寫，在時間碼中給它真實的小區間，不要只寫在形容詞中：

```text
[0:02.85-0:03.15] The coin stops spinning on the dragon’s nose. All fast audio cuts out. Both eyes cross inward for one instantly readable confused reaction; the nostrils twitch, directly preparing the sneeze that follows.
```

同一段必須說明：進入原因、反應、情緒、聲音與下一動作的準備。

不要把每支影片都插入相同的表情段。

## 7. 鏡頭描述

使用可執行語言：

- `fast lateral tracking with strong side parallax`
- `camera follows the fire reflection into the eye`
- `overhead mechanism view clarifying both moving paths`
- `speed drops into a precise magnetic stop`
- `static stage-like camera while objects pop and fall inside frame`

避免互相矛盾的指令，例如同一拍同時要求固定機位與快速環繞。

不要把 `different angle every cut` 當成固定句。只有當切角能改善注意力交接、空間理解或打擊時才使用。

## 8. 語言

依使用者指定語言輸出。未指定時，可用繁體中文先交付注意力編排稿，再提供英文 Seedance 生產提示詞；確保專有名詞與時間碼一致。

## 9. 完成檢查

- 時間碼是否從 0.00 連續覆蓋到 6.00 秒？
- 是否描述同一物件跨段延續？
- 是否至少有一次速度／聲音變化？
- 是否看得出視線移動的可見原因？
- 若有短反應，是否有前因與回交？
- 盤面是否由事件物理形成？
- 最後是否保留可讀的遊戲 Hero 時間？
- 是否避免把範例格式變成情節模板？

