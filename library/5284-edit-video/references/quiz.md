# 80 CÂU TRẮC NGHIỆM (Q001–Q080)

### Q001 (S01) · H.265 so với H.264 lợi gì chính?
- A. Chạy nhanh hơn
- B. Tương thích mọi trình duyệt
- C. Nén tốt hơn ~50% cùng chất lượng ✅
- D. File nhỏ hơn 90%
Giải thích: HEVC đạt cùng SSIM với bitrate thấp hơn ~50%, nhưng encode chậm hơn và cần license.

### Q002 (S01) · Container khác codec chỗ nào?
- A. Như nhau
- B. Container đóng gói nhiều stream, codec nén từng stream ✅
- C. Container chỉ chứa video
- D. Codec chứa phụ đề
Giải thích: MP4 là hộp, H.264 là cách nén nội dung bên trong — đổi hộp không cần nén lại.

### Q003 (S02) · CRF 23 trong H.264 nghĩa là gì?
- A. Chất lượng cao nhất
- B. Nén mạnh nhất
- C. Mất mát hoàn toàn
- D. Chất lượng mặc định cân bằng kích thước ✅
Giải thích: CRF 18 gần mất mát, 23 mặc định, 28 chất lượng thấp — số nhỏ hơn = chất lượng cao hơn, file to hơn.

### Q004 (S02) · Khi nào dùng CBR thay VBR?
- A. Khi muốn file nhỏ nhất
- B. Khi encode nhanh nhất
- C. Khi cần bitrate cố định cho streaming băng thông giới hạn ✅
- D. Không bao giờ
Giải thích: CBR dễ dự đoán băng thông, VBR phù hợp lưu trữ và chất lượng đều hơn.

### Q005 (S03) · PTS khác DTS chỗ nào?
- A. PTS là thời điểm hiển thị, DTS là thời điểm giải mã ✅
- B. Như nhau
- C. PTS cho audio, DTS cho video
- D. PTS cố định, DTS thay đổi
Giải thích: Với B-frame, DTS có thể khác PTS vì frame giải mã trước nhưng hiển thị sau.

### Q006 (S03) · Đổi 24fps sang 60fps bằng -r 60 có mượt thật không?
- A. Có, AI tạo frame
- B. Có, nội suy tuyến tính
- C. Không, lỗi file
- D. Không — chỉ nhân bản frame, không tạo frame mới ✅
Giải thích: -r 60 chỉ duplicate frame để đạt 60fps; muốn mượt thật cần motion interpolation (minterpolate filter hoặc AI).

### Q007 (S04) · YUV420p khác YUV444p chỗ nào?
- A. 420 nét hơn
- B. 420 cho 4K, 444 cho HD
- C. 420 lấy mẫu chroma 2×2, 444 giữ nguyên — 420 nhỏ hơn 2 lần ✅
- D. 420 chỉ cho đen trắng
Giải thích: YUV420p là chuẩn phân phối (YouTube, Blu-ray); YUV444p dùng trong hậu kỳ chuyên nghiệp.

### Q008 (S04) · Vì sao phải thêm -pix_fmt yuv420p khi encode H.264?
- A. Tăng chất lượng
- B. Đảm bảo tương thích với mọi player, đặc biệt QuickTime/iOS ✅
- C. Giảm kích thước
- D. Bắt buộc bởi codec
Giải thích: Không có flag này, FFmpeg có thể chọn yuv444p → nhiều player không phát được.

### Q009 (S05) · Opus khác AAC chỗ nào?
- A. Opus chỉ cho nhạc
- B. AAC nén tốt hơn mọi trường hợp
- C. Như nhau
- D. Opus mở nguồn, chất lượng cao ở bitrate thấp; AAC có license, tương thích rộng hơn ✅
Giải thích: Opus vượt AAC ở bitrate <128kbps, nhưng AAC vẫn là chuẩn cho phân phối đại chúng.

