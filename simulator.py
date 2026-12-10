from algorithms import fifo, lru, optimal


def run_simulation(reference_string, frame_count, algorithm="FIFO"):

    try:
        reference_string = list(reference_string)
    except TypeError:
        raise ValueError("Reference string must be an iterable of pages.")

    if not reference_string:
        raise ValueError("Reference string cannot be empty.")

    if type(frame_count) is not int or frame_count <= 0:
        raise ValueError("Frame count must be a positive integer.")

    if any(type(page) is not int or page < 0 for page in reference_string):
        raise ValueError("Page references must be non-negative integers.")

    if not isinstance(algorithm, str):
        raise ValueError("Algorithm must be FIFO, LRU, or OPTIMAL.")

    algorithms = {
        "FIFO": fifo,
        "LRU": lru,
        "OPTIMAL": optimal
    }

    algorithm = algorithm.strip().upper()

    if algorithm not in algorithms:
        raise ValueError("Unknown algorithm. Choose FIFO, LRU, or OPTIMAL.")

    result = algorithms[algorithm](reference_string, frame_count)

    result["algorithm"] = algorithm
    result["frame_count"] = frame_count
    result["total_references"] = len(reference_string)

    return result
