import unittest

from simulator import run_simulation


class TestFrameFlow(unittest.TestCase):

    ALGORITHMS = ["FIFO", "LRU", "OPTIMAL"]

    # Three test cases with independently checked expected results.
    test_cases = [
        {
            "name": "Test Case 1 - Default Reference String",
            "references": [1, 2, 3, 1, 4, 5, 2, 1, 2, 3, 4, 5],
            "frames": 3,
            "expected": {
                "FIFO": (2, 10),
                "LRU": (2, 10),
                "OPTIMAL": (5, 7)
            }
        },
        {
            "name": "Test Case 2 - Repeated Page References",
            "references": [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5],
            "frames": 3,
            "expected": {
                "FIFO": (3, 9),
                "LRU": (2, 10),
                "OPTIMAL": (5, 7)
            }
        },
        {
            "name": "Test Case 3 - Different Page Sequence",
            "references": [7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2],
            "frames": 3,
            "expected": {
                "FIFO": (3, 10),
                "LRU": (4, 9),
                "OPTIMAL": (6, 7)
            }
        }
    ]

    # Cases captured in the screenshot evidence. Expected values were read
    # from the screenshots and checked independently from the algorithm code.
    screenshot_cases = [
        {
            "name": "Screenshot Case A - FIFO",
            "algorithm": "FIFO",
            "references": [1, 2, 3, 1, 4, 5, 2, 1, 2, 3, 4, 5],
            "frames": 3,
            "expected": {
                "hits": 2,
                "faults": 10,
                "hit_rate": 16.67,
                "fault_rate": 83.33,
                "final_frames": [5, 3, 4],
                "status_pattern": "FFFHFFFFHFFF"
            }
        },
        {
            "name": "Screenshot Case B - LRU",
            "algorithm": "LRU",
            "references": [5, 0, 6, 4, 9, 7, 5, 5, 6, 8, 8, 0],
            "frames": 3,
            "expected": {
                "hits": 2,
                "faults": 10,
                "hit_rate": 16.67,
                "fault_rate": 83.33,
                "final_frames": [0, 6, 8],
                "status_pattern": "FFFFFFFHFFHF"
            }
        },
        {
            "name": "Screenshot Case C - Optimal",
            "algorithm": "OPTIMAL",
            "references": [1, 2, 5, 0, 2, 4, 2, 6, 7, 0, 0, 3],
            "frames": 3,
            "expected": {
                "hits": 4,
                "faults": 8,
                "hit_rate": 33.33,
                "fault_rate": 66.67,
                "final_frames": [3, 7, 4],
                "status_pattern": "FFFFHFHFFHHF"
            }
        }
    ]

    def test_all_algorithms(self):

        for case in self.test_cases:

            for algorithm, expected in case["expected"].items():

                with self.subTest(
                    case=case["name"],
                    algorithm=algorithm
                ):

                    result = run_simulation(
                        case["references"],
                        case["frames"],
                        algorithm
                    )

                    expected_hits, expected_faults = expected

                    # Check hit and fault totals
                    self.assertEqual(
                        result["hits"],
                        expected_hits
                    )

                    self.assertEqual(
                        result["faults"],
                        expected_faults
                    )

                    # Every reference must have one trace entry
                    self.assertEqual(
                        len(result["trace"]),
                        len(case["references"])
                    )

                    # Hits and faults must equal total references
                    self.assertEqual(
                        result["hits"] + result["faults"],
                        len(case["references"])
                    )

                    # Frame count must never exceed available memory
                    for step in result["trace"]:
                        self.assertLessEqual(
                            len(step["frames"]),
                            case["frames"]
                        )

    def test_screenshot_evidence_cases(self):

        for case in self.screenshot_cases:

            with self.subTest(case=case["name"]):

                result = run_simulation(
                    case["references"],
                    case["frames"],
                    case["algorithm"]
                )

                expected = case["expected"]
                total = result["total_references"]

                self.assertEqual(result["hits"], expected["hits"])
                self.assertEqual(result["faults"], expected["faults"])

                self.assertAlmostEqual(
                    result["hits"] / total * 100,
                    expected["hit_rate"],
                    places=2
                )
                self.assertAlmostEqual(
                    result["faults"] / total * 100,
                    expected["fault_rate"],
                    places=2
                )

                self.assertEqual(
                    result["final_frames"],
                    expected["final_frames"]
                )

                status_pattern = "".join(
                    "H" if step["status"] == "HIT" else "F"
                    for step in result["trace"]
                )
                self.assertEqual(
                    status_pattern,
                    expected["status_pattern"]
                )

    def test_trace_fields_and_final_frames(self):

        case = self.test_cases[0]

        for algorithm in self.ALGORITHMS:

            result = run_simulation(
                case["references"],
                case["frames"],
                algorithm
            )

            with self.subTest(algorithm=algorithm):

                self.assertEqual(result["algorithm"], algorithm)
                self.assertEqual(result["frame_count"], case["frames"])
                self.assertEqual(
                    result["final_frames"],
                    result["trace"][-1]["frames"]
                )

                for expected_step, step in enumerate(
                    result["trace"],
                    start=1
                ):
                    self.assertEqual(step["step"], expected_step)
                    self.assertIn(step["status"], ("HIT", "FAULT"))
                    self.assertIn(step["page"], step["frames"])
                    self.assertLessEqual(
                        len(step["frames"]),
                        case["frames"]
                    )

                    if step["status"] == "HIT":
                        self.assertIsNone(step["replaced"])
                        self.assertIsNone(step["replaced_index"])
                        continue

                    if step["replaced"] is None:
                        # A fault while there is still an empty frame.
                        self.assertIsNone(step["replaced_index"])
                        continue

                    index = step["replaced_index"]
                    self.assertIsNotNone(index)
                    self.assertEqual(step["frames"][index], step["page"])

                    previous_frames = result["trace"][
                        step["step"] - 2
                    ]["frames"]
                    self.assertEqual(
                        previous_frames[index],
                        step["replaced"]
                    )

    def test_single_frame(self):

        for algorithm in self.ALGORITHMS:

            with self.subTest(algorithm=algorithm):

                result = run_simulation([1, 1, 2, 1, 3], 1, algorithm)

                self.assertEqual(result["hits"], 1)
                self.assertEqual(result["faults"], 4)
                self.assertEqual(result["final_frames"], [3])

    def test_all_hits_after_first_reference(self):

        for algorithm in self.ALGORITHMS:

            with self.subTest(algorithm=algorithm):

                result = run_simulation([4, 4, 4, 4, 4, 4], 2, algorithm)

                self.assertEqual(result["hits"], 5)
                self.assertEqual(result["faults"], 1)
                self.assertEqual(result["final_frames"], [4])

    def test_optimal_evicts_page_never_used_again(self):

        result = run_simulation([1, 2, 3, 3, 2], 2, "OPTIMAL")

        self.assertEqual(result["hits"], 2)
        self.assertEqual(result["faults"], 3)

        third_step = result["trace"][2]

        self.assertEqual(third_step["replaced"], 1)
        self.assertEqual(third_step["replaced_index"], 0)
        self.assertEqual(third_step["frames"], [3, 2])

    def test_algorithm_name_is_case_insensitive(self):

        result = run_simulation([1, 2, 3], 2, "  lru  ")

        self.assertEqual(result["algorithm"], "LRU")

    def test_invalid_frame_count(self):

        with self.assertRaises(ValueError):
            run_simulation([1, 2, 3], 0, "FIFO")

    def test_empty_reference_string(self):

        with self.assertRaises(ValueError):
            run_simulation([], 3, "FIFO")

    def test_invalid_algorithm(self):

        with self.assertRaises(ValueError):
            run_simulation([1, 2, 3], 3, "UNKNOWN")

    def test_validation_edge_cases(self):

        invalid_inputs = [
            ([1, 2], True, "FIFO"),
            ([True, 2], 2, "FIFO"),
            ([1, -1], 2, "FIFO"),
            ([1, 2], 2, None),
            (None, 2, "FIFO")
        ]

        for references, frames, algorithm in invalid_inputs:

            with self.subTest(
                references=references,
                frames=frames,
                algorithm=algorithm
            ):
                with self.assertRaises(ValueError):
                    run_simulation(references, frames, algorithm)

    def test_reference_generator_is_accepted(self):

        result = run_simulation(
            (page for page in [1, 2, 1, 3]),
            2,
            "FIFO"
        )

        self.assertEqual(result["total_references"], 4)
        self.assertEqual(result["hits"], 1)
        self.assertEqual(result["faults"], 3)


if __name__ == "__main__":
    unittest.main(verbosity=2)