### Q010 (S05) · Video và audio lệch 200ms, sửa bằng filter nào?
- A. Không sửa được
- B. Cắt video
- C. adelay hoặc asetpts để trễ audio, hoặc -itsoffset khi input ✅
- D. Đổi codec
Giải thích: -itsoffset -0.2 -i audio.wav đặt audio sớm hơn 200ms; adelay=200|200 trễ audio 200ms.

### Q011 (S06) · -c copy nghĩa là gì?
- A. Copy file
- B. Encode lại nhanh nhất
- C. Copy stream không re-encode — nhanh, không mất chất lượng ✅
- D. Xoá stream
Giải thích: Stream copy chỉ đóng gói lại, không giải mã/encode — dùng khi đổi container hoặc cắt không re-encode.

### Q012 (S06) · -preset slow khác -preset fast thế nào?
- A. slow nén tốt hơn cùng CRF nhưng encode lâu hơn ✅
- B. slow chất lượng thấp hơn
- C. slow file to hơn
- D. Như nhau
Giải thích: preset điều chỉnh thuật toán: càng chậm, encoder tìm cách nén hiệu quả hơn, file nhỏ hơn cùng chất lượng.

### Q013 (S07) · -ss trước -i khác -ss sau -i thế nào?
- A. Trước -i chính xác hơn
- B. Sau -i nhanh hơn
- C. Trước -i: seek nhanh nhưng có thể không chính xác frame; sau -i: chính xác nhưng chậm ✅
- D. Như nhau
Giải thích: -ss trước -i dùng seek của demuxer (nhanh, có thể lệch keyframe); -ss sau -i decode từ đầu (chậm, chính xác).

### Q014 (S07) · concat demuxer yêu cầu gì?
- A. Cùng độ dài
- B. Cùng codec, resolution, fps, pixel format ✅
- C. Cùng bitrate
- D. Cùng ngày tạo
Giải thích: Khác thông số → player giật, lệch sync; dùng concat filter để re-encode đồng nhất.

### Q015 (S08) · -vn và -an khác nhau thế nào?
- A. Như nhau
- B. -vn cho audio, -an cho video
- C. -vn bỏ video, -an bỏ audio ✅
- D. -vn nén, -an giải nén
Giải thích: -vn = no video, -an = no audio — dùng khi chỉ muốn giữ 1 stream.

### Q016 (S08) · Trích frame nhanh nhất bằng cách nào?
- A. Decode toàn video rồi cắt
- B. -ss trước -i -frames:v 1 — seek nhanh, chỉ decode 1 frame ✅
- C. Dùng -vf select
- D. Dùng -c copy
Giải thích: -ss trước -i seek đến keyframe gần nhất, -frames:v 1 chỉ decode 1 frame — nhanh nhất.

### Q017 (S09) · ffprobe khác ffmpeg -i thế nào?
- A. ffprobe chỉ đọc metadata, không xử lý; ffmpeg -i in cũng in info nhưng có thể encode ✅
- B. ffprobe nhanh hơn
- C. ffprobe cho audio
- D. Như nhau
Giải thích: ffprobe chuyên đọc metadata, output có cấu trúc (JSON/XML); ffmpeg -i in in info nhưng không parse được.

### Q018 (S09) · -show_format và -show_streams khác nhau thế nào?
- A. format cho video, streams cho audio
- B. format nhanh hơn
- C. format: thông tin container (duration, size, bitrate); streams: thông tin từng stream (codec, resolution, fps) ✅
- D. streams chi tiết hơn
Giải thích: format là tổng quan file, streams là chi tiết từng track — cần cả hai để hiểu đầy đủ file.

### Q019 (S10) · scale=-2:720 nghĩa là gì?
- A. Width -2 pixel
- B. Chiều rộng tự tính để chia hết cho 2, chiều cao 720 ✅
- C. Scale âm
- D. Lỗi cú pháp
Giải thích: -2 = auto, chia hết cho 2 (yêu cầu của nhiều codec); -1 = auto giữ tỉ lệ, có thể lẻ.

