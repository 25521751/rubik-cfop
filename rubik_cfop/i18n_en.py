"""Bản dịch tiếng Anh. Khóa là đoạn chữ tiếng Việt xuất hiện trong chương trình (nguyên câu hoặc một
mảnh của câu ghép), giá trị là bản tiếng Anh tương ứng."""

EN = {
    # ---- màu, hướng, vị trí ----
    "xanh dương": "blue", "xanh lá": "green", "trắng": "white", "vàng": "yellow", "đỏ": "red", "cam": "orange",
    "Xanh dương": "Blue", "Xanh lá": "Green", "Trắng": "White", "Vàng": "Yellow", "Đỏ": "Red", "Cam": "Orange",
    "trước–phải": "front–right", "trước–trái": "front–left", "sau–phải": "back–right", "sau–trái": "back–left",
    "lên trên": "up", "xuống dưới": "down", "ra phía trước": "to the front", "ra phía sau": "to the back",
    "sang phải": "to the right", "sang trái": "to the left",
    # ---- tab, menu, chung ----
    "Tự giải": "Solve", "Nhập màu": "Enter colors", "Hướng dẫn": "Tutorial", "Luyện công thức": "Alg trainer",
    "Chữ trên ô màu": "Sticker letters", "Ký hiệu, trợ giúp": "Notation and help",
    "Hiện chữ cái màu trên từng ô (hỗ trợ người mù màu)": "Show color letters on stickers (color-blind aid)",
    "Ngôn ngữ / Language": "Ngôn ngữ / Language",
    "Khởi động lại chương trình để áp dụng ngôn ngữ mới.": "Restart the program to apply the new language.",
    # ---- tự giải ----
    "Bấm “Scramble mới” (hoặc phím Enter) để bắt đầu.": "Press “New scramble” (or Enter) to start.",
    "Scramble mới  (Enter)": "New scramble  (Enter)", "Ngẫu nhiên chuẩn WCA": "Random state (WCA)",
    "25 bước ngẫu nhiên": "25 random moves", "Inspection 15 giây": "15 s inspection",
    "Chế độ luyện (không tính giờ, cho hoàn tác)": "Practice mode (untimed, undo allowed)",
    "Âm báo inspection (8 s, 12 s)": "Inspection sounds (8 s, 12 s)",
    "Gợi ý  (Ctrl+H)": "Hint  (Ctrl+H)", "Hoàn tác  (Ctrl+Z)": "Undo  (Ctrl+Z)",
    "Xem lại lần giải": "Replay solve", "Phân tích lần giải": "Analyze solve", "Phân tích lần giải…": "Analyze solve…",
    "Đặt lại góc nhìn": "Reset view", "Bố trí phím": "Key layout", "Tốc độ hoạt hình": "Animation speed",
    "Điều khiển": "Controls", "Thống kê (khối ảo)": "Statistics (virtual cube)",
    "Phím: R L U D F B (Shift = ngược chiều) · M E S · x y z (xoay khối)":
        "Keys: R L U D F B (Shift = counter-clockwise) · M E S · x y z (cube rotations)",
    "Kiểu csTimer: I/K=R/R' · D/E=L/L' · J/F=U/U' · S/L=D/D' · H/G=F/F' · W/O=B/B' · ;/A=y/y' · T/B=x/x'":
        "csTimer style: I/K=R/R' · D/E=L/L' · J/F=U/U' · S/L=D/D' · H/G=F/F' · W/O=B/B' · ;/A=y/y' · T/B=x/x'",
    "Chuột: kéo trên ô màu = xoay lớp · kéo chỗ trống = xoay góc nhìn · nháy đúp = đặt lại":
        "Mouse: drag on a sticker = turn layer · drag empty space = rotate view · double-click = reset",
    "Inspection đã bắt đầu — bước xoay đầu tiên sẽ bấm giờ.": "Inspection started — the first turn starts the timer.",
    "Bước xoay đầu tiên sẽ bấm giờ.": "The first turn starts the timer.",
    "Chế độ luyện: không tính giờ, có thể hoàn tác.": "Practice mode: untimed, undo allowed.",
    "Luyện tập": "Practice", "Hoàn thành! ": "Solved! ", " — đã dùng gợi ý": " — hint used",
    "<br><i>Bấm “Phân tích lần giải” để xem chi tiết.</i>": "<br><i>Press “Analyze solve” for details.</i>",
    "Đã giải xong (chế độ luyện) — ": "Solved (practice mode) — ", "Xem lại xong.": "Replay finished.",
    "<b>Gợi ý — ": "<b>Hint — ",
    "<br><i>Lần giải này sẽ được đánh dấu “dùng gợi ý”.</i>": "<br><i>This solve will be marked “hint used”.</i>",
    "Hoàn tác chỉ dùng được trong chế độ luyện.": "Undo is only available in practice mode.",
    "Chưa có lần giải nào để xem lại.": "No solve to replay yet.",
    "Đang xem lại: ": "Replaying: ",
    "Chưa có lần giải nào (đã tính giờ) để phân tích.": "No timed solve to analyze yet.",
    "Số lần: ": "Solves: ", "\nTốt nhất: ": "\nBest: ", "\nao5 tốt nhất: ": "\nBest ao5: ",
    "dùng gợi ý": "hint used", "Khối ảo": "Virtual cube", "Khối thật": "Real cube",
    # ---- Bluetooth ----
    "Khối Bluetooth…": "Bluetooth cube…", "Chưa kết nối khối Bluetooth": "No Bluetooth cube connected",
    "Đã kết nối: ": "Connected: ", " · pin ": " · battery ",
    "Khối Rubik Bluetooth": "Bluetooth smart cube", "Tìm khối": "Scan", "Kết nối": "Connect",
    "Ngắt kết nối": "Disconnect", "Địa chỉ MAC, vd. AB:CD:EF:12:34:56": "MAC address, e.g. AB:CD:EF:12:34:56",
    "Hỗ trợ: khối GAN dùng giao thức Gen2 / Gen3 / Gen4 (GAN356 i3, i Carry, i Carry 2, GAN12 ui, GAN14 ui…) và MoYu AI 2023. Dữ liệu của khối được mã hóa theo địa chỉ MAC: trên Windows MAC thường tự điền; nếu trống, xem MAC trong ứng dụng GAN Cube hoặc phần cài đặt Bluetooth.":
        "Supported: GAN cubes using the Gen2 / Gen3 / Gen4 protocol (GAN356 i3, i Carry, i Carry 2, GAN12 ui, GAN14 ui…) and MoYu AI 2023. Cube data is encrypted with the MAC address: on Windows it is usually filled in automatically; if empty, look it up in the GAN Cube app or Bluetooth settings.",
    "Đang tìm khối Rubik… (bật khối và để gần máy)": "Scanning for cubes… (wake the cube and keep it close)",
    "Tìm thấy ": "Found ", " khối.": " cube(s).",
    "Không thấy khối nào. Hãy xoay khối vài lần để đánh thức rồi tìm lại.":
        "No cube found. Turn the cube a few times to wake it up and scan again.",
    "Đang kết nối ": "Connecting ", "Đã kết nối ": "Connected ",
    "Khối đã ngắt kết nối.": "Cube disconnected.", "Lỗi Bluetooth: ": "Bluetooth error: ",
    "Hãy tìm và chọn một khối trước.": "Scan and select a cube first.",
    "Cần cài thêm: pip install ": "Missing packages: pip install ",
    "Cần địa chỉ MAC của khối (dạng AB:CD:EF:12:34:56) để giải mã dữ liệu.":
        "The cube's MAC address (AB:CD:EF:12:34:56) is required to decrypt its data.",
    "Khối này không dùng giao thức GAN Gen2/Gen3/Gen4 — chưa được hỗ trợ.":
        "This cube does not use the GAN Gen2/Gen3/Gen4 protocol — not supported yet.",
    "Bỏ qua gói tin không đọc được (": "Ignored an unreadable packet (",
    "Khối Bluetooth đã kết nối. Bấm “Scramble mới”, xoay khối thật theo hướng dẫn; khi khớp scramble, inspection tự bắt đầu và đồng hồ chạy ở bước xoay đầu tiên.":
        "Bluetooth cube connected. Press “New scramble” and turn the real cube as shown; when it matches the scramble, inspection starts and the timer runs on the first turn.",
    "<b>Xoay khối thật theo:</b><br>": "<b>Turn the real cube:</b><br>",
    "</span><br>Còn ": "</span><br>", " bước (R2 = hai lần R).": " moves left (R2 = R twice).",
    "Khối đã khớp scramble — inspection bắt đầu! Đồng hồ chạy ở bước xoay đầu tiên.":
        "Cube matches the scramble — inspection started! The timer runs on the first turn.",
    "Hãy giải khối thật về trạng thái đã giải trước, rồi xoay theo scramble.":
        "Solve the real cube first, then apply the scramble.",
    # ---- timer ----
    "Phiên:": "Session:", "+ Phiên": "+ Session", "Xóa phiên": "Delete session", "Xuất CSV": "Export CSV",
    "Scramble khác": "Another scramble",
    "Giữ Space đến khi số chuyển xanh, thả ra để bắt đầu · bấm phím bất kỳ để dừng · Esc để hủy":
        "Hold Space until the time turns green, release to start · press any key to stop · Esc to cancel",
    "Thống kê": "Statistics", "Số lần": "Solves", "Tốt nhất": "Best", "Tệ nhất": "Worst", "Trung bình": "Mean",
    "ao5 tốt nhất": "Best ao5", "ao12 tốt nhất": "Best ao12", "Kết quả": "Result",
    "Chuột phải vào một lần giải để đổi OK / +2 / DNF, ghi chú hoặc xóa.":
        "Right-click a solve to set OK / +2 / DNF, add a note or delete it.",
    "Ghi chú…": "Note…", "Ghi chú": "Note", "Ghi chú:": "Note:", "Xóa lần giải này": "Delete this solve",
    "Phiên mới": "New session", "Tên phiên (vd. OH, 3x3 sáng, thi thử):": "Session name (e.g. OH, morning, mock comp):",
    "Xóa phiên “": "Delete session “", "” và toàn bộ kết quả? Không thể hoàn tác.": "” and all its results? This cannot be undone.",
    " (đo được ": " (measured ", " · phạt: ": " · penalty: ", "<br>Ghi chú: ": "<br>Note: ",
    "Chưa đủ dữ liệu để vẽ biểu đồ": "Not enough data for a chart", "● từng lần giải   — ao5": "● each solve   — ao5",
    "Thời gian": "Time", "Phạt": "Penalty", "Scramble": "Scramble", "Ngày": "Date",
    # ---- nhập màu ----
    "Màu đang tô": "Paint color", "Xóa hết": "Clear all", "Khối đã giải": "Solved cube",
    "hoặc nhập scramble, vd. R U R' U' F2 …": "or type a scramble, e.g. R U R' U' F2 …",
    "Dùng scramble": "Use scramble", "Kiểm tra": "Check", "Giải và hướng dẫn  ➜": "Solve & explain  ➜",
    "Tự điền ô suy ra được": "Auto-fill deducible stickers",
    "Điền những ô chỉ có thể là một màu (dựa trên các góc/cạnh đã biết)":
        "Fill stickers that can only be one color (based on known corners/edges)",
    "Nhập bằng bàn phím: gõ W Y R O G B để tô ô đang chọn và nhảy tiếp":
        "Keyboard entry: type W Y R O G B to paint the selected sticker and move on",
    "<b>Cách cầm khối khi nhập</b> (tâm trắng ở trên, tâm xanh lá ở trước):<br>• <b>F, R, B, L</b>: xoay cả khối quanh trục dọc, mỗi mặt nhìn thẳng, giữ trắng ở trên.<br>• <b>U</b>: từ mặt F, lật khối để nhìn mặt trắng; hàng dưới cùng của U là hàng giáp mặt F.<br>• <b>D</b>: từ mặt F, lật khối để nhìn mặt vàng; hàng trên cùng của D là hàng giáp mặt F.<br>Chuột trái: tô · Chuột phải: xóa ô · Phím W Y R O G B: chọn màu (và tô ô có viền đứt nếu bật nhập bằng bàn phím) · ← → di chuyển · Backspace xóa.":
        "<b>How to hold the cube</b> (white center on top, green center in front):<br>• <b>F, R, B, L</b>: turn the whole cube around the vertical axis, look straight at each face, keep white on top.<br>• <b>U</b>: from F, tilt the cube to look at the white face; the bottom row of U touches F.<br>• <b>D</b>: from F, tilt the cube to look at the yellow face; the top row of D touches F.<br>Left click: paint · Right click: clear · Keys W Y R O G B: pick color (and paint the dashed sticker when keyboard entry is on) · ← → move · Backspace clears.",
    "Còn ": "", " ô chưa tô.": " stickers left to paint.", " ô chưa tô.</span>": " stickers left to paint.</span>",
    "Đã tô đủ 54 ô — bấm “Kiểm tra”.": "All 54 stickers painted — press “Check”.",
    "<span style='color:#34D399'><b>Hợp lệ</b> — khối Rubik này giải được.</span>":
        "<span style='color:#34D399'><b>Valid</b> — this cube is solvable.</span>",
    "<span style='color:#F87171'><b>Có ": "<span style='color:#F87171'><b>",
    " lỗi.</b></span> Bấm vào từng lỗi để xem ô liên quan (viền đỏ).":
        " error(s).</b></span> Click an error to see the stickers involved (red outline).",
    "Đã tự điền ": "Auto-filled ", " ô (viền đỏ = ô vừa điền, hãy đối chiếu lại).":
        " stickers (red outline = just filled, please double-check).",
    "Chưa suy ra được ô nào — hãy tô thêm vài ô nữa.": "Nothing can be deduced yet — paint a few more stickers.",
    # ---- kiểm tra hợp lệ ----
    "Hợp lệ: khối Rubik này giải được.": "Valid: this cube is solvable.",
    "Cần đúng 54 ô màu, hiện có ": "Exactly 54 stickers are needed, got ", " ô.": ".",
    "Màu ": "Color ", " có ": " has ", " ô (cần 9).": " stickers (needs 9).",
    "Cần đúng 6 màu, hiện có ": "Exactly 6 colors are needed, got ", " màu.": ".",
    "Các ô tâm phải có 6 màu khác nhau.": "The 6 centers must all be different colors.",
    "Góc có các màu ": "The corner with colors ",
    " bị sai thứ tự màu — góc thật không thể có thứ tự này, hãy kiểm tra lại 3 ô của góc.":
        " has its colors in an impossible order — check the 3 stickers of this corner.",
    " không tồn tại trên khối Rubik.": " does not exist on a Rubik's cube.",
    "Cạnh có các màu ": "The edge with colors ", "Mảnh ": "Piece ", " xuất hiện ": " appears ", " lần.": " times.",
    "Có một góc bị xoắn (tổng độ xoắn góc không chia hết cho 3). Có thể bạn nhập nhầm thứ tự màu ở một góc, hoặc góc đã bị vặn lệch trên khối thật.":
        "A corner is twisted (corner twist sum not divisible by 3). You may have entered a corner's colors in the wrong order, or a corner was physically twisted.",
    "Có một cạnh bị lật (tổng độ lật cạnh lẻ). Có thể bạn nhập ngược 2 màu của một cạnh.":
        "An edge is flipped (odd edge flip sum). You may have swapped the 2 colors of an edge.",
    "Hai mảnh bị đổi chỗ cho nhau (sai chẵn lẻ hoán vị). Hãy kiểm tra lại các mặt — có thể nhập nhầm hai ô cùng loại.":
        "Two pieces are swapped (permutation parity). Check the faces again — two similar stickers may be mixed up.",
    "góc": "corner", "cạnh": "edge",
    # ---- hướng dẫn ----
    "CFOP 2-look (dễ học)": "CFOP 2-look (easy to learn)", "CFOP đầy đủ": "Full CFOP",
    "Giải nhanh (Kociemba)": "Fast solve (Kociemba)", "Người mới: từng tầng (dễ nhất)": "Beginner: layer by layer (easiest)",
    "Cross trắng": "White cross", "Cross tự chọn màu ngắn nhất": "Auto: shortest cross color", "Cross vàng": "Yellow cross",
    "F2L không xoay khối": "F2L without rotations", "F2L xoay khối (y)": "F2L with rotations (y)",
    "Nhập scramble rồi bấm “Giải”, hoặc nhập màu ở tab Nhập màu":
        "Type a scramble and press “Solve”, or enter colors in the Enter colors tab",
    "Giải": "Solve", "Scramble ngẫu nhiên": "Random scramble", "◀ Lùi": "◀ Back", "▶ Chạy": "▶ Play",
    "⏸ Dừng": "⏸ Pause", "Tới ▶": "Next ▶", "Cả giai đoạn ⏩": "Whole stage ⏩", "  Tốc độ": "  Speed",
    "Phím tắt: → tới · ← lùi · Space chạy/dừng · Home/End": "Shortcuts: → next · ← back · Space play/pause · Home/End",
    ": tổng ": ": total ", " giai đoạn. Bấm vào một dòng để nhảy tới.": " stages. Click a row to jump to it.",
    "Khối đã được giải sẵn.": "The cube is already solved.", "(không cần xoay)": "(no moves needed)",
    "<b style='color:#34D399'>Hoàn thành!</b> Tổng ": "<b style='color:#34D399'>Done!</b> Total ",
    "<span style='color:#F87171'>Chưa có thư viện kociemba — dùng CFOP.</span>":
        "<span style='color:#F87171'>The kociemba library is missing — using CFOP.</span>",
    "(từ màu đã nhập)": "(from entered colors)", "xoay khối": "rotation",
    "Lời giải gần tối ưu": "Near-optimal solution",
    "Lời giải do máy tìm (thuật toán Two-Phase). Ngắn nhưng không theo quy tắc nào để học — dùng để so sánh / kiểm chứng.":
        "Computer solution (Two-Phase algorithm). Short but not based on learnable rules — use it to compare / verify.",
    # ---- các bước CFOP ----
    "Cầm khối": "Hold", "Đặt mặt cross xuống dưới": "Put the cross face down", "Giữ nguyên": "Keep",
    "Xoay cả khối để tâm ": "Rotate the whole cube so the ", " nằm ở mặt dưới (mặt trước là ": " center is on the bottom (front is ",
    "Tâm ": "The ", " đã ở mặt dưới.": " center is already on the bottom.",
    " Chọn tự động màu có cross ngắn nhất (": " Automatically chose the color with the shortest cross (",
    " bước).": " moves).", "Đã có sẵn": "Already done", "Dấu cộng ": "Cross ", " đã đúng sẵn.": " is already solved.",
    "Cạnh ": "Edge ", " và ": " and ", "Đưa cạnh ": "Bring edge ",
    " xuống mặt dưới, đúng vị trí giữa tâm ": " down to the bottom, between the center ", " và tâm ": " and the center ",
    "Cross tối ưu ": "Optimal cross: ", " bước, chia theo từng cạnh. ": " moves, split edge by edge. ",
    " đã đúng sẵn. ": " already solved. ",
    " Mẹo: người chơi thường tự nghĩ cross (không học công thức) và để ý đừng làm hỏng những cạnh đã xong.":
        " Tip: the cross is usually solved intuitively (no algorithms) — just don't break edges already placed.",
    " Cuối cùng xoay mặt dưới (": " Finally turn the bottom face (", ") để cả dấu cộng khớp với các tâm.": ") so the whole cross matches the centers.",
    "Khớp mặt dưới": "Align bottom", "Các cạnh đã đúng thứ tự, chỉ cần xoay mặt dưới cho khớp tâm.":
        "Edges are in the right order; just turn the bottom face to match the centers.",
    "Cặp ": "Pair ", " vào khe ": " into slot ", "Xoay cả khối (": "Rotate the whole cube (",
    ") để khe cần giải nằm ở trước–phải.": ") so the target slot is front–right.",
    "Khe ": "Slot ", ": dùng công thức soi gương của khe trước–phải, không cần xoay khối.":
        ": use the mirrored front–right algorithm, no cube rotation needed.",
    " của cặp đang kẹt ở khe khác: lấy ra bằng ": " of the pair is stuck in another slot: take it out with ",
    "Góc": "Corner", "Cạnh": "Edge", "Tình huống: ": "Case: ", "Công thức: ": "Algorithm: ",
    " (Trong các bảng F2L thường viết: ": " (F2L sheets usually write: ",
    "góc đã nằm dưới khe": "corner is already in the slot", ", đúng hướng": ", correctly oriented",
    ", màu cross quay ": ", cross color facing ", "góc ở tầng trên, màu cross hướng ": "corner in the top layer, cross color facing ",
    "cạnh đã nằm trong khe": "edge is already in the slot", " nhưng bị lật": " but flipped", "cạnh ở tầng trên": "edge in the top layer",
    " Góc và cạnh đã dính thành cặp — chỉ cần đưa cả cặp vào khe.": " Corner and edge are already paired — just insert the pair.",
    " Góc và cạnh nằm cạnh nhau nhưng chưa khớp màu — tách ra rồi ghép lại đúng.":
        " Corner and edge are adjacent but mismatched — split them and pair them correctly.",
    " Ghép góc với cạnh thành một cặp ở tầng trên, rồi đưa cặp vào khe.": " Pair the corner with the edge in the top layer, then insert the pair.",
    " Màu cross hướng lên là nhóm khó hơn: thường phải đưa góc xuống/tách khỏi cạnh, tạo cặp, rồi mới đưa vào khe.":
        " Cross color facing up is a harder group: usually move the corner down / away from the edge, build the pair, then insert.",
    " Góc đã ở dưới khe: đưa cạnh vào, nếu góc sai hướng thì nhấc góc lên ghép cùng cạnh.":
        " Corner is already in the slot: insert the edge; if the corner is twisted, lift it out and pair it with the edge.",
    " Cạnh đã ở trong khe: nhấc cạnh ra ghép với góc rồi đưa cả cặp vào.": " Edge is already in the slot: take it out, pair it with the corner and insert the pair.",
    " Cả hai đã ở trong khe nhưng sai: lấy cả cặp ra rồi đưa vào lại cho đúng.": " Both are in the slot but wrong: take the pair out and insert it again correctly.",
    "OLL skip": "OLL skip", "Mặt trên đã cùng màu sẵn — bỏ qua OLL.": "The top face is already one color — OLL skip.",
    "Chỉnh U (": "Adjust U (", ") để đặt đúng tình huống, rồi ": ") to set up the case, then ",
    "áp công thức OLL để cả mặt trên thành màu ": "apply the OLL algorithm to make the whole top face ",
    "Cạnh: ": "Edges: ", "Góc: ": "Corners: ", "Tạo dấu cộng ": "Make a ", " trên mặt trên. ": " cross on top. ",
    "Lật các góc để cả mặt trên thành màu ": "Orient the corners so the whole top face is ",
    "Chỉnh tầng trên": "Adjust top layer", "PLL skip — chỉ cần xoay mặt trên.": "PLL skip — just turn the top face.",
    "Hoán vị các mảnh tầng trên về đúng chỗ.": "Permute the top-layer pieces into place.",
    "Đưa 4 góc về đúng vị trí. ": "Put the 4 corners in place. ", "Đưa 4 cạnh về đúng vị trí. ": "Put the 4 edges in place. ",
    "Xoay mặt trên lần cuối để hoàn thành.": "Turn the top face one last time to finish.",
    # 2-look tên & gợi ý
    "Đường thẳng (Line)": "Line", "Chữ L (L-shape)": "L-shape", "Chấm (Dot)": "Dot",
    "Đặt đường thẳng vàng nằm ngang rồi làm công thức.": "Hold the yellow line horizontally, then do the algorithm.",
    "Đặt chữ L ở góc sau–trái.": "Put the L in the back-left corner.",
    "Không có cạnh vàng nào hướng lên: làm Line rồi L.": "No yellow edge on top: do Line, then L.",
    "Một góc vàng hướng lên, đặt nó ở trước–trái.": "One yellow corner on top: put it front-left.",
    "Một góc vàng hướng lên, đặt nó ở sau–phải.": "One yellow corner on top: put it back-right.",
    "Không góc nào vàng lên, hai cặp vàng đối diện ở hai bên.": "No corner on top, two yellow pairs facing left and right.",
    "Không góc nào vàng lên, cặp vàng 'đèn pha' ở bên trái.": "No corner on top, yellow 'headlights' on the left.",
    "Đèn pha (Headlights)": "Headlights", "Hai góc vàng lên cạnh nhau, đặt hai đèn pha ở phía sau.":
        "Two adjacent corners on top: put the headlights at the back.",
    "Hai góc vàng lên cạnh nhau, màu vàng bên hướng về phía trước/sau.":
        "Two adjacent corners on top, side yellows facing front/back.",
    "Nơ (Bowtie)": "Bowtie", "Hai góc vàng lên ở đường chéo.": "Two diagonal corners on top.",
    "Đổi hai góc kề (T-perm)": "Swap adjacent corners (T-perm)", "Đổi hai góc chéo (Y-perm)": "Swap diagonal corners (Y-perm)",
    "Có một cặp 'đèn pha' (hai góc cùng màu một bên): đặt nó ở bên trái.":
        "There are 'headlights' (two same-colored corners on one side): put them on the left.",
    "Không có đèn pha nào.": "No headlights.",
    "Một mặt bên đã đúng hoàn toàn: đặt nó ở phía sau, 3 cạnh còn lại xoay ngược chiều kim đồng hồ.":
        "One side is fully solved: put it at the back; the other 3 edges cycle counter-clockwise.",
    "Một mặt bên đã đúng: đặt ở phía sau, 3 cạnh xoay theo chiều kim đồng hồ.":
        "One side is solved: put it at the back; the 3 edges cycle clockwise.",
    "Đổi hai cặp cạnh đối diện.": "Swap two pairs of opposite edges.", "Đổi hai cặp cạnh kề nhau.": "Swap two pairs of adjacent edges.",
    # nhóm OLL/PLL
    "Chấm (dot)": "Dot", "Hình vuông": "Square", "Tia chớp nhỏ": "Small lightning", "Con cá": "Fish",
    "Quân mã": "Knight move", "Đã có dấu cộng": "Cross done", "Góc đã đúng": "Corners oriented",
    "Khó (awkward)": "Awkward", "Chữ P": "P shape", "Chữ T": "T shape", "Chữ C": "C shape", "Chữ W": "W shape",
    "Tia chớp lớn": "Big lightning", "Chữ L": "L shape", "Đường thẳng": "Line", "Đèn pha (U)": "Headlights (U)",
    "Chỉ đổi cạnh": "Edges only", "Chỉ đổi góc": "Corners only", "Đổi góc kề": "Adjacent corner swap",
    "Nhóm G": "G perms", "Đổi góc chéo": "Diagonal corner swap",
    # ---- người mới ----
    "Người mới (từng tầng)": "Beginner (layer by layer)",
    "Tầng 1: cross": "Layer 1: cross", "Tầng 1: góc": "Layer 1: corners", "Tầng 2": "Layer 2",
    "Dấu cộng vàng": "Yellow cross", "Lật góc vàng": "Orient yellow corners", "Đổi chỗ góc vàng": "Permute yellow corners",
    "Đổi chỗ cạnh vàng": "Permute yellow edges", "Hoàn thành": "Done", "Xoay mặt trên lần cuối.": "Turn the top face one last time.",
    "Góc đang nằm sai khe ở tầng dưới: đưa lên bằng ": "The corner is in the wrong bottom slot: bring it up with ",
    "Xoay mặt trên (": "Turn the top face (", ") để góc nằm ngay trên khe trước–phải.": ") so the corner is right above the front-right slot.",
    "Lặp ": "Repeat ", " lần cho tới khi góc vào đúng chỗ, màu ": " times until the corner is in place, ",
    " ở dưới. Mẹo: đếm số lần lặp không quan trọng — cứ lặp đến khi góc đúng (tối đa 5 lần).":
        " facing down. Tip: no need to count — just repeat until the corner is right (at most 5 times).",
    ") để khe của góc này ở trước–phải.": ") so this corner's slot is front-right.",
    ") để tạo chữ T: ": ") to make a T: ", "Đã có chữ T: ": "T already formed: ",
    " của cạnh nằm trên tâm ": " sticker of the edge is above the center ",
    " (mặt trước), cạnh cần đi sang phải → công thức phải ": " (front); the edge goes right → right algorithm ",
    " (mặt phải), cạnh cần đi sang trái (vào khe trước) → ": " (right); the edge goes left (into the front slot) → ",
    ") để khe cần giải ở trước–phải. ": ") so the target slot is front-right. ", " (lấy ra)": " (take out)",
    "Không còn cạnh tầng 2 nào ở tầng trên: dùng công thức phải để đẩy cạnh đang nằm sai trong khe này lên tầng trên, rồi làm lại.":
        "No middle-layer edge left on top: use the right algorithm to pop the wrong edge out of this slot, then try again.",
    "chấm (không cạnh vàng nào hướng lên)": "dot (no yellow edge on top)",
    "chữ L — đặt chữ L ở góc sau–trái rồi làm công thức": "L-shape — put the L at back-left, then do the algorithm",
    "đường thẳng — đặt nằm ngang rồi làm công thức": "line — hold it horizontally, then do the algorithm",
    "dấu cộng": "cross", "Mặt trên đang là hình ": "The top face shows a ", ". Công thức ": ". The algorithm ",
    " biến chấm → chữ L → đường thẳng → dấu cộng.": " turns dot → L → line → cross.",
    " Chỉnh mặt trên (": " Adjust the top face (", ") trước.": ") first.",
    " góc vàng hướng lên": " yellow corner(s) on top",
    "Không góc nào vàng hướng lên: xoay mặt trên sao cho góc trước–trái có màu vàng quay sang trái.":
        "No yellow corner on top: turn the top so the front-left corner has yellow facing left.",
    "Một góc vàng hướng lên (hình con cá): đặt góc đó ở trước–trái.": "One yellow corner on top (fish): put it front-left.",
    "Hai góc vàng hướng lên: xoay sao cho góc trước–trái có màu vàng quay ra phía trước.":
        "Two yellow corners on top: turn so the front-left corner has yellow facing front.",
    " Làm Sune: ": " Do Sune: ", ". Lặp lại tới khi cả mặt trên vàng.": ". Repeat until the whole top is yellow.",
    "Góc tầng trên": "Top corners",
    "Tìm hai góc cùng màu ở một mặt bên ('đèn pha') và đặt chúng ở mặt sau; nếu không có thì làm từ hướng bất kỳ. Công thức: ":
        "Find two same-colored corners on one side ('headlights') and put them at the back; if there are none, start from any side. Algorithm: ",
    " (Chỉnh mặt trên ": " (Adjust the top ", " trước.)": " first.)",
    "Đặt mặt bên đã đúng hoàn toàn ở phía sau rồi làm công thức (làm lại nếu cần). ":
        "Put the fully solved side at the back and do the algorithm (repeat if needed). ",
    # ---- luyện công thức ----
    "Đây là tình huống nào?  (phím 1–4)": "Which case is this?  (keys 1–4)",
    "Chỉ ôn các tình huống chưa thuộc (mức < 3)": "Only practise cases not yet learned (level < 3)",
    "Bấm giờ thực hiện trên khối thật (Space bắt đầu / dừng)": "Time execution on a real cube (Space start / stop)",
    "✓ Đã thuộc công thức  (phím 1)": "✓ I know it  (key 1)", "✗ Chưa thuộc  (phím 2)": "✗ Not yet  (key 2)",
    "Tiếp ▶  (Enter)": "Next ▶  (Enter)", "Tình huống": "Case", "Nhóm": "Group", "Mức thuộc": "Level",
    "Đúng / Sai": "Right / Wrong", "Nhanh nhất": "Fastest", "Xóa tiến độ bộ này": "Reset progress for this set",
    "Xóa tiến độ": "Reset progress", "Xóa toàn bộ tiến độ của “": "Reset all progress for “",
    "Đã thuộc (mức ≥ 3): ": "Learned (level ≥ 3): ", " tình huống": " cases",
    "Nhận diện ": "Recognize the ", "mặt trên (OLL)": "top face (OLL)", "hoán vị tầng trên (PLL)": "top-layer permutation (PLL)",
    " — bấm Space rồi thực hiện trên khối thật": " — press Space, then execute on a real cube",
    "<b style='color:#34D399'>Nhận diện đúng!</b><br>": "<b style='color:#34D399'>Correct!</b><br>",
    "<b style='color:#F87171'>Chưa đúng.</b><br>": "<b style='color:#F87171'>Not quite.</b><br>",
    "<br>Thời gian: <b>": "<br>Time: <b>", "OLL đầy đủ (57)": "Full OLL (57)", "PLL đầy đủ (21)": "Full PLL (21)",
    # ---- phân tích ----
    "Giai đoạn": "Stage", "Bước": "Moves", "% thời gian": "% of time", "<b>Tổng: ": "<b>Total: ",
    " bước</b>": " moves</b>", "Toàn bộ": "Whole solve", "Tầng cuối": "Last layer",
    "Không nhận ra các giai đoạn CFOP trong lần giải này.": "Could not recognize CFOP stages in this solve.",
    " bước (tối ưu ": " moves (optimal ", " — rất tốt!": " — excellent!", " — dư ": " — ",
    " bước, thử lên kế hoạch cross trong lúc inspection.": " extra moves; try planning the cross during inspection.",
    "F2L chiếm ": "F2L took ", "% thời gian": "% of the time",
    " — đây thường là chỗ cải thiện được nhiều nhất (tìm cặp tiếp theo trong lúc đang làm cặp hiện tại).":
        " — usually the biggest place to improve (look for the next pair while solving the current one).",
    "Giai đoạn lâu nhất: ": "Slowest stage: ", "Tổng ": "Total ",
    " bước; bộ giải CFOP đầy đủ của chương trình dùng ": " moves; the program's full CFOP solver uses ",
    " bước cho cùng scramble.": " moves for the same scramble.",
    " bước — có thể bạn đang làm 2-look; học công thức 1-look cho tình huống này sẽ nhanh hơn.":
        " moves — you may be using 2-look; learning the 1-look algorithm for this case would be faster.",
    # ---- chung còn lại ----
    " bước · ": " moves · ", " bước": " moves", " bước.": " moves.", " bước, ": " moves, ", " bước (": " moves (",
    "Rubik CFOP – tự kiểm tra": "Rubik CFOP – self test", "LỖI": "ERROR", " · giao diện: OK": " · UI: OK",
    "Nâng cấp": "Upgrade",
}

