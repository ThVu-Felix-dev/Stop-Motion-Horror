# LEFT HERE, bản dài

Phim ngang 1920x1080, dài 1 phút 41 giây. Một người đàn ông xuống tận nơi chứa nỗi đau để đưa cô về, và tìm thấy thứ duy nhất của cô còn ở lại

**Tiêu đề** `LEFT HERE | Short Horror Film`

**Mô tả**

```
For a long time, when I tried to remember her face
all I could see was the last day

It took me years to get the other days back

LEFT HERE, a short animated horror film about grief
Drawn and scored entirely in code

#shorthorrorfilm #animation #grief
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