### Q020 (S10) · setpts=2*PTS làm gì?
- A. Tăng tốc 2x
- B. Đổi fps
- C. Cắt video
- D. Nhân đôi thời gian từng frame → slow-mo 2x ✅
Giải thích: PTS (Presentation Time Stamp) nhân 2 → mỗi frame hiển thị gấp đôi thời gian → video chậm lại 2 lần.

### Q021 (S11) · -filter_complex khác -vf thế nào?
- A. -filter_complex nhanh hơn
- B. -filter_complex xử lý nhiều stream, nhiều input/output; -vf chỉ 1 input 1 output ✅
- C. -vf cho audio
- D. Như nhau
Giải thích: -vf đơn giản: 1 input → 1 output; -filter_complex: nhiều input, nhiều output, split, merge, overlay.

### Q022 (S11) · [0:v][1:v]overlay nghĩa là gì?
- A. Overlay audio
- B. Overlay video stream 1 lên video stream 0 ✅
- C. Overlay text
- D. Overlay subtitle
Giải thích: [0:v] = input 0 video, [1:v] = input 1 video; overlay đặt video 1 lên video 0 tại vị trí mặc định (0,0).

### Q023 (S12) · W-w-10:H-h-10 trong overlay nghĩa là gì?
- A. Góc trái trên
- B. Giữa màn hình
- C. Góc phải dưới, cách biên 10 pixel ✅
- D. Lỗi cú pháp
Giải thích: W = width video nền, w = width video chồng; W-w-10 = căn phải, cách biên 10px; tương tự H-h-10 căn dưới.

### Q024 (S12) · eof_action=pass làm gì?
- A. Dừng video nền
- B. Lặp video chồng
- C. Khi video chồng hết, giữ video nền chạy tiếp ✅
- D. Xoá video chồng
Giải thích: Mặc định overlay dừng khi video chồng hết; eof_action=pass giữ video nền chạy, overlay biến mất.

### Q025 (S13) · %{pts\:hms} hiển thị gì?
- A. Số frame
- B. Timecode dạng giờ:phút:giây ✅
- C. Duration
- D. Bitrate
Giải thích: %{pts} = presentation timestamp; :hms = format giờ:phút:giây; \: để escape dấu : trong shell.

### Q026 (S13) · drawtext và subtitles khác nhau thế nào?
- A. drawtext cho audio
- B. subtitles nhanh hơn
- C. Như nhau
- D. drawtext vẽ text cố định hoặc biến (timecode, metadata); subtitles burn-in file subtitle có thời gian ✅
Giải thích: drawtext là filter vẽ text, subtitles là filter đọc file subtitle và render lên video — khác mục đích.

### Q027 (S14) · chromakey similarity=0.3 nghĩa là gì?
- A. Khoảng màu chấp nhận để xoá — 0.3 = 30% dung sai màu ✅
- B. Độ trong suốt
- C. Độ sáng
- D. Độ bão hoà
Giải thích: similarity càng cao, càng nhiều màu bị xoá (kể cả màu gần xanh); quá cao → xoá cả chủ thể.

### Q028 (S14) · alphaextract và alphamerge dùng để làm gì?
- A. alphaextract cho audio
- B. alphamerge cho subtitle
- C. alphaextract tách kênh alpha thành video grayscale; alphamerge ghép alpha từ video này vào video khác ✅
- D. Như nhau
Giải thích: Dùng khi cần edit alpha riêng (ví dụ: làm mờ biên) rồi ghép lại, hoặc chuyển alpha giữa các codec.

### Q029 (S15) · atempo=0.5 khác setpts=2*PTS thế nào?
- A. atempo chậm audio 2x, setpts chậm video 2x — dùng cả hai để slow-mo có tiếng ✅
- B. atempo cho video
- C. setpts cho audio
- D. Như nhau
Giải thích: setpts điều chỉnh video, atempo điều chỉnh audio — phải dùng cả hai để video và audio cùng tốc độ.

