from PIL import Image
import os
import struct

def save_raw(image_path: str, raw_path: str, img_type: int):
    """
    img_type:
        0 - black & white (будем хранить как 1 байт на пиксель)
        1 - grayscale (1 байт на пиксель)
        2 - color RGB (3 байта на пиксель)
    """
    img = Image.open(image_path)

    if img_type == 0:
        img = img.convert("1")   # ч/б, 1 бит, но сохраним как 0/255 в байте
        img = img.convert("L")   # переведём в 8-битный gray для простоты
    elif img_type == 1:
        img = img.convert("L")   # оттенки серого
    elif img_type == 2:
        img = img.convert("RGB")
    else:
        raise ValueError("Unknown img_type")

    width, height = img.size
    pixels = img.tobytes()

    with open(raw_path, "wb") as f:
        # 1 байт типа
        f.write(struct.pack("B", img_type))
        # 4 байта ширина, 4 байта высота (big-endian)
        f.write(struct.pack(">I", width))
        f.write(struct.pack(">I", height))
        # данные пикселей
        f.write(pixels)

    orig_size = os.path.getsize(image_path)
    raw_size = os.path.getsize(raw_path)
    compression_ratio = orig_size / raw_size  # во сколько раз исходный формат сжал raw

    print(f"{image_path} -> {raw_path}")
    print(f"  original size: {orig_size} bytes")
    print(f"  raw size:      {raw_size} bytes")
    print(f"  compression ratio (orig/raw): {compression_ratio:.3f}")

if __name__ == "__main__":
    # подставь свои имена файлов
    save_raw("b_w.jpg",   "b_w.raw",   img_type=0)
    save_raw("gray.jpg",  "gray.raw",  img_type=1)
    save_raw("color.jpeg","color.raw", img_type=2)
