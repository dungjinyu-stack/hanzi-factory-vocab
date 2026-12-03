# 汉语词汇库 – Thư viện từ vựng tiếng Trung

## Phiên bản 2 – Nhắc từ vựng tự động

Ngoài thư viện từ vựng, ứng dụng có một cửa sổ nhắc từ nhỏ luôn nổi ở góc phải bên dưới màn hình:
- Tự chọn ngẫu nhiên một từ trong cơ sở dữ liệu.
- Có hai chiều hỏi ngẫu nhiên: hiện chữ Trung để nhập nghĩa tiếng Việt, hoặc hiện nghĩa tiếng Việt để nhập chữ Trung giản thể.
- Khi hiện chữ Trung luôn kèm Pinyin.
- Chỉ khi nhập đúng mới ẩn cửa sổ trong 60 giây rồi hiện từ tiếp theo.
- Nhập sai thì cửa sổ vẫn ở đó để thử lại.
- Có thể tắt nhắc từ và bật lại từ cửa sổ chính.
- Không hỏi lặp lại ngay từ vừa xuất hiện trước đó (nếu thư viện có từ khác).

## Thư viện từ vựng
- Tìm kiếm theo chữ Trung, Pinyin, nghĩa Việt và câu ví dụ.
- Lọc theo HSK / chuyên ngành và chuyên mục.
- Thêm, sửa, xóa từ vựng.
- Nhập / xuất CSV UTF-8 để mở bằng Excel.
- Dữ liệu lưu trong `vocab.db` cạnh ứng dụng; khi dùng bản EXE, database sẽ nằm cạnh file EXE.

## Cách lấy file EXE khi máy không có Python

Bản dựng này được phát triển trong môi trường Linux nên không thể tạo trực tiếp file `.exe` Windows tại đây. Để không bắt người dùng cài Python trên máy, thư mục có sẵn cấu hình GitHub Actions để máy chủ Windows của GitHub tự biên dịch:

1. Tạo một repository GitHub mới (ví dụ `hanzi-vocabulary`).
2. Upload toàn bộ nội dung thư mục này lên repository, giữ nguyên thư mục `.github/workflows`.
3. Mở tab **Actions** của repository. Workflow **Build Windows EXE** sẽ tự chạy sau khi upload lên nhánh `main`; nếu chưa chạy, chọn workflow đó và bấm **Run workflow**.
4. Mở lần chạy mới nhất, kéo xuống **Artifacts**, tải `HanziVocabulary-Windows`.
5. Giải nén và chạy `HanziVocabulary.exe`. Không cần cài Python trên máy Windows để chạy EXE.

Nếu có máy Windows đã cài Python, có thể nhấp đúp `Build_EXE.bat` để tự tạo file trong `dist`.

## Lưu ý dữ liệu
- Lần đầu chạy sẽ tự tạo `vocab.db` và nạp bộ từ mẫu.
- Bộ từ HSK trong bản mẫu chỉ là dữ liệu minh họa, chưa phải danh mục HSK chính thức hoàn chỉnh.
- Nên sao lưu `vocab.db` định kỳ hoặc xuất CSV để lưu dữ liệu.
