"""
Seed LeetCode problems from LeetCode's public problem set.
Fetches a curated list covering common topics and difficulties.
Run: python data/seed_problems.py
"""
import asyncio
import json
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import select
from database import AsyncSessionLocal
from models.problem import Problem

# Curated set of problems covering key topics for an AI/ML + Java developer
# Format: (slug, title, difficulty, topics, avg_time_mins)
PROBLEMS = [
    # Arrays & Hashing
    ("two-sum", "Two Sum", "easy", ["array", "hash-table"], 15),
    ("group-anagrams", "Group Anagrams", "medium", ["array", "hash-table", "string"], 25),
    ("top-k-frequent-elements", "Top K Frequent Elements", "medium", ["array", "hash-table", "heap"], 25),
    ("product-of-array-except-self", "Product of Array Except Self", "medium", ["array", "prefix-sum"], 30),
    ("encode-and-decode-strings", "Encode and Decode Strings", "medium", ["array", "string"], 25),
    ("longest-consecutive-sequence", "Longest Consecutive Sequence", "medium", ["array", "hash-table"], 30),

    # Two Pointers
    ("valid-palindrome", "Valid Palindrome", "easy", ["two-pointers", "string"], 15),
    ("two-sum-ii-input-array-is-sorted", "Two Sum II", "medium", ["two-pointers", "array"], 20),
    ("3sum", "3Sum", "medium", ["two-pointers", "array", "sorting"], 35),
    ("container-with-most-water", "Container With Most Water", "medium", ["two-pointers", "array"], 25),
    ("trapping-rain-water", "Trapping Rain Water", "hard", ["two-pointers", "array", "dynamic-programming"], 45),

    # Sliding Window
    ("best-time-to-buy-and-sell-stock", "Best Time to Buy and Sell Stock", "easy", ["sliding-window", "array"], 15),
    ("longest-substring-without-repeating-characters", "Longest Substring Without Repeating Characters", "medium", ["sliding-window", "hash-table", "string"], 25),
    ("longest-repeating-character-replacement", "Longest Repeating Character Replacement", "medium", ["sliding-window", "string"], 30),
    ("minimum-window-substring", "Minimum Window Substring", "hard", ["sliding-window", "hash-table", "string"], 50),

    # Stack
    ("valid-parentheses", "Valid Parentheses", "easy", ["stack", "string"], 15),
    ("min-stack", "Min Stack", "medium", ["stack", "design"], 20),
    ("evaluate-reverse-polish-notation", "Evaluate Reverse Polish Notation", "medium", ["stack", "math"], 25),
    ("generate-parentheses", "Generate Parentheses", "medium", ["stack", "backtracking"], 30),
    ("daily-temperatures", "Daily Temperatures", "medium", ["stack", "array", "monotonic-stack"], 25),
    ("largest-rectangle-in-histogram", "Largest Rectangle in Histogram", "hard", ["stack", "array", "monotonic-stack"], 50),

    # Binary Search
    ("binary-search", "Binary Search", "easy", ["binary-search", "array"], 15),
    ("search-a-2d-matrix", "Search a 2D Matrix", "medium", ["binary-search", "matrix"], 20),
    ("koko-eating-bananas", "Koko Eating Bananas", "medium", ["binary-search", "array"], 30),
    ("find-minimum-in-rotated-sorted-array", "Find Minimum in Rotated Sorted Array", "medium", ["binary-search", "array"], 25),
    ("search-in-rotated-sorted-array", "Search in Rotated Sorted Array", "medium", ["binary-search", "array"], 30),
    ("time-based-key-value-store", "Time Based Key-Value Store", "medium", ["binary-search", "hash-table", "design"], 35),

    # Linked List
    ("reverse-linked-list", "Reverse Linked List", "easy", ["linked-list", "recursion"], 15),
    ("merge-two-sorted-lists", "Merge Two Sorted Lists", "easy", ["linked-list", "recursion"], 20),
    ("reorder-list", "Reorder List", "medium", ["linked-list", "two-pointers"], 30),
    ("remove-nth-node-from-end-of-list", "Remove Nth Node From End of List", "medium", ["linked-list", "two-pointers"], 25),
    ("copy-list-with-random-pointer", "Copy List with Random Pointer", "medium", ["linked-list", "hash-table"], 30),
    ("add-two-numbers", "Add Two Numbers", "medium", ["linked-list", "math"], 25),
    ("find-the-duplicate-number", "Find the Duplicate Number", "medium", ["linked-list", "two-pointers", "binary-search"], 35),
    ("lru-cache", "LRU Cache", "medium", ["linked-list", "hash-table", "design"], 40),

    # Trees
    ("invert-binary-tree", "Invert Binary Tree", "easy", ["tree", "bfs", "dfs", "recursion"], 15),
    ("maximum-depth-of-binary-tree", "Maximum Depth of Binary Tree", "easy", ["tree", "dfs", "recursion"], 15),
    ("diameter-of-binary-tree", "Diameter of Binary Tree", "easy", ["tree", "dfs"], 20),
    ("balanced-binary-tree", "Balanced Binary Tree", "easy", ["tree", "dfs", "recursion"], 20),
    ("same-tree", "Same Tree", "easy", ["tree", "dfs", "recursion"], 15),
    ("subtree-of-another-tree", "Subtree of Another Tree", "easy", ["tree", "dfs", "recursion"], 20),
    ("lowest-common-ancestor-of-a-binary-search-tree", "Lowest Common Ancestor of BST", "medium", ["tree", "bst", "recursion"], 25),
    ("binary-tree-level-order-traversal", "Binary Tree Level Order Traversal", "medium", ["tree", "bfs"], 25),
    ("binary-tree-right-side-view", "Binary Tree Right Side View", "medium", ["tree", "bfs", "dfs"], 25),
    ("count-good-nodes-in-binary-tree", "Count Good Nodes in Binary Tree", "medium", ["tree", "dfs"], 25),
    ("validate-binary-search-tree", "Validate Binary Search Tree", "medium", ["tree", "bst", "dfs"], 30),
    ("kth-smallest-element-in-a-bst", "Kth Smallest Element in a BST", "medium", ["tree", "bst", "dfs"], 25),
    ("construct-binary-tree-from-preorder-and-inorder-traversal", "Construct Binary Tree from Preorder and Inorder", "medium", ["tree", "array", "divide-and-conquer"], 35),
    ("serialize-and-deserialize-binary-tree", "Serialize and Deserialize Binary Tree", "hard", ["tree", "design", "bfs"], 50),

    # Heap / Priority Queue
    ("kth-largest-element-in-a-stream", "Kth Largest Element in a Stream", "easy", ["heap", "design"], 20),
    ("last-stone-weight", "Last Stone Weight", "easy", ["heap", "array"], 15),
    ("k-closest-points-to-origin", "K Closest Points to Origin", "medium", ["heap", "array", "sorting"], 25),
    ("kth-largest-element-in-an-array", "Kth Largest Element in an Array", "medium", ["heap", "sorting", "divide-and-conquer"], 25),
    ("task-scheduler", "Task Scheduler", "medium", ["heap", "array", "greedy"], 35),
    ("find-median-from-data-stream", "Find Median from Data Stream", "hard", ["heap", "design", "two-pointers"], 50),

    # Graphs
    ("number-of-islands", "Number of Islands", "medium", ["graph", "dfs", "bfs", "matrix"], 25),
    ("max-area-of-island", "Max Area of Island", "medium", ["graph", "dfs", "matrix"], 25),
    ("clone-graph", "Clone Graph", "medium", ["graph", "dfs", "bfs", "hash-table"], 30),
    ("pacific-atlantic-water-flow", "Pacific Atlantic Water Flow", "medium", ["graph", "dfs", "bfs", "matrix"], 35),
    ("surrounded-regions", "Surrounded Regions", "medium", ["graph", "dfs", "bfs", "matrix"], 30),
    ("rotting-oranges", "Rotting Oranges", "medium", ["graph", "bfs", "matrix"], 30),
    ("course-schedule", "Course Schedule", "medium", ["graph", "dfs", "topological-sort"], 35),
    ("course-schedule-ii", "Course Schedule II", "medium", ["graph", "dfs", "topological-sort"], 40),
    ("number-of-connected-components-in-an-undirected-graph", "Number of Connected Components", "medium", ["graph", "union-find", "dfs"], 30),
    ("graph-valid-tree", "Graph Valid Tree", "medium", ["graph", "union-find", "dfs"], 30),
    ("word-ladder", "Word Ladder", "hard", ["graph", "bfs", "hash-table"], 50),

    # Dynamic Programming — 1D
    ("climbing-stairs", "Climbing Stairs", "easy", ["dynamic-programming", "math"], 15),
    ("min-cost-climbing-stairs", "Min Cost Climbing Stairs", "easy", ["dynamic-programming", "array"], 15),
    ("house-robber", "House Robber", "medium", ["dynamic-programming", "array"], 20),
    ("house-robber-ii", "House Robber II", "medium", ["dynamic-programming", "array"], 25),
    ("longest-palindromic-substring", "Longest Palindromic Substring", "medium", ["dynamic-programming", "string"], 30),
    ("palindromic-substrings", "Palindromic Substrings", "medium", ["dynamic-programming", "string"], 30),
    ("decode-ways", "Decode Ways", "medium", ["dynamic-programming", "string"], 30),
    ("coin-change", "Coin Change", "medium", ["dynamic-programming", "array", "bfs"], 30),
    ("maximum-product-subarray", "Maximum Product Subarray", "medium", ["dynamic-programming", "array"], 25),
    ("word-break", "Word Break", "medium", ["dynamic-programming", "hash-table", "string"], 30),
    ("longest-increasing-subsequence", "Longest Increasing Subsequence", "medium", ["dynamic-programming", "binary-search"], 35),
    ("partition-equal-subset-sum", "Partition Equal Subset Sum", "medium", ["dynamic-programming", "array"], 35),

    # Dynamic Programming — 2D (ML-relevant: matrix ops, grid problems)
    ("unique-paths", "Unique Paths", "medium", ["dynamic-programming", "math", "combinatorics"], 20),
    ("longest-common-subsequence", "Longest Common Subsequence", "medium", ["dynamic-programming", "string"], 35),
    ("best-time-to-buy-and-sell-stock-with-cooldown", "Best Time to Buy and Sell Stock with Cooldown", "medium", ["dynamic-programming", "array"], 35),
    ("coin-change-ii", "Coin Change II", "medium", ["dynamic-programming", "array"], 30),
    ("target-sum", "Target Sum", "medium", ["dynamic-programming", "array", "backtracking"], 35),
    ("interleaving-string", "Interleaving String", "medium", ["dynamic-programming", "string"], 40),
    ("edit-distance", "Edit Distance", "medium", ["dynamic-programming", "string"], 40),
    ("distinct-subsequences", "Distinct Subsequences", "hard", ["dynamic-programming", "string"], 50),
    ("burst-balloons", "Burst Balloons", "hard", ["dynamic-programming", "array", "divide-and-conquer"], 60),

    # Matrix (very ML-relevant)
    ("set-matrix-zeroes", "Set Matrix Zeroes", "medium", ["matrix", "array"], 25),
    ("spiral-matrix", "Spiral Matrix", "medium", ["matrix", "array", "simulation"], 25),
    ("rotate-image", "Rotate Image", "medium", ["matrix", "array", "math"], 25),
    ("word-search", "Word Search", "medium", ["matrix", "backtracking", "dfs"], 35),

    # Intervals
    ("insert-interval", "Insert Interval", "medium", ["intervals", "array", "sorting"], 25),
    ("merge-intervals", "Merge Intervals", "medium", ["intervals", "array", "sorting"], 25),
    ("non-overlapping-intervals", "Non-overlapping Intervals", "medium", ["intervals", "array", "greedy"], 25),
    ("meeting-rooms", "Meeting Rooms", "easy", ["intervals", "array", "sorting"], 15),
    ("meeting-rooms-ii", "Meeting Rooms II", "medium", ["intervals", "array", "heap", "greedy"], 30),

    # Backtracking
    ("subsets", "Subsets", "medium", ["backtracking", "array", "bit-manipulation"], 25),
    ("combination-sum", "Combination Sum", "medium", ["backtracking", "array"], 30),
    ("permutations", "Permutations", "medium", ["backtracking", "array"], 25),
    ("subsets-ii", "Subsets II", "medium", ["backtracking", "array", "sorting"], 30),
    ("combination-sum-ii", "Combination Sum II", "medium", ["backtracking", "array", "sorting"], 30),
    ("word-search-ii", "Word Search II", "hard", ["backtracking", "trie", "matrix"], 60),
    ("n-queens", "N-Queens", "hard", ["backtracking", "array"], 50),

    # Tries
    ("implement-trie-prefix-tree", "Implement Trie (Prefix Tree)", "medium", ["trie", "design", "string"], 35),
    ("design-add-and-search-words-data-structure", "Design Add and Search Words", "medium", ["trie", "design", "string", "backtracking"], 40),

    # Bit Manipulation
    ("single-number", "Single Number", "easy", ["bit-manipulation", "array"], 15),
    ("number-of-1-bits", "Number of 1 Bits", "easy", ["bit-manipulation"], 15),
    ("counting-bits", "Counting Bits", "easy", ["bit-manipulation", "dynamic-programming"], 15),
    ("reverse-bits", "Reverse Bits", "easy", ["bit-manipulation"], 15),
    ("missing-number", "Missing Number", "easy", ["bit-manipulation", "array", "math"], 15),
    ("sum-of-two-integers", "Sum of Two Integers", "medium", ["bit-manipulation", "math"], 25),
]


async def seed():
    async with AsyncSessionLocal() as session:
        # check how many already exist
        from sqlalchemy import func
        result = await session.execute(select(func.count()).select_from(Problem))
        count = result.scalar()

        if count > 0:
            print(f"Problems table already has {count} rows — skipping seed.")
            return

        problems = []
        for slug, title, difficulty, topics, avg_time in PROBLEMS:
            url = f"https://leetcode.com/problems/{slug}/"
            problems.append(Problem(
                slug=slug,
                title=title,
                difficulty=difficulty,
                topics=topics,
                avg_time_mins=avg_time,
                url=url,
            ))

        session.add_all(problems)
        await session.commit()
        print(f"Seeded {len(problems)} problems.")


if __name__ == "__main__":
    asyncio.run(seed())
