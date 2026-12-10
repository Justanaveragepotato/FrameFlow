def display_results(result):

    algorithm = result.get("algorithm", "FIFO")

    print(f"\n========== {algorithm} SIMULATION ==========")

    print(f"{'PAGE':<10}{'FRAMES':<20}{'REPLACED':<12}{'STATUS'}")
    print("---------------------------------------------------------")

    for step in result["trace"]:

        page = step["page"]
        frames = step["frames"]
        replaced = step.get("replaced")
        status = step["status"]

        print(
            f"{page:<10}{str(frames):<20}"
            f"{str(replaced) if replaced is not None else '-':<12}{status}"
        )

    print("---------------------------------------------------------")

    print("Final Frames:", result["final_frames"])
    print("Total Hits:", result["hits"])
    print("Total Faults:", result["faults"])

    total = result["hits"] + result["faults"]

    hit_percentage = (result["hits"] / total) * 100
    fault_percentage = (result["faults"] / total) * 100

    print(f"Hit Percentage: {hit_percentage:.2f}%")
    print(f"Fault Percentage: {fault_percentage:.2f}%")