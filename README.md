# HTTP Request Analyzer — Ứng dụng xử lý HTTP request

Nhóm Cubans · Môn học: Lập trình kịch bản.

Ứng dụng web cục bộ phục vụ học tập, dùng để gửi HTTP request, phân tích response và thực hiện các thí nghiệm có thể lặp lại. Giao diện bằng tiếng Việt; chú thích trong mã nguồn và hướng dẫn này bằng tiếng Việt.

## Cài đặt trên Windows (PowerShell)

Mở thư mục chứa `app.py` bằng VS Code. Nếu đã có `.venv` thì không tạo lại. Nếu chưa có:

```powershell
py -m venv .venv
```

Chạy các lệnh trực tiếp bằng Python của dự án, kể cả khi terminal đang hiển thị một môi trường khác:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Mở http://127.0.0.1:5000/ trên trình duyệt. Để dừng chương trình, nhấn Ctrl+C. Không mở cổng này cho các máy khác: công cụ chấp nhận các địa chỉ đích HTTP do người dùng chọn nên phải được giữ ở localhost. Nếu một tiến trình khác đang dùng cổng 5000, hãy đóng tiến trình đó trước khi khởi động ứng dụng.

## Cách sử dụng

1. Chọn một ví dụ trong mục «Ví dụ thực nghiệm» hoặc nhập URL.
2. Chọn phương thức, query parameters, headers và body khi cần. Parameters, headers và form được nhập dưới dạng đối tượng JSON với giá trị kiểu chuỗi (ví dụ: `{"name":"Cubans"}`).
3. Nhấn «Gửi yêu cầu». Xem các tab Body, Headers và Bảo mật.
4. «Lịch sử» hiển thị tối đa 100 phản hồi được ghi trong SQLite (chỉ gồm thời điểm, phương thức, host, trạng thái và các số đo). Lịch sử không lưu body, đường dẫn, token hay header. Có thể xóa lịch sử.
5. «Xuất JSON» cho phép xuất response; hãy kiểm tra tệp trước khi chia sẻ vì có thể chứa thông tin nhạy cảm.

## Các tệp

- `app.py`: máy chủ Flask và các route của giao diện.
- `http_client.py`: kiểm tra đầu vào, gửi HTTP, đo lường và phân tích response.
- `demo_api.py`: các endpoint cục bộ với dữ liệu giả; PUT/PATCH/DELETE chỉ mô phỏng thao tác, không lưu lại tài nguyên.
- `database.py`: lịch sử SQLite; cơ sở dữ liệu được tạo tự động tại `instance/history.db`.
- `templates/`, `static/`: HTML, CSS và JavaScript.
- `tests/`: các bài kiểm thử tự động.
- `docs/PLAN_PRUEBAS.md`: kế hoạch cho các thí nghiệm và ảnh chụp thực tế.

## Kiểm thử tự động

Sau khi đã cài các thư viện phụ thuộc, chạy từ thư mục gốc:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Khi đã cài xong các thư viện, không cần Internet để chạy các thí nghiệm với API cục bộ cũng như các kiểm thử tự động.

## Giới hạn và bảo mật

- Chỉ dùng cá nhân, cục bộ và có sự cho phép. Đây không phải dịch vụ nhiều người dùng, cũng không phải công cụ quét.
- Ứng dụng không tự động theo chuyển hướng. Việc xác minh TLS vẫn được bật và không dùng proxy của môi trường.
- Nội dung đọc được giới hạn ở 256 KiB sau khi giải nén. Số byte hiển thị là của phần body đã đọc, không phải tổng dung lượng lưu lượng mạng. Thời gian đo bao gồm gửi và đọc; có thể thay đổi giữa các lần. Timeout của Requests là timeout kết nối/đọc, không phải giới hạn tuyệt đối cho tổng thời gian.
- Phần phân tích bảo mật chỉ kiểm tra sự hiện diện của một số header và không bảo đảm một trang web là an toàn. HSTS chỉ được đánh giá với HTTPS.
- Không đưa `.venv`, `instance`, thông tin xác thực hoặc dữ liệu riêng tư lên GitHub. Không dùng các trang web của người khác khi chưa được phép.
- Không kèm ảnh chụp hay kết quả học thuật bịa đặt. Hãy tự thực hiện thí nghiệm của mình trước khi viết báo cáo.
