import sys

def predict_vpt(bid, tid, vla, index=0x0):
    if index != 0: return predict_vpt(bid, tid, vla + 4 * index)

    offset = (0x3fffc8c - vla) // 0x80
    padding = (offset + 1) * 0x20
    base_vla = 0x3fffc10 - ((padding - 0x20) << 2)
    if vla != base_vla:
        return predict_vpt(bid, tid, base_vla) + ((vla - base_vla) << 5)
    if tid != 0:
        return predict_vpt(bid, 0, base_vla) + (tid << 2)

    # base case (vla = base_vla and tid = 0)
    if padding <= 0xc0:
        intercept = 0x701e22e00 + (bid // 3) * 0xfc00 - (bid % 3) * 0x3f0000
        return intercept + ((0xc0 - padding) << 7)
    else:
        intercept = 0x701e32000 + (bid // 3) * 0xfe00 - (bid % 3) * 0x3f8000
        return intercept + ((0x80 - 0x40 * bid) % 0xc1) * ((padding - 0xe0) << 7)


def main():
    if len(sys.argv) not in (4, 5):
        print(f"Usage: {sys.argv[0]} <vla> <bid> <tid> [index]  (hex values, e.g. 0x3fffc10)")
        sys.exit(1)
    vla, bid, tid = (int(x, 16) for x in sys.argv[1:4])
    index = int(sys.argv[4], 16) if len(sys.argv) == 5 else 0
    result = predict_vpt(bid, tid, vla, index)
    print(hex(result))


if __name__ == "__main__":
    main()
