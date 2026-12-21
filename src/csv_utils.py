import csv
import io


def to_csv_row(values):
    output = io.StringIO(newline='')
    csv.writer(output).writerow([str(value) for value in values])
    return output.getvalue().removesuffix('\r\n')


def write_as_csv_row(values, f):
    line = to_csv_row(values)
    if len(line) > 0:
        f.write(f"{line}\n")
    return


def export_to_csv(data, fname, headers=None, fields=None):
    headers = headers or []
    fields = fields or []
    with open(fname, "w", encoding="utf8", newline='') as f:
        write_as_csv_row(headers, f)
        for entry in data:
            values = [entry[k] for k in fields]
            write_as_csv_row(values, f)
