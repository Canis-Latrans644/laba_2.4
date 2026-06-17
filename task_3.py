K = 100 / (73 ** 2 + 29)

with open("resource/input.txt", "r", encoding="utf-8") as infile, \
     open("resource/output.txt", "w", encoding="utf-8") as outfile:

    for line in infile:
        try:
            x = int(line.strip())

            if x % 7 == 0:
                result = x * K
                outfile.write(f"{result}\n")

        except ValueError:
            continue