# Từ ngắn chỉ dịch khi là NGUYÊN câu (không thay thế bên trong câu khác)
EXACT_ONLY = {"Giải", "Góc", "Cạnh", "góc", "cạnh", "Bước", "Nhóm", "Phạt", "Ngày", "Ghi chú", "dấu cộng",
              "Kiểm tra", "Kết nối", "Luyện tập", "Thời gian", "Kết quả"}

EN.update({
    "Góc của cặp đang kẹt ở khe khác: lấy ra bằng ": "The pair's corner is stuck in another slot: take it out with ",
    "Cạnh của cặp đang kẹt ở khe khác: lấy ra bằng ": "The pair's edge is stuck in another slot: take it out with ",
    "Góc ": "Corner ",
})

# ---- chữ của giao diện mới (0.5) ----
_UI = {
    "Scramble mới": "New scramble", "Gợi ý": "Hint", "Hoàn tác": "Undo", "Xem lại": "Replay", "Phân tích": "Analyze",
    "Trợ lý": "Assistant", "Tùy chọn": "Options", "Sao chép scramble": "Copy scramble",
    "Đã sao chép scramble.": "Scramble copied.",
    "Khối ảo đang chờ bạn: lấy scramble rồi xoay bằng phím hoặc chuột.":
        "The virtual cube is ready: get a scramble, then turn it with the keyboard or mouse.",
    "Chưa có lần giải nào — giữ Space để bắt đầu lần đầu tiên.": "No solves yet — hold Space to start your first one.",
    "Từng lần giải": "Each solve", "Nhập nhanh": "Quick entry", "Kiểm tra và giải": "Check and solve",
    "Gõ phím để tô rồi nhảy sang ô kế tiếp": "Type to paint, then move to the next sticker",
    "Giải và hướng dẫn": "Solve and explain", "Chạy": "Play", "Dừng": "Pause", "Cả giai đoạn": "Whole stage",
    "Về đầu (Home)": "To the start (Home)", "Lùi một bước (←)": "Back one move (←)",
    "Chạy / dừng (Space)": "Play / pause (Space)", "Tới một bước (→)": "Forward one move (→)",
    "Chạy hết giai đoạn hiện tại": "Play the rest of this stage", "Tới cuối (End)": "To the end (End)",
    "Kéo để tua tới bước bất kỳ": "Drag to jump to any move",
    "Đã thuộc": "Know it", "Chưa thuộc": "Don't know it yet", "Đã thuộc công thức": "I know this algorithm",
    "Chưa thuộc công thức": "I don't know this algorithm yet", "Tình huống tiếp theo": "Next case",
    "Bấm giờ trên khối thật (Space)": "Time it on a real cube (Space)", "Xóa tiến độ": "Reset progress",
    "Đây là tình huống nào?": "Which case is this?",
    "Cạnh (2-look)": "Edges (2-look)", "Góc (2-look)": "Corners (2-look)",
    "Nhận xét": "Notes", "Tốc độ": "Speed", "Các bước đã xoay": "Moves made", "Đóng": "Close",
}
EN.update({k: v for k, v in _UI.items() if k not in EN})
EXACT_ONLY |= set(_UI) | {"Tự giải", "Nhập màu", "Hướng dẫn", "Luyện công thức"}
