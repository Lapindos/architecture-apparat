# Битовые операции: порядок байт, сдвиги, дополнительный код.

x = 0x01234567
print("x =", hex(x))
print("big-endian   ", x.to_bytes(4, "big").hex(" "))
print("little-endian", x.to_bytes(4, "little").hex(" "))

a = 15213
print("15213 bin", f"{a:016b}")
print("15213 hex", hex(a))
print("<< 2", a << 2, hex(a << 2))
print(">> 2", a >> 2, hex(a >> 2))

def from_sign_magnitude(bits):
    sign = int(bits[0])
    mag = int(bits[1:], 2)
    return -mag if sign else mag

def from_twos(bits):
    n = int(bits, 2)
    if bits[0] == "1":
        n -= 1 << len(bits)
    return n

samples = ["00000101", "10000101", "11111011"]
for b in samples:
    print(b, "знак+модуль", from_sign_magnitude(b), "доп. код", from_twos(b))
