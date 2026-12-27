# NOT NOW, bản Short

Phim dọc 1080x1920, dựng lại khung hình cho điện thoại chứ không cắt từ bản ngang. Chữ trên màn hình không còn dấu chấm cuối câu

**Tiêu đề** `He told a scared child "not now"`

**Mô tả**

```
I have said "not now" to someone small
I still remember her hand letting go of my sleeve

Full film on the channel

#shorts #horrorshorts #animation
```

## Đưa lên GitHub

Up cả file zip lên GitHub, không cần giải nén. Hướng dẫn nằm trong file HUONG_DAN.txt đi kèm

## Chạy trên máy mình (Linux, hoặc WSL trên Windows)

Cần Python 3.10 trở lên, `gcc` và `ffmpeg`

```
pip install -r requirements.txt
python make.py --draft     # bản nhỏ để xem thử
python make.py             # bản thật
```

Đang render mà tắt máy cũng không sao, chạy lại lệnh là nó làm tiếp

## Muốn sửa

| Sửa gì | Ở đâu |
|---|---|
| Lấy đoạn nào của cảnh nào | `cuts.py`, hình và tiếng tự khớp theo |
| Chữ trên màn hình, chuyển động, ánh sáng | `film.py` |
| Nhạc, trống, giọng | `sound.py` |

Sửa hình xong thì xoá thư mục `out` trước khi render lại

Nhạc cụ thu thật lấy từ VSCO 2 CE và VCSL (CC0), font chữ thuộc giấy phép OFL