### Q030 (S15) · atempo chỉ chấp nhận khoảng nào?
- A. 0.1 đến 10
- B. 0.5 đến 2.0 — ngoài khoảng này phải chain nhiều atempo ✅
- C. 0.01 đến 100
- D. Mọi số dương
Giải thích: atempo 0.5 = slow 2x, 2.0 = fast 2x; muốn slow 4x dùng atempo=0.5,atempo=0.5 (chain).

### Q031 (S16) · MoviePy khác FFmpeg CLI thế nào?
- A. MoviePy nhanh hơn
- B. MoviePy là Python API, dễ tích hợp vào script; FFmpeg CLI là command-line ✅
- C. FFmpeg chỉ cho audio
- D. Như nhau
Giải thích: MoviePy wrapper quanh FFmpeg, cung cấp API Python; FFmpeg CLI trực tiếp, nhanh hơn cho tác vụ đơn giản.

### Q032 (S16) · Vì sao phải close() clip?
- A. Để lưu file
- B. Để đổi codec
- C. Giải phóng tài nguyên (file handle, RAM); không close → rò rỉ bộ nhớ khi xử lý nhiều video ✅
- D. Không cần
Giải thích: MoviePy giữ file mở; close() giải phóng, đặc biệt quan trọng khi xử lý loop nhiều video.

### Q033 (S17) · CompositeVideoClip khác concatenate_videoclips thế nào?
- A. CompositeVideoClip nhanh hơn
- B. concatenate cho audio
- C. CompositeVideoClip chồng video (overlay); concatenate nối video theo thời gian (sequence) ✅
- D. Như nhau
Giải thích: CompositeVideoClip = spatial compositing (chồng lên); concatenate = temporal compositing (nối tiếp).

### Q034 (S17) · set_position(('right', 'bottom')) đặt video ở đâu?
- A. Góc trái trên
- B. Giữa
- C. Lỗi cú pháp
- D. Góc phải dưới của composite ✅
Giải thích: Tuple (x, y) với 'right'/'left'/'center' và 'top'/'bottom'/'center' — căn theo biên composite.

### Q035 (S18) · TextClip cần phần mềm gì?
- A. FFmpeg
- B. ImageMagick — để render text thành ảnh ✅
- C. Python 3.8+
- D. Không cần gì thêm
Giải thích: TextClip dùng ImageMagick convert text thành image sequence; không cài ImageMagick → lỗi.

### Q036 (S18) · fadein và crossfadein khác nhau thế nào?
- A. fadein: từ đen/transparent; crossfadein: từ clip bên dưới trong composite ✅
- B. fadein cho audio
- C. crossfadein nhanh hơn
- D. Như nhau
Giải thích: fadein fade từ màu nền; crossfadein fade từ clip khác trong composite — dùng cho transition giữa 2 clip.

### Q037 (S19) · set_audio khác CompositeAudioClip thế nào?
- A. set_audio cho video
- B. CompositeAudioClip nhanh hơn
- C. set_audio gắn audio vào video; CompositeAudioClip trộn nhiều audio thành 1 audio track ✅
- D. Như nhau
Giải thích: set_audio thay thế audio của video; CompositeAudioClip trộn nhiều audio (ví dụ: voice + bgm) thành 1 track.

### Q038 (S19) · audio.set_start(5) làm gì?
- A. Audio dài 5s
- B. Audio bắt đầu phát ở giây thứ 5 của video ✅
- C. Audio cắt 5s đầu
- D. Audio nhanh 5x
Giải thích: set_start đặt thời điểm bắt đầu trong timeline composite — voice im lặng 0–5s, phát từ 5s.

### Q039 (S20) · fl_image nhận và trả gì?
- A. PIL Image
- B. Bytes
- C. Numpy array shape (H, W, 3) dtype uint8 — RGB frame ✅
- D. String
Giải thích: MoviePy dùng numpy array cho frame: height × width × 3 channels, giá trị 0–255.

