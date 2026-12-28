import common

BIGGEST = 10**18


def answer(args: list[str]) -> str:
    common.expect_arguments(args, 3)
    min_quality = common.whole(args[1], 0, 93)
    min_length = common.whole(args[2], 1, BIGGEST)
    reads = common.read_fastq(args[0])
    bases_in, reads_kept, bases_kept, total, gc, known = 0, 0, 0, 0, 0, 0
    for read in reads:
        bases_in += len(read.seq)
        end = trimmed_length(read.quality, min_quality)
        if end < min_length:
            continue
        reads_kept += 1
        bases_kept += end
        for quality in read.quality[:end]:
            total += quality
        gc += common.count_of(read.seq[:end], "GC")
        known += common.count_of(read.seq[:end], "ACGT")
    text = f"reads_in\t{len(reads)}\nreads_kept\t{reads_kept}\n"
    text += f"bases_in\t{bases_in}\nbases_kept\t{bases_kept}\n"
    text += f"mean_quality\t{ratio(total, bases_kept)}\n"
    text += f"gc_percent\t{ratio(100 * gc, known)}\n"
    return text


def trimmed_length(quality: list[int], min_quality: int) -> int:
    end = len(quality)
    while end > 0 and quality[end - 1] < min_quality:
        end -= 1
    return end


def ratio(top: int, bottom: int) -> str:
    if bottom == 0:
        return "NA"
    return common.fixed(top / bottom, 2)


if __name__ == "__main__":
    common.run(answer)
