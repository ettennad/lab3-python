from PIL import Image

def read_keys(filename):
    coords = []
    with open(filename, 'r') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            line = line.replace('(', '').replace(')', '').replace(',', ' ')
            parts = line.split()
            if len(parts) >= 2:
                coords.append((int(parts[0]), int(parts[1])))
    return coords


def decode_message_blue(image_path, keys_path):
    img = Image.open(image_path).convert('RGB')
    pixels = img.load()
    coords = read_keys(keys_path)

    message_bytes = bytearray()
    for x, y in coords:
        r, g, b = pixels[x, y]
        message_bytes.append(b)
        if b == ord('\n') or b == 0:
            break

    return bytes(message_bytes).decode('utf-8')


def decode_message_rb(image_path, keys_path):
    img = Image.open(image_path).convert('RGB')
    pixels = img.load()
    coords = read_keys(keys_path)

    bits = []
    for x, y in coords:
        r, g, b = pixels[x, y]
        bits.append(r & 1)
        bits.append(b & 1)

    message_bytes = bytearray()
    for i in range(0, len(bits) - 7, 8):
        byte_val = 0
        for bit in bits[i:i+8]:
            byte_val = (byte_val << 1) | bit
        message_bytes.append(byte_val)
        if byte_val == ord('\n') or byte_val == 0:
            break

    return bytes(message_bytes).decode('utf-8')


def encode_message(image_path, message, output_path):
    img = Image.open(image_path).convert('RGB')
    pixels = img.load()
    width, height = img.size

    data = message.encode('utf-8') + b'\n'
    all_bits = []
    for byte_val in data:
        for bit_pos in range(7, -1, -1):
            all_bits.append((byte_val >> bit_pos) & 1)

    print("\nБиты первого символа:")
    print(" ".join(str(b) for b in all_bits[:8]))

    changes = []
    bit_idx = 0

    for y in range(height):
        for x in range(width):
            if bit_idx >= len(all_bits):
                break
            r, g, b = pixels[x, y]
            orig = (r, g, b)

            if bit_idx < len(all_bits):
                r = (r & 0xFE) | all_bits[bit_idx]
                bit_idx += 1
            if bit_idx < len(all_bits):
                b = (b & 0xFE) | all_bits[bit_idx]
                bit_idx += 1

            pixels[x, y] = (r, g, b)
            changes.append((x, y, orig, (r, g, b)))

        if bit_idx >= len(all_bits):
            break

    img.save(output_path)
    return changes


# ЗАДАНИЕ 1.1
print("Декодирование из new8.png")

message = decode_message_blue("new8.png", "keys8.txt")
print("\nСообщение:")
print(message)


# ЗАДАНИЕ 1.2
print("Кодирование и проверка")

changes = encode_message("test.png", "Hello, world!", "encoded.png")

print("\nПиксели:")
for x, y, orig, changed in changes:
    print(f"  ({x},{y}): {orig} -> {changed}")

with open("temp_keys.txt", "w") as f:
    for x, y, _, _ in changes:
        f.write(f"{x} {y}\n")

decoded = decode_message_rb("encoded.png", "temp_keys.txt")
print("\nПроверка (декодировано обратно):")
print(decoded)

#процент ии - 100%