### Q040 (S20) · Vì sao dùng numpy thay vòng lặp Python?
- A. Numpy đẹp hơn
- B. Vòng lặp không được
- C. Như nhau
- D. Numpy vectorize, chạy C bên dưới, nhanh hơn 100x; vòng lặp Python chậm ✅
Giải thích: Vòng lặp Python qua từng pixel rất chậm; numpy xử lý toàn bộ array cùng lúc, tận dụng SIMD.

### Q041 (S21) · Composition trong Remotion là gì?
- A. Component React
- B. File video
- C. Định nghĩa video: id, component, duration, fps, resolution ✅
- D. Hook
Giải thích: Composition khai báo video với Remotion: id để render, component để render, durationInFrames, fps, width, height.

### Q042 (S21) · useCurrentFrame() trả về gì?
- A. Thời gian giây
- B. Số frame hiện tại (0, 1, 2, ...) ✅
- C. Component
- D. Props
Giải thích: useCurrentFrame() trả frame index, dùng để animate theo frame; frame 0 = bắt đầu.

### Q043 (S22) · interpolate extrapolateRight: 'clamp' nghĩa là gì?
- A. Nội suy tuyến tính
- B. Ngoại suy vô hạn
- C. Giữ giá trị cuối khi frame vượt inputRange ✅
- D. Lỗi
Giải thích: Mặc định interpolate ngoại suy; clamp giữ giá trị cuối (1) khi frame > 30 — tránh giá trị ngoài mong đợi.

### Q044 (S22) · spring khác interpolate thế nào?
- A. spring nhanh hơn
- B. interpolate cho audio
- C. spring: animation vật lý (bounce, damping); interpolate: nội suy tuyến tính hoặc easing ✅
- D. Như nhau
Giải thích: spring tạo chuyển động tự nhiên (overshoot, bounce); interpolate đơn giản hơn, tuyến tính hoặc easing.

### Q045 (S23) · staticFile khác import thông thường thế nào?
- A. staticFile nhanh hơn
- B. import cho audio
- C. staticFile: file trong public/, không bundle, truy cập bằng URL; import: bundle vào JS ✅
- D. Như nhau
Giải thích: staticFile dùng cho asset lớn (video, audio) — không bundle vào JS, tránh tăng kích thước bundle.

### Q046 (S23) · <Video startFrom={30} endAt={120} cắt video thế nào?
- A. Cắt video nguồn thành file mới
- B. Hiển thị video từ frame 30 đến frame 120 của video nguồn (90 frames = 3s @ 30fps) ✅
- C. Video nhanh 30x
- D. Lỗi cú pháp
Giải thích: startFrom/endAt là frame của video nguồn, không phải frame của composition — cắt trong thời gian phát.

### Q047 (S24) · --codec h265 khác h264 thế nào?
- A. h265 nhanh hơn
- B. h265 cho audio
- C. H.265 (HEVC) nén hiệu quả hơn H.264, file nhỏ hơn cùng chất lượng; nhưng tương thích kém hơn ✅
- D. Như nhau
Giải thích: H.265 (HEVC) nén hiệu quả hơn H.264, nhưng một số player cũ không hỗ trợ; H.264 an toàn hơn cho phân phối.

### Q048 (S24) · --concurrency=4 làm gì?
- A. Render 4 video cùng lúc
- B. Render 4 frame song song, tăng tốc render trên máy nhiều core ✅
- C. Render 4 lần
- D. Lỗi cú pháp
Giải thích: Mỗi frame render độc lập; concurrency=4 dùng 4 CPU core, tăng tốc 3–4x trên máy 4 core.

### Q049 (S25) · inputProps dùng để làm gì?
- A. Truyền audio
- B. Truyền font
- C. Truyền dữ liệu vào composition, tạo video từ JSON/DB ✅
- D. Truyền video
Giải thích: inputProps = props của composition; truyền {name, score} → render video với name='Alice', score=95.

### Q050 (S25) · renderStill khác renderMedia thế nào?
- A. renderStill nhanh hơn
- B. renderMedia cho audio
- C. renderStill: render 1 frame (thumbnail); renderMedia: render toàn bộ video ✅
- D. Như nhau
Giải thích: renderStill dùng cho thumbnail, preview; renderMedia dùng cho video đầy đủ.

