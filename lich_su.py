"""Lịch sử nghe gần đây: danh sách liên kết đôi, bài vừa nghe nằm ở đầu. Mỗi node giữ chuỗi "MÃ_BÀI - TÊN_BÀI"."""


class Node:
    def __init__(self, value):
        self.value = value
        self.prev = None
        self.next = None


class RecentHistory:
    def __init__(self, limit=4):
        self.head = None      # bài vừa nghe gần nhất
        self.tail = None      # bài nghe lâu nhất
        self.size = 0         # số bài trong lịch sử
        self.limit = limit    # số bài tối đa được giữ

    def _find_node(self, clean_code):
        """Tìm node theo mã bài đã chuẩn hóa trong O(n)."""
        current = self.head
        prefix = f"{clean_code} - "
        while current is not None:
            if current.value.startswith(prefix):
                return current
            current = current.next
        return None

    def _detach(self, node):
        """Gỡ một node bất kỳ khỏi danh sách liên kết đôi trong O(1)."""
        # Cập nhật liên kết của node đứng trước (hoặc dời head nếu gỡ node đầu)
        if node.prev is not None:
            node.prev.next = node.next
        else:
            self.head = node.next
        # Cập nhật liên kết của node đứng sau (hoặc lùi tail nếu gỡ node cuối)
        if node.next is not None:
            node.next.prev = node.prev
        else:
            self.tail = node.prev
        node.prev = None
        node.next = None
        self.size -= 1

    def _push_front(self, node):
        """Đưa một node vào đầu danh sách liên kết đôi trong O(1)."""
        node.prev = None
        node.next = self.head
        if self.head is not None:
            self.head.prev = node
        else:
            # Danh sách đang rỗng: node đầu tiên cũng là tail
            self.tail = node
        self.head = node
        self.size += 1

    def record(self, code, title):
        """Ghi nhận một lượt nghe. Trả về thông báo (xem đề, mục 2.1)."""
        clean_code = code.strip().upper()
        clean_title = title.strip()
        song_str = f"{clean_code} - {clean_title}"

        existing = self._find_node(clean_code)
        if existing is not None:
            if existing is self.head:
                return f"Bài {clean_code} đang ở đầu lịch sử."
            self._detach(existing)
            self._push_front(existing)
            return f"Đã đưa lên đầu: {existing.value}"

        new_node = Node(song_str)
        self._push_front(new_node)
        if self.size > self.limit:
            oldest = self.tail
            self._detach(oldest)
            return f"Đã ghi: {song_str} (bỏ bài cũ nhất: {oldest.value})"
        return f"Đã ghi: {song_str}"

    def remove_song(self, code):
        """Xóa một bài khỏi lịch sử. Trả về thông báo (xem đề, mục 2.2)."""
        clean_code = code.strip().upper()
        node = self._find_node(clean_code)
        if node is None:
            return f"Không tìm thấy bài {clean_code} trong lịch sử."
        removed_value = node.value
        self._detach(node)
        return f"Đã xóa khỏi lịch sử: {removed_value}"

    def to_lines(self):
        """Trả về list các dòng, bài vừa nghe gần nhất đứng trước (xem đề, mục 2.3)."""
        if self.size == 0:
            return ["Chưa có lịch sử nghe."]
        lines = []
        current = self.head
        index = 1
        while current is not None:
            lines.append(f"{index}. {current.value}")
            current = current.next
            index += 1
        return lines

    def to_lines_oldest_first(self):
        """Trả về list các dòng, bài nghe lâu nhất đứng trước, đi từ tail theo prev (xem đề, mục 2.4)."""
        if self.size == 0:
            return ["Chưa có lịch sử nghe."]
        lines = []
        current = self.tail
        index = 1
        while current is not None:
            lines.append(f"{index}. {current.value}")
            current = current.prev
            index += 1
        return lines


if __name__ == "__main__":
    history = RecentHistory(limit=4)
    print(history.record("ZM001", "Bình minh trên phố"))
    print(history.record("  zm002 ", " Mưa đêm "))
    print(history.record("ZM003", "Đường về nhà"))
    print(history.record("zm001", "Bình minh trên phố"))
    print(history.record("ZM001", "Bình minh trên phố"))
    print(history.record("ZM004", "Phố cũ"))
    print(history.record("ZM005", "Gió qua thềm"))
    for line in history.to_lines():
        print(line)
    print("Từ cũ đến mới:")
    for line in history.to_lines_oldest_first():
        print(line)
    print("Số bài trong lịch sử:", history.size)
    print(history.remove_song("ZM999"))
    print(history.remove_song("zm003"))
    print(history.remove_song("ZM005"))
    for line in history.to_lines():
        print(line)
    print("Bài cũ nhất:", history.tail.value)
