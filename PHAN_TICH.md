# Phân tích và thiết kế: lịch sử "Nghe gần đây"

## 1. Input / Output

| Chức năng | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `record(code, title)` | `code`: `str`; `title`: `str` | Bài mới (chưa đầy): `"Đã ghi: <MÃ> - <TÊN>"` | Bẫy 1 (`"  zm002 "`, `" Mưa đêm "`): chuẩn hóa thành `"Đã ghi: ZM002 - Mưa đêm"`. Bẫy 2 (nghe lại bài ở giữa/cuối): `"Đã đưa lên đầu: <MÃ> - <TÊN>"`. Bẫy 3 (nghe lại bài ở đầu): `"Bài <MÃ> đang ở đầu lịch sử."`. Bẫy 4 (vượt `limit`): `"Đã ghi: <MÃ> - <TÊN> (bỏ bài cũ nhất: <MÃ_CŨ> - <TÊN_CŨ>)"` |
| `remove_song(code)` | `code`: `str` | `"Đã xóa khỏi lịch sử: <MÃ> - <TÊN>"` | Bẫy 5 (không tìm thấy): `"Không tìm thấy bài <MÃ> trong lịch sử."`; xóa ở đầu/cuối/duy nhất vẫn cập nhật `head`, `tail`, `size` đúng chuẩn |
| `to_lines()` | Không có | `list[str]` đánh số từ `1.` đi từ `head` theo `next` | Lịch sử rỗng (`size == 0`): `["Chưa có lịch sử nghe."]` |
| `to_lines_oldest_first()` | Không có | `list[str]` đánh số từ `1.` đi từ `tail` theo `prev` | Lịch sử rỗng (`size == 0`): `["Chưa có lịch sử nghe."]` |

## 2. Giải pháp

Cách tổ chức mã để không lặp các đoạn sửa liên kết:
Tách 3 phương thức phụ dùng chung trong `RecentHistory`:
1. `_find_node(clean_code)`: duyệt từ `head` tìm node có mã trùng `clean_code` (dùng chung cho `record` và `remove_song`).
2. `_detach(node)`: gỡ một node bất kỳ khỏi danh sách liên kết đôi trong `O(1)` (dùng chung cho `remove_song`, nhánh đưa bài cũ lên đầu của `record`, và nhánh bỏ `tail` khi vượt `limit` của `record`).
3. `_push_front(node)`: chèn một node vào đầu danh sách trong `O(1)` (dùng chung cho cả hai nhánh thêm node mới và đưa node cũ lên đầu của `record`).

Hình vẽ bốn trường hợp gỡ node và các liên kết phải sửa:

```text
(1) Node ở đầu (gỡ A):
    head ──▶ [A] ◀──▶ [B] ◀──▶ [C] ◀── tail
    Sau khi gỡ A:
    head ──▶ [B] ◀──▶ [C] ◀── tail   (B.prev = None)

(2) Node ở giữa (gỡ B):
    head ──▶ [A] ◀──▶ [B] ◀──▶ [C] ◀── tail
    Sau khi gỡ B:
    head ──▶ [A] ◀───────────▶ [C] ◀── tail   (A.next = C, C.prev = A)

(3) Node ở cuối (gỡ C):
    head ──▶ [A] ◀──▶ [B] ◀──▶ [C] ◀── tail
    Sau khi gỡ C:
    head ──▶ [A] ◀──▶ [B] ◀── tail   (B.next = None)

(4) Node duy nhất (gỡ A):
    head ──▶ [A] ◀── tail
    Sau khi gỡ A:
    head = None, tail = None
```

| Trường hợp | Liên kết phải sửa |
|---|---|
| Node ở đầu | `head = node.next`, `node.next.prev = None` (và `node.next = None`, `size -= 1`) |
| Node ở giữa | `node.prev.next = node.next`, `node.next.prev = node.prev` (và `node.prev = node.next = None`, `size -= 1`) |
| Node ở cuối | `tail = node.prev`, `node.prev.next = None` (và `node.prev = None`, `size -= 1`) |
| Node duy nhất | `head = None`, `tail = None` (và `node.prev = node.next = None`, `size -= 1`) |

## 3. Mã giả của record (đủ bốn nhánh)

```text
HÀM record(code, title):
    clean_code ← code.strip().upper()
    clean_title ← title.strip()
    song_str ← clean_code + " - " + clean_title

    existing ← _find_node(clean_code)
    NẾU existing KHÔNG PHẢI None:
        NẾU existing LÀ head:                  # Nhánh 3: đang ở đầu lịch sử
            TRẢ VỀ "Bài " + clean_code + " đang ở đầu lịch sử."
        _detach(existing)                      # Nhánh 2: nghe lại bài ở giữa hoặc cuối
        _push_front(existing)
        TRẢ VỀ "Đã đưa lên đầu: " + existing.value

    new_node ← Node(song_str)                  # Nhánh 1: bài mới
    _push_front(new_node)
    NẾU size > limit:                          # Nhánh 4: vượt giới hạn -> bỏ tail
        oldest ← tail
        _detach(oldest)
        TRẢ VỀ "Đã ghi: " + song_str + " (bỏ bài cũ nhất: " + oldest.value + ")"
    TRẢ VỀ "Đã ghi: " + song_str
```

## 4. Big-O thời gian (n là số bài trong lịch sử)

| Chức năng | Big-O | Lý do |
|---|---|---|
| `record` | `O(n)` | Phải gọi `_find_node` duyệt từ `head` để kiểm tra bài đã có trong lịch sử chưa; các thao tác sửa liên kết đều là `O(1)`. |
| `remove_song` | `O(n)` | Phải gọi `_find_node` duyệt từ `head` để tìm node cần xóa; thao tác gỡ `_detach` là `O(1)`. |
| `to_lines` | `O(n)` | Duyệt đúng `n` node từ `head` theo `next` để tạo list kết quả. |
| `to_lines_oldest_first` | `O(n)` | Duyệt đúng `n` node từ `tail` theo `prev` để tạo list kết quả. |

Trong `record`: bước `O(n)` là **tìm node có mã bài tương ứng (`_find_node`)**, bước `O(1)` là **gỡ node khỏi vị trí cũ (`_detach`), đưa node lên đầu (`_push_front`), và bỏ node cũ nhất ở cuối (`tail`) khi vượt giới hạn**.