### Q051 (S26) · FFmpeg.wasm chạy ở đâu?
- A. Trên server
- B. Trên mobile
- C. Trên cloud
- D. Trong trình duyệt, client-side, không cần server ✅
Giải thích: FFmpeg.wasm = FFmpeg biên dịch sang WebAssembly, chạy trong browser sandbox, không cần backend.

### Q052 (S26) · writeFile và exec khác nhau thế nào?
- A. writeFile cho audio
- B. exec cho video
- C. writeFile: ghi file vào virtual filesystem của WASM; exec: chạy lệnh FFmpeg trên file đó ✅
- D. Như nhau
Giải thích: writeFile đưa file từ browser vào WASM; exec chạy lệnh FFmpeg; readFile lấy kết quả ra.

### Q053 (S27) · ffmpeg.on('progress') trả về gì?
- A. Chỉ progress
- B. progress (0–1) và time (thời gian đã xử lý) ✅
- C. Chỉ time
- D. File data
Giải thích: progress = 0–1 (0%–100%); time = thời gian video đã xử lý (giây).

### Q054 (S27) · -c copy trong browser-side cut có nhanh hơn re-encode?
- A. Không, như nhau
- B. -c copy chậm hơn
- C. -c copy cho audio
- D. Có — chỉ copy stream, không decode/encode; nhưng phải cắt đúng keyframe, có thể không chính xác ✅
Giải thích: -c copy nhanh vì không re-encode; nhưng chỉ cắt ở keyframe, có thể lệch vài frame.

### Q055 (S28) · VideoEncoder khác FFmpeg.wasm thế nào?
- A. VideoEncoder cho audio
- B. FFmpeg.wasm nhanh hơn
- C. VideoEncoder: API trình duyệt, encode trực tiếp, nhanh cho real-time; FFmpeg.wasm: full FFmpeg, linh hoạt hơn ✅
- D. Như nhau
Giải thích: VideoEncoder API native, tận dụng hardware acceleration; FFmpeg.wasm linh hoạt hơn cho batch.

### Q056 (S28) · VideoFrame tạo từ đâu?
- A. Chỉ từ file
- B. Canvas, <video>, MediaStreamTrack, hoặc ImageBitmap ✅
- C. Chỉ từ canvas
- D. Chỉ từ <video>
Giải thích: VideoFrame linh hoạt: tạo từ canvas, <video>, MediaStream, ImageBitmap.

### Q057 (S29) · canvas.captureStream(30) làm gì?
- A. Tạo video file
- B. Tạo MediaStream từ canvas, 30 fps — dùng để ghi hoặc stream ✅
- C. Tạo ảnh
- D. Tạo audio
Giải thích: captureStream() tạo MediaStream từ canvas, dùng với MediaRecorder hoặc RTCPeerConnection.

### Q058 (S29) · MediaRecorder.start(1000) nghĩa là gì?
- A. Ghi 1000 frame
- B. Ghi 1000s
- C. Ghi mỗi 1000ms (1s) gọi ondataavailable 1 lần, tạo blob ✅
- D. Lỗi cú pháp
Giải thích: timeslice = 1000ms: mỗi 1s, MediaRecorder gọi ondataavailable với blob 1s.

### Q059 (S30) · HLS khác progressive download thế nào?
- A. HLS nhanh hơn
- B. Progressive đẹp hơn
- C. HLS: adaptive bitrate, chia nhỏ segments; progressive: tải toàn bộ file, không đổi chất lượng ✅
- D. Như nhau
Giải thích: HLS chia video thành segments, player chọn bitrate phù hợp mạng; progressive tải file MP4.

### Q060 (S30) · hls.js dùng để làm gì?
- A. hls.js cho Firefox
- B. Phát HLS trên browser không hỗ trợ native (Chrome, Firefox); Safari hỗ trợ native ✅
- C. hls.js cho Safari
- D. hls.js cho mobile
Giải thích: Safari hỗ trợ HLS native; Chrome/Firefox cần hls.js dùng MSE để buffer segments.

