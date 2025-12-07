"""
Dataset management utilities for experiments.

Supports:
- Local JSON/JSONL dataset
- CSV dataset
- HuggingFace benchmark datasets
"""

import json
import csv
import os
from typing import List, Dict, Union, Optional

try:
    from datasets import load_dataset  # optional, only if available
except ImportError:
    load_dataset = None


class BaseDataset:
    """
    Standardized dataset wrapper
    Every dataset should return samples in the same unified format:
        {
            "id": str/int,
            "input": str,
            "output": Optional[str],
            "metadata": Optional[dict]
        }
    """

    def __len__(self):
        raise NotImplementedError

    def __getitem__(self, index) -> Dict:
        raise NotImplementedError


class JSONDataset(BaseDataset):
    def __init__(self, path: str):
        if not os.path.exists(path):
            raise FileNotFoundError(f"[JSONDataset] File not found: {path}")

        with open(path, "r", encoding="utf-8") as f:
            self.data = json.load(f)

        # Auto-formatting
        self.data = [
            {
                "id": item.get("id", i),
                "input": item.get("question") or item.get("input") or "",
                "output": item.get("answer") or item.get("output") or None,
                "metadata": item
            }
            for i, item in enumerate(self.data)
        ]

    def __len__(self):
        return len(self.data)

    def __getitem__(self, index):
        return self.data[index]


class JSONLinesDataset(BaseDataset):
    def __init__(self, path: str):
        if not os.path.exists(path):
            raise FileNotFoundError(f"[JSONLinesDataset] File not found: {path}")

        with open(path, "r", encoding="utf-8") as f:
            self.data = [json.loads(line) for line in f]

        self.data = [
            {
                "id": item.get("id", i),
                "input": item.get("question") or item.get("input") or "",
                "output": item.get("answer") or item.get("output") or None,
                "metadata": item
            }
            for i, item in enumerate(self.data)
        ]

    def __len__(self):
        return len(self.data)

    def __getitem__(self, index):
        return self.data[index]


class CSVDataset(BaseDataset):
    def __init__(self, path: str, input_col="input", output_col="output"):
        if not os.path.exists(path):
            raise FileNotFoundError(f"[CSVDataset] File not found: {path}")

        with open(path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            self.data = list(reader)

        self.data = [
            {
                "id": i,
                "input": row.get(input_col, ""),
                "output": row.get(output_col, None),
                "metadata": row
            }
            for i, row in enumerate(self.data)
        ]

    def __len__(self):
        return len(self.data)

    def __getitem__(self, index):
        return self.data[index]


class HuggingFaceDataset(BaseDataset):
    """
    Wrapper for HuggingFace datasets.
    Requires: pip install datasets
    """
    def __init__(self, dataset_name: str, split="train", input_key="question", output_key="answer"):
        if load_dataset is None:
            raise ImportError("datasets library not installed. Run: pip install datasets")

        self.raw = load_dataset(dataset_name, split=split)

        self.data = [
            {
                "id": i,
                "input": str(item.get(input_key, "")),
                "output": item.get(output_key, None),
                "metadata": dict(item)
            }
            for i, item in enumerate(self.raw)
        ]

    def __len__(self):
        return len(self.data)

    def __getitem__(self, index):
        return self.data[index]


def load_dataset_auto(path_or_name: str):
    """
    Smart dataset loader:
    - if path exists → load local file
    - otherwise assume huggingface dataset
    """

    if os.path.exists(path_or_name):
        if path_or_name.endswith(".json"):
            return JSONDataset(path_or_name)
        if path_or_name.endswith(".jsonl"):
            return JSONLinesDataset(path_or_name)
        if path_or_name.endswith(".csv"):
            return CSVDataset(path_or_name)
        raise ValueError(f"Unsupported dataset type: {path_or_name}")

    # Otherwise treat as HuggingFace dataset
    return HuggingFaceDataset(path_or_name)
