import dataclasses
import sys
import pandas as pd

@dataclasses.dataclass
class AddressDataPoint:
    total_blocks: int
    block_id: int
    vla: int
    vpt: int
    pa: int

    def __str__(self):
        return f"(vla, vpt) = ({self.vla:#x}, {self.vpt:#x})"

class Conjecture(object):
    def __init__(self, statement, filter_lambda, change_lambda):
        self.statement = statement
        self.filter_lambda = filter_lambda
        self.change_lambda = change_lambda

    def check_and_change(self, data_point):
        if not self.filter_lambda(data_point):
            print(f"Conjecture failed: {self.statement} on {data_point}")
            return False
        else:
            return self.change_lambda(data_point)

def data_point_copy(data_point, vla, vpt):
    new_data_point = dataclasses.replace(data_point)
    new_data_point.vla = vla
    new_data_point.vpt = vpt
    return new_data_point

def run_conjectures_on_address_data(conjectures, data):
    cluster_str = ""
    passed = 0
    diff_counts = {}

    for data_point in data:
        tmp = dataclasses.replace(data_point)
        for conjecture in conjectures:
            tmp = conjecture.check_and_change(tmp)
            if tmp == False: break
        else:
            cluster_str += f"{data_point.vla:#x},{tmp:#x}\n"
            diff_counts[tmp] = diff_counts.get(tmp, 0) + 1

            passed += 1
            continue

    with open("cluster.csv", "w") as outfile:
        outfile.write("vla,diff\n")
        outfile.write(cluster_str)

    for diff in diff_counts:
        count = diff_counts[diff]
        probability = count * 100 / len(data)
        print(f"{hex(diff)}: {count} = {probability:.2f}%")

    print(f"{passed}/{len(data)} Passed")

def get_address_data_from_csv(filename):
    df = pd.read_csv(filename)

    data = []
    for _, row in df.iterrows():
        total_blocks = int(row["Total Blocks"])
        block = int(row["Block"])
        va = int(row["Virtual Address"], 16)
        vpt = int(row["Virtual PT address"], 16)
        pa = int(row["Physical Address"], 16)
        data.append(AddressDataPoint(total_blocks, block, va, vpt, pa))

    return data

def main():
    conjectures = [
        Conjecture(
            "Tail ends with 0x07a00",
            lambda data_point: data_point.vpt & 0xFFFF == 0x7a00,
            lambda data_point: data_point_copy(data_point, data_point.vla >> 16, data_point.vpt >> 16)
        ),
        Conjecture(
            "Block dependent byte = 0x39 * blockId",
            lambda data_point: (data_point.vpt - 0x39 * data_point.block_id) & 0xFF == 0,
            lambda data_point: data_point_copy(data_point, data_point.vla >> 8, (data_point.vpt - 0x39 * data_point.block_id) >> 8)
        ),
        Conjecture(
            "Difference is 0x15, 0x17 or 0x19",
            lambda data_point: data_point.vla - data_point.vpt in (0x15, 0x17, 0x19),
            lambda data_point: data_point.vla - data_point.vpt
        )
    ]
    if len(sys.argv) < 2:
        print(f"Usage: {sys.argv[0]} <table.csv>")
        sys.exit(1)

    print("Running conjectures: ")
    for conjecture in conjectures:
        print("\t- " + conjecture.statement)
    run_conjectures_on_address_data(conjectures, get_address_data_from_csv(sys.argv[1]))

if __name__ == '__main__':
    main()