### Q061 (S31) · GNU parallel khác shell loop thế nào?
- A. parallel đẹp hơn
- B. shell loop nhanh hơn
- C. parallel chạy nhiều jobs song song; shell loop tuần tự ✅
- D. Như nhau
Giải thích: parallel tận dụng nhiều CPU core, xử lý 4–8 video cùng lúc.

### Q062 (S31) · tqdm trong Python làm gì?
- A. Tăng tốc vòng lặp
- B. Hiển thị thanh tiến trình cho vòng lặp ✅
- C. Giảm dung lượng
- D. Đổi codec
Giải thích: tqdm wrap vòng lặp, hiển thị progress bar, ETA, tốc độ.

### Q063 (S32) · subprocess.run capture_output=True làm gì?
- A. Bắt stdout thôi
- B. Bắt stdout và stderr vào result.stdout, result.stderr; không in ra console ✅
- C. Bắt stderr thôi
- D. Không bắt gì
Giải thích: capture_output=True = capture_stdout=True + capture_stderr=True.

### Q064 (S32) · Path.with_suffix('.mp4') làm gì?
- A. Đổi tên file
- B. Đổi đuôi file thành .mp4; video.avi -> video.mp4 ✅
- C. Đổi thư mục
- D. Lỗi cú pháp
Giải thích: with_suffix thay đổi phần mở rộng; with_name thay đổi tên file.

### Q065 (S33) · BackgroundTasks trong FastAPI làm gì?
- A. Chạy tác vụ trước response
- B. Chạy tác vụ nền sau khi trả response; không chặn request ✅
- C. Chạy tác vụ đồng bộ
- D. Lỗi cú pháp
Giải thích: BackgroundTasks chạy tác vụ sau khi trả response, client không phải chờ.

### Q066 (S33) · Job queue (Celery/RQ) khác BackgroundTasks thế nào?
- A. Job queue nhanh hơn
- B. BackgroundTasks scale tốt hơn
- C. Job queue: tác vụ chạy trên worker riêng, scale ngang, retry, monitoring; BackgroundTasks: chạy trong process FastAPI ✅
- D. Như nhau
Giải thích: Job queue chuyên nghiệp: worker riêng, retry, monitoring, scale ngang.

### Q067 (S34) · Lambda phù hợp với tác vụ nào?
- A. Tác vụ dài
- B. Tác vụ ngắn (<15 phút), scale tự động, trả tiền theo thời gian chạy; không phù hợp render dài ✅
- C. Tác vụ rẻ
- D. Tác vụ đẹp
Giải thích: Lambda giới hạn 15 phút; render dài dùng ECS, EC2.

### Q068 (S34) · Presigned URL khác public URL thế nào?
- A. Presigned URL nhanh hơn
- B. Public URL bảo mật hơn
- C. Presigned URL: có thời hạn, bảo mật, chỉ người có URL mới tải được; public URL: ai cũng tải được ✅
- D. Như nhau
Giải thích: Presigned URL ký bằng AWS credentials, có expiry.

### Q069 (S35) · Exponential backoff là gì?
- A. Thời gian chờ cố định
- B. Thời gian chờ giảm
- C. Thời gian chờ tăng theo cấp số nhân sau mỗi lần retry: 1s, 2s, 4s, 8s... — tránh overload server ✅
- D. Lỗi cú pháp
Giải thích: Backoff cố định có thể overload server; exponential backoff giảm tải.

### Q070 (S35) · Idempotent nghĩa là gì?
- A. Job chạy 1 lần
- B. Job chạy lại nhiều lần cho cùng kết quả; không tạo duplicate; an toàn khi retry ✅
- C. Job chạy nhanh
- D. Job chạy đẹp
Giải thích: Idempotent: kiểm tra output đã tồn tại trước khi chạy; nếu có rồi, bỏ qua.

