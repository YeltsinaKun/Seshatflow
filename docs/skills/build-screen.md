# Skill: build-screen (coder dùng)

Dựng hoặc sửa một màn giao diện, đẹp và nhất quán mà không tốn token để nghĩ ra thiết kế.

## Chọn mức
- **Việc nhỏ** (sửa chữ, nhãn, một nút, khoảng cách): sửa thẳng, chạy `verify-ui`, xong.
- **Màn mới hoặc đổi bố cục lớn:** làm đủ các bước dưới đây.

## Các bước (màn mới hoặc bố cục lớn)
1. Đọc phiếu, `docs/design-system.md` và `docs/ui-spec.md`. Chỉ đọc `templates/base.html` khi sửa sidebar hoặc khung chung (file này dài).
2. Tìm một màn cùng loại đã có và ảnh mẫu trong `docs/screenshots/approved/`. Bám theo nó.
3. Dựng bằng công thức trong design-system. Không đặt màu hex hay kích thước pixel mới.
4. Làm đủ các trạng thái trong phiếu: trống, đang xử lý, lỗi, thành công, dữ liệu dài.
5. Chạy `verify-ui`. Sửa lỗi nó báo. **Tối đa 2 vòng sửa.** Vẫn còn lỗi sau 2 vòng thì dừng và báo lại, không lặp tiếp.
6. Xem ảnh chụp **một lần** ở cuối, đối chiếu với ảnh mẫu.
7. Chạy `check.ps1`, cập nhật `handoff.md`, báo cáo.

## Quy tắc cứng
- Mọi form POST có CSRF. HTMX trả đúng fragment của vùng đổi.
- Không `|safe` với dữ liệu người dùng. Không thêm thư viện JS cho việc mở/thu gọn.
- Tailwind: sau khi thêm class mới chạy `npm run assets:build`.
- Việc chính của màn nằm trong số cú bấm tối đa ghi ở phiếu. Vượt thì báo, đừng tự nới.
