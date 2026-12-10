def fifo(reference_string, frame_count):
    frames = []
    pointer = 0
    hits = 0
    faults = 0
    trace = []

    for step_number, page in enumerate(reference_string, start=1):
        replaced = None
        replaced_index = None

        if page in frames:
            status = "HIT"
            hits += 1
        else:
            status = "FAULT"
            faults += 1

            if len(frames) < frame_count:
                frames.append(page)
            else:
                replaced_index = pointer
                replaced = frames[pointer]
                frames[pointer] = page
                pointer = (pointer + 1) % frame_count

        trace.append({
            "step": step_number,
            "page": page,
            "frames": frames.copy(),
            "status": status,
            "replaced": replaced,
            "replaced_index": replaced_index
        })

    return {
        "trace": trace,
        "hits": hits,
        "faults": faults,
        "final_frames": frames.copy()
    }


def lru(reference_string, frame_count):
    frames = []
    last_used = {}
    hits = 0
    faults = 0
    trace = []

    for step_number, page in enumerate(reference_string, start=1):
        replaced = None
        replaced_index = None

        if page in frames:
            status = "HIT"
            hits += 1
        else:
            status = "FAULT"
            faults += 1

            if len(frames) < frame_count:
                frames.append(page)
            else:
                least_recently_used = min(
                    frames,
                    key=lambda frame: last_used[frame]
                )

                replaced = least_recently_used
                index = frames.index(least_recently_used)
                replaced_index = index
                frames[index] = page

        last_used[page] = step_number

        trace.append({
            "step": step_number,
            "page": page,
            "frames": frames.copy(),
            "status": status,
            "replaced": replaced,
            "replaced_index": replaced_index
        })

    return {
        "trace": trace,
        "hits": hits,
        "faults": faults,
        "final_frames": frames.copy()
    }


def optimal(reference_string, frame_count):
    frames = []
    hits = 0
    faults = 0
    trace = []

    # next_use_at_step[i][page] is the next index where page appears
    # after i, or infinity when it never appears again.
    next_use_at_step = [None] * len(reference_string)
    future_use = {}

    for index in range(len(reference_string) - 1, -1, -1):
        next_use_at_step[index] = future_use.copy()
        future_use[reference_string[index]] = index

    for index, page in enumerate(reference_string):
        step_number = index + 1
        replaced = None
        replaced_index = None

        if page in frames:
            status = "HIT"
            hits += 1
        else:
            status = "FAULT"
            faults += 1

            if len(frames) < frame_count:
                frames.append(page)
            else:
                next_use = next_use_at_step[index]

                victim = max(
                    frames,
                    key=lambda frame: next_use.get(frame, float("inf"))
                )

                replaced = victim
                frame_index = frames.index(victim)
                replaced_index = frame_index
                frames[frame_index] = page

        trace.append({
            "step": step_number,
            "page": page,
            "frames": frames.copy(),
            "status": status,
            "replaced": replaced,
            "replaced_index": replaced_index
        })

    return {
        "trace": trace,
        "hits": hits,
        "faults": faults,
        "final_frames": frames.copy()
    }