### Q071 (S36) · Template khác video thông thường thế nào?
- A. Template đẹp hơn
- B. Video thông thường nhanh hơn
- C. Template có placeholders, nhận dữ liệu từ JSON; video thông thường cố định ✅
- D. Như nhau
Giải thích: Template = video mẫu + placeholders; truyền JSON → render video cụ thể.

### Q072 (S36) · Parameterized nghĩa là gì?
- A. Template nhanh hơn
- B. Template nhận tham số (text, image, color) → render nhiều biến thể từ cùng template ✅
- C. Template đẹp hơn
- D. Template rẻ hơn
Giải thích: Cùng template, khác tham số → khác video.

### Q073 (S37) · Thumbnail tốt nhất cho YouTube thường có đặc điểm gì?
- A. Nhiều chữ nhỏ chi tiết
- B. Khuôn mặt biểu cảm + chữ to tương phản cao + màu sắc nổi bật ✅
- C. Ảnh chụp màn hình video
- D. Logo công ty ở giữa
Giải thích: YouTube CTR cao nhất với thumbnail có khuôn mặt biểu cảm, chữ to dễ đọc trên mobile, màu tương phản mạnh.

### Q074 (S37) · CTR là gì?
- A. Cost-Through-Rate
- B. Click-Through Rate: % người click khi thấy thumbnail/link; CTR cao = hấp dẫn ✅
- C. Click-To-Rate
- D. Click-Total-Rate
Giải thích: CTR = clicks / impressions × 100%; YouTube trung bình 2–10%, cao >10% rất tốt.

### Q075 (S38) · Per-video khác subscription thế nào?
- A. Per-video rẻ hơn
- B. Subscription đẹp hơn
- C. Per-video: trả tiền theo video, linh hoạt; subscription: trả tháng, dự đoán doanh thu ✅
- D. Như nhau
Giải thích: Per-video phù hợp khách hàng ít; subscription phù hợp khách hàng đều đặn.

### Q076 (S38) · Value-based pricing là gì?
- A. Value-based rẻ hơn
- B. Value-based đẹp hơn
- C. Định giá theo giá trị khách hàng nhận được, không theo chi phí sản xuất; ví dụ: video tăng doanh thu $10k, giá $1k ✅
- D. Value-based nhanh hơn
Giải thích: Value-based: giá theo giá trị; cost-based: giá theo chi phí + lợi nhuận.

### Q077 (S39) · Signed URL khác public URL thế nào?
- A. Signed URL nhanh hơn
- B. Public URL bảo mật hơn
- C. Signed URL: có chữ ký, thời hạn, bảo mật; public URL: ai cũng tải được, không bảo mật ✅
- D. Như nhau
Giải thích: Signed URL bảo mật: chỉ người có URL mới tải được, có thời hạn.

### Q078 (S39) · Expiry dùng để làm gì?
- A. Expiry tăng tốc
- B. Giới hạn thời gian URL hợp lệ; sau expiry, URL không tải được; bảo mật, tránh chia sẻ trái phép ✅
- C. Expiry đẹp hơn
- D. Expiry rẻ hơn
Giải thích: Expiry = thời hạn URL; sau thời hạn, URL hết hiệu lực.

### Q079 (S40) · Showreel nên dài bao nhiêu?
- A. 30 giây
- B. 5 phút
- C. 1–2 phút; đủ ngắn để giữ chú ý, đủ dài để trưng bày đa dạng ✅
- D. 10 phút
Giải thích: 1–2 phút tối ưu; >2 phút người xem mất kiên nhẫn.

### Q080 (S40) · Case study khác portfolio thế nào?
- A. Case study đẹp hơn
- B. Portfolio chi tiết hơn
- C. Case study: mô tả chi tiết dự án (vấn đề, giải pháp, kết quả); portfolio: chỉ trưng bày tác phẩm ✅
- D. Như nhau
Giải thích: Portfolio trưng bày tác phẩm; case study giải thích quy trình, kết quả — chứng minh năng lực.
